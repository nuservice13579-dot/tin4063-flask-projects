from datetime import datetime
from extensions import db

# trạng thái: khóa -> (nhãn, màu Bootstrap)
STATUS = {
    "pending": ("Chờ xác nhận", "warning"),
    "shipping": ("Đang giao", "primary"),
    "done": ("Hoàn tất", "success"),
    "cancelled": ("Đã huỷ", "secondary"),
}
NEXT = {"pending": ["shipping"], "shipping": ["done"]}   # chuyển tiếp hợp lệ
CAN_CANCEL = ("pending", "shipping")
PAYMENTS = {"cod": "Tiền mặt khi nhận hàng", "transfer": "Chuyển khoản"}
LOW_STOCK = 5
SHIPPING_FEE = 20000
FREE_SHIP_FROM = 200000


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    books = db.relationship("Book", back_populates="category")


class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    publisher = db.Column(db.String(100))
    year = db.Column(db.Integer)
    price = db.Column(db.Integer, nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    description = db.Column(db.Text)
    image = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.now)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)
    category = db.relationship("Category", back_populates="books")
    order_items = db.relationship("OrderItem", back_populates="book")


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    email = db.Column(db.String(120))
    address = db.Column(db.String(255), nullable=False)
    note = db.Column(db.Text)
    payment = db.Column(db.String(20), default="cod")
    subtotal = db.Column(db.Integer, nullable=False)
    shipping_fee = db.Column(db.Integer, nullable=False, default=0)
    total = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, default=datetime.now)
    items = db.relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    history = db.relationship("OrderHistory", order_by="OrderHistory.id", cascade="all, delete-orphan")

    def change_status(self, status):
        self.status = status
        self.history.append(OrderHistory(status=status))


class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("book.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Integer, nullable=False)   # giá tại thời điểm đặt
    order = db.relationship("Order", back_populates="items")
    book = db.relationship("Book", back_populates="order_items")

    @property
    def line_total(self):
        return self.unit_price * self.quantity


class OrderHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
