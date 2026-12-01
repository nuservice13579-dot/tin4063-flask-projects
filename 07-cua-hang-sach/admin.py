import os
import uuid
from datetime import datetime, timedelta, date, time
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from sqlalchemy import func, or_
from werkzeug.datastructures import FileStorage
from extensions import db
from models import Book, Category, Order, STATUS, NEXT, CAN_CANCEL, LOW_STOCK
from forms import BookForm, CategoryForm

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def save_image(file):
    ext = file.filename.rsplit(".", 1)[-1].lower()
    name = f"{uuid.uuid4().hex}.{ext}"
    file.save(os.path.join(current_app.config["UPLOAD_FOLDER"], name))
    return name


def delete_image(name):
    if name:
        path = os.path.join(current_app.config["UPLOAD_FOLDER"], name)
        if os.path.exists(path):
            os.remove(path)


# ⑥ Tổng quan
@admin_bp.route("/")
def dashboard():
    now = datetime.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    total_books = db.session.query(func.count(Book.id)).scalar()
    pending = db.session.query(func.count(Order.id)).filter(Order.status == "pending").scalar()
    revenue = (db.session.query(func.coalesce(func.sum(Order.total), 0))
               .filter(Order.status == "done", Order.created_at >= month_start).scalar())
    low_books = Book.query.filter(Book.stock <= LOW_STOCK).order_by(Book.stock, Book.title).all()
    latest = Order.query.order_by(Order.id.desc()).limit(5).all()

    days = [date.today() - timedelta(days=i) for i in range(6, -1, -1)]
    rows = (db.session.query(func.date(Order.created_at), func.sum(Order.total))
            .filter(Order.status == "done", Order.created_at >= datetime.combine(days[0], time.min))
            .group_by(func.date(Order.created_at)).all())
    by_day = {d: int(v) for d, v in rows}
    chart = [(d, by_day.get(d.isoformat(), 0)) for d in days]
    return render_template("admin/dashboard.html", total_books=total_books, pending=pending,
                           revenue=revenue, month=now.month, low_books=low_books, latest=latest,
                           chart=chart, chart_max=max([v for _, v in chart] + [1]))


# ⑦ Quản lý sách
@admin_bp.route("/books")
def books():
    q = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", type=int)
    stock = request.args.get("stock", "")
    query = Book.query
    if q:
        query = query.filter(or_(Book.title.ilike(f"%{q}%"), Book.author.ilike(f"%{q}%")))
    if category_id:
        query = query.filter(Book.category_id == category_id)
    if stock == "in":
        query = query.filter(Book.stock > 0)
    elif stock == "low":
        query = query.filter(Book.stock <= LOW_STOCK)
    elif stock == "out":
        query = query.filter(Book.stock == 0)
    page = query.order_by(Book.id.desc()).paginate(per_page=5, error_out=False)
    return render_template("admin/books.html", page=page, q=q, category_id=category_id, stock=stock,
                           categories=Category.query.order_by(Category.name).all(),
                           total=Book.query.count())


# ⑧ Thêm / sửa sách (dùng chung một form, một template)
@admin_bp.route("/books/new", methods=["GET", "POST"], endpoint="book_new")
@admin_bp.route("/books/<int:id>/edit", methods=["GET", "POST"], endpoint="book_edit")
def book_form(id=None):
    book = db.get_or_404(Book, id) if id else None
    categories = Category.query.order_by(Category.name).all()
    if not categories:
        flash("Hãy tạo danh mục trước khi thêm sách.", "warning")
        return redirect(url_for("admin.categories"))
    form = BookForm(obj=book)
    form.book_id = id
    form.category_id.choices = [(c.id, c.name) for c in categories]
    if form.validate_on_submit():
        if book is None:
            book = Book()
            db.session.add(book)
        for f in ("title", "author", "category_id", "publisher", "year", "price", "stock", "description"):
            setattr(book, f, getattr(form, f).data)
        file = form.image.data
        if isinstance(file, FileStorage) and file.filename:   # chọn ảnh mới -> xoá ảnh cũ
            delete_image(book.image)
            book.image = save_image(file)
        db.session.commit()
        flash("Đã lưu sách.", "success")
        return redirect(url_for("admin.books"))
    return render_template("admin/book_form.html", form=form, book=book)


@admin_bp.post("/books/<int:id>/delete")
def book_delete(id):
    book = db.get_or_404(Book, id)
    if book.order_items:
        flash(f"Không thể xoá «{book.title}»: sách đã có trong đơn hàng.", "danger")
    else:
        delete_image(book.image)
        db.session.delete(book)
        db.session.commit()
        flash("Đã xoá sách.", "success")
    return redirect(url_for("admin.books"))


# ⑨ Danh mục (thêm / sửa ngay trên trang, form bên phải)
@admin_bp.route("/categories", methods=["GET", "POST"], endpoint="categories")
@admin_bp.route("/categories/<int:id>/edit", methods=["GET", "POST"], endpoint="category_edit")
def category_page(id=None):
    cat = db.get_or_404(Category, id) if id else None
    form = CategoryForm(obj=cat)
    form.category_id = id
    if form.validate_on_submit():
        if cat is None:
            cat = Category()
            db.session.add(cat)
        cat.name = form.name.data
        db.session.commit()
        flash("Đã lưu danh mục.", "success")
        return redirect(url_for("admin.categories"))
    rows = (db.session.query(Category, func.count(Book.id)).outerjoin(Book)
            .group_by(Category.id).order_by(Category.name).all())
    return render_template("admin/categories.html", rows=rows, form=form, editing=cat)


@admin_bp.post("/categories/<int:id>/delete")
def category_delete(id):
    cat = db.get_or_404(Category, id)
    n = len(cat.books)
    if n:
        flash(f"Không thể xoá \"{cat.name}\": còn {n} sách.", "danger")
    else:
        db.session.delete(cat)
        db.session.commit()
        flash("Đã xoá danh mục.", "success")
    return redirect(url_for("admin.categories"))


# ⑩ Danh sách đơn hàng
@admin_bp.route("/orders")
def orders():
    status = request.args.get("status", "")
    q = request.args.get("q", "").strip()
    counts = dict(db.session.query(Order.status, func.count(Order.id)).group_by(Order.status).all())
    query = Order.query
    if q:
        conds = [Order.customer_name.ilike(f"%{q}%"), Order.phone.ilike(f"%{q}%")]
        if q.lstrip("#").isdigit():
            conds.append(Order.id == int(q.lstrip("#")))
        query = query.filter(or_(*conds))
    if status in STATUS:
        query = query.filter(Order.status == status)
    total_value = query.with_entities(func.coalesce(func.sum(Order.total), 0)).scalar()
    page = query.order_by(Order.id.desc()).paginate(per_page=10, error_out=False)
    return render_template("admin/orders.html", page=page, status=status, q=q, counts=counts,
                           all_count=sum(counts.values()), total_value=total_value)


# ⑪ Chi tiết đơn hàng
@admin_bp.route("/orders/<int:id>")
def order_detail(id):
    order = db.get_or_404(Order, id)
    return render_template("admin/order_detail.html", order=order,
                           next_states=NEXT.get(order.status, []),
                           can_cancel=order.status in CAN_CANCEL)


@admin_bp.post("/orders/<int:id>/status")
def order_status(id):
    order = db.get_or_404(Order, id)
    new = request.form.get("status", "")
    if new == "cancelled" and order.status in CAN_CANCEL:
        for it in order.items:                    # hoàn lại tồn kho
            it.book.stock += it.quantity
        order.change_status("cancelled")
        flash("Đã huỷ đơn và hoàn lại tồn kho.", "success")
    elif new in NEXT.get(order.status, []):
        order.change_status(new)
        flash(f"Đã chuyển đơn sang «{STATUS[new][0]}».", "success")
    else:
        flash("Không thể chuyển trạng thái này.", "danger")
    db.session.commit()
    return redirect(url_for("admin.order_detail", id=id))
