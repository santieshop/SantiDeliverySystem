from datetime import datetime
from typing import Dict, List

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from .auth import load_logged_in_user, login_required
from .models import Order, OrderStatus, Role, User
from . import db

bp = Blueprint("views", __name__)


@bp.before_app_request
def before_request():
    load_logged_in_user()


@bp.route("/")
def index():
    if g.user is None:
        return redirect(url_for("views.login"))

    if g.user.role == Role.ADMIN:
        return redirect(url_for("views.admin_dashboard"))

    return redirect(url_for("views.delivery_dashboard"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session.clear()
            session["user_id"] = user.id
            next_url = request.args.get("next")
            return redirect(next_url or url_for("views.index"))

        flash("Credenciales incorrectas. Intenta de nuevo.", "danger")

    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    flash("Sesión finalizada", "info")
    return redirect(url_for("views.login"))


@bp.route("/admin")
@login_required(Role.ADMIN)
def admin_dashboard():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    delivery_users = User.query.filter_by(role=Role.DELIVERY, active=True).all()

    stats = _build_stats(orders)
    return render_template(
        "admin_dashboard.html",
        orders=orders,
        delivery_users=delivery_users,
        stats=stats,
    )


@bp.route("/orders", methods=["POST"])
@login_required(Role.ADMIN)
def create_order():
    customer_name = request.form.get("customer_name", "").strip()
    address = request.form.get("address", "").strip()
    notes = request.form.get("notes", "").strip()

    if not customer_name or not address:
        flash("Nombre y dirección son obligatorios", "danger")
        return redirect(url_for("views.admin_dashboard"))

    order = Order(customer_name=customer_name, address=address, notes=notes or None)
    db.session.add(order)
    db.session.commit()

    flash("Orden creada exitosamente", "success")
    return redirect(url_for("views.admin_dashboard"))


@bp.route("/orders/<int:order_id>/assign", methods=["POST"])
@login_required(Role.ADMIN)
def assign_order(order_id: int):
    delivery_id = request.form.get("delivery_id")
    order = Order.query.get_or_404(order_id)

    if not delivery_id:
        flash("Selecciona un repartidor para asignar", "danger")
        return redirect(url_for("views.admin_dashboard"))

    driver = User.query.get(int(delivery_id))
    order.assigned_driver = driver
    if order.can_transition(OrderStatus.ASSIGNED):
        order.status = OrderStatus.ASSIGNED
    db.session.commit()

    flash("Orden asignada", "success")
    return redirect(url_for("views.admin_dashboard"))


@bp.route("/orders/<int:order_id>/status", methods=["POST"])
@login_required()
def update_status(order_id: int):
    order = Order.query.get_or_404(order_id)

    if g.user.role == Role.DELIVERY and order.assigned_to != g.user.id:
        flash("No puedes actualizar una orden que no está asignada a ti.", "danger")
        return redirect(url_for("views.delivery_dashboard"))

    new_status_value = request.form.get("status")
    new_status = OrderStatus(new_status_value)

    if not order.can_transition(new_status):
        flash("Cambio de estado no permitido", "warning")
    else:
        order.status = new_status
        order.updated_at = datetime.utcnow()
        db.session.commit()
        flash("Estado actualizado", "success")

    redirect_view = "views.admin_dashboard" if g.user.role == Role.ADMIN else "views.delivery_dashboard"
    return redirect(url_for(redirect_view))


@bp.route("/delivery")
@login_required(Role.DELIVERY)
def delivery_dashboard():
    assigned_orders = Order.query.filter_by(assigned_to=g.user.id).order_by(Order.created_at.desc()).all()
    return render_template("delivery_dashboard.html", orders=assigned_orders)


def _build_stats(orders: List[Order]) -> Dict[str, int]:
    return {
        "total": len(orders),
        "pending": len([o for o in orders if o.status == OrderStatus.PENDING]),
        "assigned": len([o for o in orders if o.status == OrderStatus.ASSIGNED]),
        "in_route": len([o for o in orders if o.status == OrderStatus.PICKED_UP]),
        "delivered": len([o for o in orders if o.status == OrderStatus.DELIVERED]),
        "cancelled": len([o for o in orders if o.status == OrderStatus.CANCELLED]),
    }
