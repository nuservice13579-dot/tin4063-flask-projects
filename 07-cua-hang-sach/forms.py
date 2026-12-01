from datetime import date
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from sqlalchemy import func
from werkzeug.datastructures import FileStorage
from wtforms import StringField, IntegerField, TextAreaField, SelectField, RadioField
from wtforms.validators import (DataRequired, InputRequired, Length, Email, Optional,
                                NumberRange, Regexp, ValidationError)
from models import Book, Category, PAYMENTS


def strip(v):
    return v.strip() if isinstance(v, str) else v


class AddToCartForm(FlaskForm):
    quantity = IntegerField("Số lượng", default=1, validators=[InputRequired()])


class CheckoutForm(FlaskForm):
    customer_name = StringField("Họ tên", filters=[strip],
                                validators=[DataRequired("Vui lòng nhập họ tên."), Length(max=100)])
    phone = StringField("Số điện thoại", filters=[strip], validators=[
        DataRequired("Vui lòng nhập số điện thoại."),
        Regexp(r"^0\d{9}$", message="Số điện thoại gồm 10 chữ số, bắt đầu bằng 0.")])
    email = StringField("Email", filters=[strip],
                        validators=[Optional(), Email("Email không đúng định dạng.")])
    address = StringField("Địa chỉ giao hàng", filters=[strip],
                          validators=[DataRequired("Vui lòng nhập địa chỉ."), Length(max=255)])
    note = TextAreaField("Ghi chú", filters=[strip], validators=[Optional()])
    payment = RadioField("Thanh toán", choices=list(PAYMENTS.items()), default="cod")


class CategoryForm(FlaskForm):
    category_id = None   # gán id khi đang sửa

    name = StringField("Tên", filters=[strip],
                       validators=[DataRequired("Vui lòng nhập tên danh mục."), Length(max=100)])

    def validate_name(self, field):
        q = Category.query.filter(func.lower(Category.name) == field.data.lower())
        if self.category_id:
            q = q.filter(Category.id != self.category_id)
        if q.first():
            raise ValidationError("Danh mục đã tồn tại.")


class BookForm(FlaskForm):
    book_id = None   # gán id khi đang sửa

    title = StringField("Tên sách", filters=[strip],
                        validators=[DataRequired("Vui lòng nhập tên sách."), Length(max=200)])
    author = StringField("Tác giả", filters=[strip],
                         validators=[DataRequired("Vui lòng nhập tác giả."), Length(max=100)])
    category_id = SelectField("Danh mục", coerce=int, validators=[DataRequired("Chọn danh mục.")])
    publisher = StringField("Nhà xuất bản", filters=[strip], validators=[Optional(), Length(max=100)])
    year = IntegerField("Năm xuất bản", validators=[Optional()])
    price = IntegerField("Giá (đồng)", validators=[
        InputRequired("Vui lòng nhập giá."), NumberRange(min=1000, message="Giá tối thiểu 1.000 đ.")])
    stock = IntegerField("Tồn kho", validators=[
        InputRequired("Vui lòng nhập tồn kho."), NumberRange(min=0, message="Tồn kho không âm.")])
    description = TextAreaField("Mô tả", filters=[strip], validators=[Optional()])
    image = FileField("Ảnh bìa", validators=[FileAllowed(["jpg", "jpeg", "png", "webp"],
                                                        "Chỉ nhận JPG, PNG, WEBP.")])

    def validate_title(self, field):
        q = Book.query.filter(func.lower(Book.title) == field.data.lower())
        if self.book_id:
            q = q.filter(Book.id != self.book_id)
        if q.first():
            raise ValidationError("Tên sách đã tồn tại.")

    def validate_year(self, field):
        if field.data is not None and not 1900 <= field.data <= date.today().year:
            raise ValidationError(f"Năm từ 1900 đến {date.today().year}.")

    def validate_image(self, field):
        f = field.data
        if isinstance(f, FileStorage) and f.filename:
            f.stream.seek(0, 2)
            size = f.stream.tell()
            f.stream.seek(0)
            if size > 2 * 1024 * 1024:
                raise ValidationError("Ảnh tối đa 2 MB.")
