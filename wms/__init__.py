import os

from flask import Flask, render_template

from . import db as db_module


def create_app(test_config=None):
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = Flask(
        __name__,
        instance_relative_config=True,
        template_folder=os.path.join(project_root, "templates"),
        static_folder=os.path.join(project_root, "static"),
    )
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATABASE=os.path.join(app.instance_path, "wms.sqlite3"),
    )

    if test_config is not None:
        app.config.from_mapping(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    db_module.init_app(app)

    is_new_db = not os.path.exists(app.config["DATABASE"])
    if is_new_db:
        with app.app_context():
            db_module.init_db()

    from . import products, locations, stock

    app.register_blueprint(products.bp)
    app.register_blueprint(locations.bp)
    app.register_blueprint(stock.bp)

    @app.route("/")
    def dashboard():
        db = db_module.get_db()
        product_count = db.execute("SELECT COUNT(*) AS c FROM product").fetchone()["c"]
        location_count = db.execute("SELECT COUNT(*) AS c FROM location").fetchone()["c"]
        low_stock = db.execute(
            """
            SELECT p.id, p.sku, p.name, p.min_stock,
                   COALESCE(SUM(s.quantity), 0) AS total_quantity
            FROM product p
            LEFT JOIN stock s ON s.product_id = p.id
            GROUP BY p.id
            HAVING total_quantity < p.min_stock
            ORDER BY p.name
            """
        ).fetchall()
        recent_movements = db.execute(
            """
            SELECT m.*, p.sku, p.name AS product_name, l.code AS location_code
            FROM movement m
            JOIN product p ON p.id = m.product_id
            JOIN location l ON l.id = m.location_id
            ORDER BY m.created_at DESC, m.id DESC
            LIMIT 10
            """
        ).fetchall()
        return render_template(
            "wms/index.html",
            product_count=product_count,
            location_count=location_count,
            low_stock=low_stock,
            recent_movements=recent_movements,
        )

    return app
