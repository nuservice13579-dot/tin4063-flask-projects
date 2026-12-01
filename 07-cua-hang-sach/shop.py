from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort
from sqlalchemy import or_
from extensions import db
from models import (Book, Category, Order, OrderItem, OrderHistory,
                    SHIPPING_FEE, FREE_SHIP_FROM)
from forms import AddToCartForm, CheckoutForm

shop_bp = Blueprint("shop", __name__)


def safe_next(default):
    """Chỉ chấp nhận đường dẫn nội bộ để tránh open-redirect."""
    n = request.form.get("next", "")
    ok = n.startswith("/") and not n.startswith("//") and "\\" not in n
    return n if ok else default


def cart_dict():
    return dict(session.get("cart", {}))


def increase_cart_quantity(cart, book, quantity):
    key = str(book.id)
    new_quantity = int(cart.get(key, 0)) + quantity
    if quantity < 1 or new_quantity > book.stock:
        return False
    cart[key] = new_quantity
    return True


def cart_lines():
    """Giá luôn lấy mới từ CSDL; session chỉ lưu {book_id: số lượng}."""
    cart = cart_dict()
    if not cart:
        return []
    book_ids = [int(key) for key in cart]
    books = Book.query.filter(Book.id.in_(book_ids)).all()
    books_by_id = {book.id: book for book in books}

    lines = []
    valid_cart = {}
    for key, quantity in cart.items():
        book_id = int(key)
        book = books_by_id.get(book_id)
        if book is not None:
            valid_cart[key] = quantity
            lines.append({"book": book, "qty": quantity, "total": book.price * quantity})

    if len(valid_cart) != len(cart):  # Bỏ sách đã bị xoá khỏi CSDL.
        session["cart"] = valid_cart
    return lines


def shipping_fee(subtotal):
    return 0 if subtotal >= FREE_SHIP_FROM else SHIPPING_FEE


@shop_bp.route("/")
def home():
    return redirect(url_for("shop.book_list"))


# ① Danh sách sách
@shop_bp.route("/books")
def book_list():
    q = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", type=int)
    query = Book.query
    if q:
        query = query.filter(or_(Book.title.ilike(f"%{q}%"), Book.author.ilike(f"%{q}%")))
    if category_id:
        query = query.filter_by(category_id=category_id)
    page = query.order_by(Book.id).paginate(per_page=12, error_out=False)
    return render_template("shop/book_list.html", page=page, q=q, category_id=category_id,
                           categories=Category.query.order_by(Category.name).all())


@shop_bp.post("/cart/add/<int:id>")
def add_one(id):
    book = db.get_or_404(Book, id)
    cart = cart_dict()
    if increase_cart_quantity(cart, book, 1):
        session["cart"] = cart
        flash(f"Đã thêm 1 × {book.title} vào giỏ hàng.", "success")
    else:
        flash(f"«{book.title}» đã hết hàng hoặc bạn đã chọn hết số còn lại.", "danger")
    return redirect(safe_next(url_for("shop.book_list")))


# ② Chọn sách
@shop_bp.route("/books/<int:id>", methods=["GET", "POST"])
def book_detail(id):
    book = db.get_or_404(Book, id)
    cart = cart_dict()
    have = int(cart.get(str(id), 0))
    room = book.stock - have                       # còn có thể thêm
    form = AddToCartForm()
    if request.method == "POST":
        if form.validate() and increase_cart_quantity(cart, book, form.quantity.data):
            session["cart"] = cart
            flash(f"Đã thêm {form.quantity.data} × {book.title} vào giỏ hàng.", "success")
        else:
            flash(f"Số lượng không hợp lệ (từ 1 đến {max(room, 0)}).", "danger")
        return redirect(url_for("shop.book_detail", id=id))
    return render_template("shop/book_detail.html", book=book, form=form, have=have, room=room)


# ③ Giỏ hàng
@shop_bp.route("/cart")
def cart():
    lines = cart_lines()
    total = sum(line["total"] for line in lines)
    return render_template("shop/cart.html", lines=lines, total=total)


@shop_bp.post("/cart/<int:id>/<action>")
def cart_update(id, action):
    if action not in ("inc", "dec", "remove"):
        abort(404)
    cart = cart_dict()
    key = str(id)
    if key in cart:
        if action == "inc":
            book = db.session.get(Book, id)
            if book is None or not increase_cart_quantity(cart, book, 1):
                flash("Đã đạt số lượng tối đa trong kho.", "warning")
        elif action == "dec":
            cart[key] -= 1
            if cart[key] <= 0:
                del cart[key]
        else:
            del cart[key]
    session["cart"] = cart
    return redirect(url_for("shop.cart"))


@shop_bp.post("/cart/clear")
def cart_clear():
    session.pop("cart", None)
    flash("Đã xoá giỏ hàng.", "info")
    return redirect(url_for("shop.cart"))


# ④ Thông tin khách hàng
@shop_bp.route("/checkout", methods=["GET", "POST"])
def checkout():
    lines = cart_lines()
    if not lines:
        flash("Giỏ hàng trống, hãy chọn sách trước khi đặt hàng.", "warning")
        return redirect(url_for("shop.cart"))
    subtotal = sum(l["total"] for l in lines)
    fee = shipping_fee(subtotal)
    form = CheckoutForm()
    if form.validate_on_submit():
        # kiểm tra lại tồn kho
        short = [f"«{l['book'].title}» (còn {l['book'].stock}, bạn chọn {l['qty']})"
                 for l in lines if l["qty"] > l["book"].stock]
        if short:
            flash("Không đủ hàng: " + "; ".join(short), "danger")
            return redirect(url_for("shop.cart"))
        order = Order(customer_name=form.customer_name.data, phone=form.phone.data,
                      email=form.email.data or None, address=form.address.data,
                      note=form.note.data or None, payment=form.payment.data,
                      subtotal=subtotal, shipping_fee=fee, total=subtotal + fee, status="pending")
        for l in lines:
            order.items.append(OrderItem(book=l["book"], quantity=l["qty"], unit_price=l["book"].price))
            l["book"].stock -= l["qty"]
        order.history.append(OrderHistory(status="pending"))
        db.session.add(order)
        db.session.commit()
        session.pop("cart", None)
        return redirect(url_for("shop.order_success", id=order.id))
    return render_template("shop/checkout.html", form=form, lines=lines, subtotal=subtotal, fee=fee)


# ⑤ Đặt thành công
@shop_bp.route("/orders/<int:id>")
def order_success(id):
    return render_template("shop/order_success.html", order=db.get_or_404(Order, id))
