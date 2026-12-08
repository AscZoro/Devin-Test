"""Order placement and lifecycle."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy.orm import Session

from app.config import Settings
from app.errors import (
    BusinessRuleError,
    InsufficientStockError,
    InvalidStateError,
    NotFoundError,
)
from app.models.order import Order, OrderItem, OrderStatus
from app.models.product import Product
from app.repositories.customer_repository import CustomerRepository
from app.repositories.discount_code_repository import DiscountCodeRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import OrderCreate
from app.services.inventory_service import InventoryService
from app.services.pricing_service import (
    calculate_line_total,
    calculate_order_totals,
    to_money,
)

ALLOWED_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.PAID},
    OrderStatus.PAID: {OrderStatus.SHIPPED},
    OrderStatus.SHIPPED: set(),
    OrderStatus.CANCELLED: set(),
}


class OrderService:
    """Places orders, reserves stock and moves orders through their lifecycle."""

    def __init__(self, session: Session, settings: Settings) -> None:
        self.session = session
        self.settings = settings
        self.orders = OrderRepository(session)
        self.products = ProductRepository(session)
        self.customers = CustomerRepository(session)
        self.discount_codes = DiscountCodeRepository(session)
        self.inventory = InventoryService(session)

    def place_order(self, payload: OrderCreate) -> Order:
        """Validate stock, price the order, reduce stock and save the order."""
        if self.customers.get(payload.customer_id) is None:
            raise NotFoundError(f"Customer {payload.customer_id} not found")

        lines: list[tuple[Product, int]] = []
        for item in payload.items:
            product = self.products.get(item.product_id)
            if product is None or not product.is_active:
                raise NotFoundError(f"Product {item.product_id} not found")
            if product.stock_quantity < item.quantity:
                raise InsufficientStockError(
                    f"Only {product.stock_quantity} units of {product.sku} in stock"
                )
            lines.append((product, item.quantity))

        order = Order(customer_id=payload.customer_id, status=OrderStatus.PENDING.value)
        line_totals: list[Decimal] = []
        for product, quantity in lines:
            line_total = calculate_line_total(product.unit_price, quantity)
            line_totals.append(line_total)
            order.items.append(
                OrderItem(
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=product.unit_price,
                    line_total=line_total,
                )
            )

        discount = Decimal("0")
        if payload.discount_code:
            code = self.discount_codes.get_by_code(payload.discount_code)
            if code is None or not code.active:
                raise BusinessRuleError(
                    f"Discount code {payload.discount_code} is not valid"
                )
            discount = to_money(
                to_money(sum(line_totals, Decimal("0")))
                * Decimal(code.percent_off)
                / Decimal("100")
            )

        totals = calculate_order_totals(line_totals, self.settings.tax_rate, discount)
        order.subtotal, order.discount_amount = totals.subtotal, totals.discount
        order.tax, order.total = totals.tax, totals.total
        self.orders.add(order)

        for product, quantity in lines:
            self.inventory.record_sale(product, quantity, order.id)

        self.session.commit()
        self.session.refresh(order)
        return order

    def get(self, order_id: int) -> Order:
        """Return an order or raise NotFoundError."""
        order = self.orders.get(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")
        return order

    def list(
        self, *, customer_id: int | None, status: OrderStatus | None, limit: int, offset: int
    ) -> tuple[list[Order], int]:
        """Return one page of orders and the total match count."""
        return self.orders.list(
            customer_id=customer_id,
            status=status.value if status else None,
            limit=limit,
            offset=offset,
        )

    def change_status(self, order_id: int, new_status: OrderStatus) -> Order:
        """Move an order to ``new_status`` if the transition is allowed."""
        order = self.get(order_id)
        current = OrderStatus(order.status)
        if new_status not in ALLOWED_TRANSITIONS[current]:
            raise InvalidStateError(f"Cannot change order {order_id} from {current} to {new_status}")
        order.status = new_status.value
        self.session.commit()
        self.session.refresh(order)
        return order
