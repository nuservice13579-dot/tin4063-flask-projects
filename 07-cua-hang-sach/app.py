from secrets import token_hex
import os
from flask import Flask, session, request, url_for
from extensions import db, csrf

basedir = os.path.abspath(os.path.dirname(__file__))


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or token_hex(32),
        SQLALCHEMY_DATABASE_URI="sqlite:///" + os.path.join(basedir, "nhasach.db"),
        UPLOAD_FOLDER=os.path.join(basedir, "static", "uploads"),
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)

    import models
    from shop import shop_bp
    from admin import admin_bp
    app.register_blueprint(shop_bp)
    app.register_blueprint(admin_bp)

    app.jinja_env.globals.update(STATUS=models.STATUS, PAYMENTS=models.PAYMENTS, LOW_STOCK=models.LOW_STOCK)

    @app.template_filter("vnd")
    def vnd(v):
        return "{:,}".format(int(v or 0)).replace(",", ".") + " đ"

    @app.template_filter("dt")
    def dt(v, fmt="%d/%m/%Y"):
        return v.strftime(fmt) if v else ""

    @app.template_global()
    def page_url(n):
        """URL của trang n, giữ nguyên các bộ lọc hiện tại."""
        args = request.args.to_dict()
        args["page"] = n
        return url_for(request.endpoint, **(request.view_args or {}), **args)

    @app.context_processor
    def inject():
        ctx = {"cart_count": sum(session.get("cart", {}).values())}
        if request.blueprint == "admin":
            ctx["pending_count"] = models.Order.query.filter_by(status="pending").count()
        return ctx

    # Tạo bảng (nếu chưa có) và nạp dữ liệu mẫu ở lần chạy đầu
    with app.app_context():
        db.create_all()
        import seed
        seed.run()

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
