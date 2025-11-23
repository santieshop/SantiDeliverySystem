import enum
from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from . import db


class Role(enum.Enum):
    ADMIN = "admin"
    DELIVERY = "delivery"


class OrderStatus(enum.Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    PICKED_UP = "picked_up"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(Role), nullable=False)
    active = db.Column(db.Boolean, default=True)

    orders = db.relationship("Order", back_populates="assigned_driver")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(120), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    notes = db.Column(db.String(300))
    status = db.Column(db.Enum(OrderStatus), default=OrderStatus.PENDING)
    assigned_to = db.Column(db.Integer, db.ForeignKey("user.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    assigned_driver = db.relationship("User", back_populates="orders")

    def can_transition(self, new_status: OrderStatus) -> bool:
        allowed = {
            OrderStatus.PENDING: {OrderStatus.ASSIGNED, OrderStatus.CANCELLED},
            OrderStatus.ASSIGNED: {OrderStatus.PICKED_UP, OrderStatus.CANCELLED},
            OrderStatus.PICKED_UP: {OrderStatus.DELIVERED, OrderStatus.CANCELLED},
            OrderStatus.DELIVERED: set(),
            OrderStatus.CANCELLED: set(),
        }
        return new_status in allowed[self.status]


def seed_data() -> None:
    """Create default users for demo access if database is empty."""
    if User.query.count() == 0:
        admin = User(username="admin", role=Role.ADMIN)
        admin.set_password("admin123")

        delivery = User(username="delivery", role=Role.DELIVERY)
        delivery.set_password("delivery123")

        db.session.add(admin)
        db.session.add(delivery)
        db.session.commit()
