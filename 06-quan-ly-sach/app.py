import os
from math import isfinite
from secrets import token_hex
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or token_hex(32)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///books.db"
db = SQLAlchemy(app)


# ---------------------------------------------------------------- MODELS
class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255))
    books = db.relationship("Book", backref="category", cascade="all, delete-orphan")


class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100))
    year = db.Column(db.Integer)
    price = db.Column(db.Float, default=0)
    quantity = db.Column(db.Integer, default=0)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)


@app.template_filter("vnd")
def vnd(value):
    return "{:,.0f} ₫".format(value or 0).replace(",", ".")


# ------------------------------------------------------------- DASHBOARD
@app.route("/")
def dashboard():
    total_categories = Category.query.count()
    total_books = Book.query.count()
    total_quantity = db.session.query(func.coalesce(func.sum(Book.quantity), 0)).scalar()
    total_value = db.session.query(
        func.coalesce(func.sum(Book.price * Book.quantity), 0)
    ).scalar()

    stats = (
        db.session.query(Category, func.count(Book.id))
        .outerjoin(Book)
        .group_by(Category.id)
        .order_by(func.count(Book.id).desc())
        .all()
    )
    latest_books = Book.query.order_by(Book.id.desc()).limit(5).all()
    return render_template(
        "dashboard.html",
        total_categories=total_categories,
        total_books=total_books,
        total_quantity=total_quantity,
        total_value=total_value,
        stats=stats,
        max_count=max([c for _, c in stats], default=1) or 1,
        latest_books=latest_books,
    )


# ------------------------------------------------------------ CATEGORIES
@app.route("/categories")
def category_list():
    rows = (
        db.session.query(Category, func.count(Book.id))
        .outerjoin(Book)
        .group_by(Category.id)
        .order_by(Category.name)
        .all()
    )
    return render_template("category_list.html", rows=rows)


@app.route("/categories/add", methods=["GET", "POST"])
def category_add():
    if request.method == "POST":
        name = request.form["name"].strip()
        if not name:
            flash("Tên danh mục không được để trống.", "danger")
        elif Category.query.filter_by(name=name).first():
            flash("Danh mục này đã tồn tại.", "danger")
        else:
            db.session.add(Category(name=name, description=request.form["description"].strip()))
            db.session.commit()
            flash("Đã thêm danh mục.", "success")
            return redirect(url_for("category_list"))
    return render_template("category_form.html", category=None)


@app.route("/categories/<int:id>/edit", methods=["GET", "POST"])
def category_edit(id):
    category = db.get_or_404(Category, id)
    if request.method == "POST":
        name = request.form["name"].strip()
        duplicate = Category.query.filter(Category.name == name, Category.id != id).first()
        if not name:
            flash("Tên danh mục không được để trống.", "danger")
        elif duplicate:
            flash("Tên danh mục đã được dùng.", "danger")
        else:
            category.name = name
            category.description = request.form["description"].strip()
            db.session.commit()
            flash("Đã cập nhật danh mục.", "success")
            return redirect(url_for("category_list"))
    return render_template("category_form.html", category=category)


@app.route("/categories/<int:id>/delete", methods=["POST"])
def category_delete(id):
    category = db.get_or_404(Category, id)
    db.session.delete(category)  # xóa luôn các sách thuộc danh mục
    db.session.commit()
    flash("Đã xóa danh mục và các sách bên trong.", "success")
    return redirect(url_for("category_list"))


# ----------------------------------------------------------------- BOOKS
@app.route("/books")
def book_list():
    category_id = request.args.get("category_id", type=int)
    q = request.args.get("q", "").strip()
    query = Book.query
    if category_id:
        query = query.filter_by(category_id=category_id)
    if q:
        query = query.filter(Book.title.ilike(f"%{q}%") | Book.author.ilike(f"%{q}%"))
    return render_template(
        "book_list.html",
        books=query.order_by(Book.id.desc()).all(),
        categories=Category.query.order_by(Category.name).all(),
        category_id=category_id,
        q=q,
    )


def read_book_form():
    return {
        "title": request.form.get("title", "").strip(),
        "author": request.form.get("author", "").strip(),
        "year": request.form.get("year", type=int),
        "price": request.form.get("price", "").strip(),
        "quantity": request.form.get("quantity", "").strip(),
        "category_id": request.form.get("category_id", type=int),
    }


def fill_book(book, values):
    if not values["title"] or not values["category_id"]:
        flash("Vui lòng nhập tên sách và chọn danh mục.", "danger")
        return False

    try:
        price = float(values["price"] or 0)
        quantity = int(values["quantity"] or 0)
    except ValueError:
        flash("Giá phải là số và số lượng phải là số nguyên.", "danger")
        return False

    if not isfinite(price):
        flash("Giá không hợp lệ.", "danger")
        return False
    if price < 0 or quantity < 0:
        flash("Giá và số lượng không được âm.", "danger")
        return False

    book.title = values["title"]
    book.author = values["author"]
    book.year = values["year"]
    book.price = price
    book.quantity = quantity
    book.category_id = values["category_id"]
    return True


@app.route("/books/add", methods=["GET", "POST"])
def book_add():
    categories = Category.query.order_by(Category.name).all()
    if not categories:
        flash("Hãy tạo danh mục trước khi thêm sách.", "warning")
        return redirect(url_for("category_add"))
    if request.method == "POST":
        form_values = read_book_form()
        book = Book()
        if fill_book(book, form_values):
            db.session.add(book)
            db.session.commit()
            flash("Đã thêm sách.", "success")
            return redirect(url_for("book_list", category_id=book.category_id))
    else:
        form_values = {"category_id": request.args.get("category_id", type=int)}
    return render_template("book_form.html", book=form_values, categories=categories, editing=False)


@app.route("/books/<int:id>/edit", methods=["GET", "POST"])
def book_edit(id):
    book = db.get_or_404(Book, id)
    categories = Category.query.order_by(Category.name).all()
    if request.method == "POST" and fill_book(book, read_book_form()):
        db.session.commit()
        flash("Đã cập nhật sách.", "success")
        return redirect(url_for("book_list", category_id=book.category_id))
    return render_template("book_form.html", book=book, categories=categories, editing=True)


@app.route("/books/<int:id>/delete", methods=["POST"])
def book_delete(id):
    book = db.get_or_404(Book, id)
    category_id = book.category_id
    db.session.delete(book)
    db.session.commit()
    flash("Đã xóa sách.", "success")
    return redirect(url_for("book_list", category_id=category_id))


# ------------------------------------------------------------- DỮ LIỆU MẪU
def seed():
    if Category.query.count():
        return
    data = {
        "Văn học": [("Dế Mèn phiêu lưu ký", "Tô Hoài", 1941, 55000, 20),
                    ("Truyện Kiều", "Nguyễn Du", 1820, 70000, 12)],
        "Khoa học – Công nghệ": [("Lược sử thời gian", "Stephen Hawking", 1988, 120000, 8),
                                 ("Python cơ bản", "Nhiều tác giả", 2022, 150000, 3)],
        "Kỹ năng sống": [("Đắc nhân tâm", "Dale Carnegie", 1936, 86000, 30)],
        "Thiếu nhi": [],
    }
    for name, books in data.items():
        cat = Category(name=name, description=f"Các đầu sách thuộc nhóm {name.lower()}")
        db.session.add(cat)
        for t, a, y, p, q in books:
            cat.books.append(Book(title=t, author=a, year=y, price=p, quantity=q))
    db.session.commit()


with app.app_context():
    db.create_all()
    seed()

if __name__ == "__main__":
    app.run()
