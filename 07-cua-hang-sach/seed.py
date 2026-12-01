from datetime import datetime, timedelta
from extensions import db
from models import (Book, Category, Order, OrderItem, OrderHistory, SHIPPING_FEE, FREE_SHIP_FROM)


def run():
    if Category.query.count():
        return
    cats = {n: Category(name=n) for n in
            ["Lập trình", "Cơ sở dữ liệu", "Công cụ", "Mạng", "Kỹ năng lập trình", "Thiết kế"]}
    db.session.add_all(cats.values())
    data = [
        ("Lập trình Python cơ bản", "Nguyễn Văn A", "NXB Đại học Huế", 2024, 95000, 30, "Lập trình"),
        ("Giáo trình Flask", "Miguel Grinberg", "NXB O'Reilly", 2018, 120000, 20, "Lập trình"),
        ("Cơ sở dữ liệu", "Trần Văn B", "NXB Giáo dục", 2020, 85000, 0, "Cơ sở dữ liệu"),
        ("Pro Git", "Scott Chacon", "NXB Apress", 2014, 150000, 15, "Công cụ"),
        ("Mạng máy tính", "Lê Văn C", "NXB Bách khoa", 2021, 110000, 12, "Mạng"),
        ("Clean Code", "Robert C. Martin", "NXB Prentice Hall", 2008, 180000, 5, "Kỹ năng lập trình"),
    ]
    books = {}
    for title, author, pub, year, price, stock, cat in data:
        books[title] = Book(title=title, author=author, publisher=pub, year=year, price=price,
                            stock=stock, category=cats[cat],
                            description=f"{title} – tài liệu tham khảo dành cho sinh viên Công nghệ thông tin.")
        db.session.add(books[title])
    db.session.flush()

    def order(name, phone, addr, items, status, days_ago, payment="cod", note=None):
        created = datetime.now() - timedelta(days=days_ago, minutes=5)
        sub = sum(books[t].price * q for t, q in items)
        fee = 0 if sub >= FREE_SHIP_FROM else SHIPPING_FEE
        o = Order(customer_name=name, phone=phone, address=addr, payment=payment, note=note,
                  subtotal=sub, shipping_fee=fee, total=sub + fee, status=status, created_at=created)
        o.history.append(OrderHistory(status="pending", created_at=created))
        if status in ("shipping", "done"):
            o.history.append(OrderHistory(status="shipping", created_at=created + timedelta(hours=3)))
        if status == "done":
            o.history.append(OrderHistory(status="done", created_at=created + timedelta(hours=30)))
        if status == "cancelled":
            o.history.append(OrderHistory(status="cancelled", created_at=created + timedelta(hours=2)))
        for t, q in items:
            o.items.append(OrderItem(book=books[t], quantity=q, unit_price=books[t].price))
            if status != "cancelled":
                books[t].stock -= q
        db.session.add(o)

    order("Khách mẫu 3", "0000000001", "Địa chỉ minh họa 1", [("Pro Git", 1)], "done", 6)
    order("Khách mẫu 4", "0000000002", "Địa chỉ minh họa 2", [("Lập trình Python cơ bản", 1)], "cancelled", 5)
    order("Khách mẫu 2", "0000000003", "Địa chỉ minh họa 3", [("Mạng máy tính", 2)], "done", 3, "transfer")
    order("Khách mẫu 2", "0000000003", "Địa chỉ minh họa 3", [("Giáo trình Flask", 1), ("Pro Git", 1)], "shipping", 1)
    order("Khách mẫu 6", "0000000004", "Địa chỉ minh họa 4", [("Pro Git", 1), ("Lập trình Python cơ bản", 1)], "pending", 2)
    order("Khách mẫu 5", "0000000005", "Địa chỉ minh họa 5", [("Mạng máy tính", 1), ("Giáo trình Flask", 1)], "pending", 1)
    order("Khách mẫu 1", "0000000006", "Địa chỉ minh họa 6",
          [("Lập trình Python cơ bản", 2), ("Giáo trình Flask", 1), ("Pro Git", 1)], "pending", 0,
          note="Giao giờ hành chính")
    db.session.commit()
