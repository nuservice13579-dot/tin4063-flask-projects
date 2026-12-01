from datetime import date

from flask import Flask, abort, render_template, request


app = Flask(__name__)
app.json.ensure_ascii = False

# Dữ liệu mẫu của bài lab MiniBlog.
POSTS = [
    {
        "id": 1,
        "title": "Chào Flask",
        "author": "an",
        "created": date(2026, 9, 1),
        "content": (
            "Flask là một micro-framework viết bằng Python, gọn nhẹ, dễ học "
            "và rất phù hợp để bắt đầu làm quen với lập trình web."
        ),
        "tags": ["flask", "python"],
    },
    {
        "id": 2,
        "title": "Routing trong Flask",
        "author": "binh",
        "created": date(2026, 9, 5),
        "content": (
            "Decorator @app.route gắn một URL với một view function. "
            "Có thể dùng biến trong URL như tên người dùng hoặc mã bài viết."
        ),
        "tags": ["flask", "routing"],
    },
    {
        "id": 3,
        "title": "Request và Response trong Flask",
        "author": "an",
        "created": date(2026, 9, 10),
        "content": (
            "Đối tượng request chứa dữ liệu client gửi lên: query string, form, header. "
            "View function xử lý dữ liệu và trả về HTML, JSON hoặc một phản hồi chuyển hướng."
        ),
        "tags": ["flask", "http"],
    },
    {
        "id": 4,
        "title": "Template với Jinja2",
        "author": "chi",
        "created": date(2026, 9, 15),
        "content": (
            "Jinja2 cho phép tách giao diện khỏi mã xử lý, hỗ trợ kế thừa template, "
            "macro, filter và tự động escape dữ liệu khi hiển thị trong HTML."
        ),
        "tags": ["jinja2", "template"],
    },
]


@app.template_filter("ngay")
def format_date(value):
    return value.strftime("%d/%m/%Y")


@app.context_processor
def inject_globals():
    return {
        "site_name": "MiniBlog",
        "current_year": date.today().year,
        "post_count": len(POSTS),
    }


@app.get("/")
def index():
    posts = sorted(POSTS, key=lambda post: post["created"], reverse=True)
    return render_template("index.html", posts=posts)


@app.get("/about")
def about():
    return render_template("about.html")


@app.get("/lien-he")
def contact():
    return render_template("contact.html")


@app.get("/post/<int:post_id>")
def post_detail(post_id):
    post = next((post for post in POSTS if post["id"] == post_id), None)
    if post is None:
        abort(404)
    return render_template("post.html", post=post)


@app.get("/user/<username>")
def user_profile(username):
    posts = [post for post in POSTS if post["author"] == username]
    return render_template("user.html", username=username, posts=posts)


@app.get("/search")
def search():
    query = request.args.get("q", "").strip()
    results = [post for post in POSTS if query and query.lower() in post["title"].lower()]
    return render_template("search.html", query=query, results=results)


@app.get("/api/posts")
def api_posts():
    return [dict(post, created=post["created"].isoformat()) for post in POSTS]


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run()
