from flask import Blueprint, flash, redirect, render_template, request, url_for

from .db import get_db

bp = Blueprint("stock", __name__)


@bp.route("/bestand")
def overview():
    db = get_db()
    rows = db.execute(
        """
        SELECT p.id AS product_id, p.sku, p.name, p.min_stock,
               l.id AS location_id, l.code AS location_code,
               s.quantity
        FROM stock s
        JOIN product p ON p.id = s.product_id
        JOIN location l ON l.id = s.location_id
        WHERE s.quantity > 0
        ORDER BY p.name, l.code
        """
    ).fetchall()
    return render_template("wms/stock/overview.html", rows=rows)


def _products_and_locations(db):
    products = db.execute("SELECT * FROM product ORDER BY name").fetchall()
    locations = db.execute("SELECT * FROM location ORDER BY code").fetchall()
    return products, locations


@bp.route("/wareneingang", methods=("GET", "POST"))
def receipt():
    db = get_db()
    products, locations = _products_and_locations(db)

    if request.method == "POST":
        product_id = request.form.get("product_id")
        location_id = request.form.get("location_id")
        quantity = request.form.get("quantity", "").strip()
        note = request.form.get("note", "").strip()

        error = None
        if not product_id or not location_id:
            error = "Artikel und Lagerplatz müssen ausgewählt werden."
        elif not quantity.isdigit() or int(quantity) <= 0:
            error = "Menge muss eine positive ganze Zahl sein."

        if error is None:
            quantity = int(quantity)
            db.execute(
                """
                INSERT INTO stock (product_id, location_id, quantity)
                VALUES (?, ?, ?)
                ON CONFLICT(product_id, location_id)
                DO UPDATE SET quantity = quantity + excluded.quantity
                """,
                (product_id, location_id, quantity),
            )
            db.execute(
                "INSERT INTO movement (product_id, location_id, type, quantity, note) "
                "VALUES (?, ?, 'IN', ?, ?)",
                (product_id, location_id, quantity, note),
            )
            db.commit()
            flash(f"Wareneingang über {quantity} Stück wurde gebucht.", "success")
            return redirect(url_for("stock.receipt"))

        flash(error, "error")

    return render_template("wms/stock/receipt.html", products=products, locations=locations)


@bp.route("/warenausgang", methods=("GET", "POST"))
def issue():
    db = get_db()
    products, locations = _products_and_locations(db)

    if request.method == "POST":
        product_id = request.form.get("product_id")
        location_id = request.form.get("location_id")
        quantity = request.form.get("quantity", "").strip()
        note = request.form.get("note", "").strip()

        error = None
        if not product_id or not location_id:
            error = "Artikel und Lagerplatz müssen ausgewählt werden."
        elif not quantity.isdigit() or int(quantity) <= 0:
            error = "Menge muss eine positive ganze Zahl sein."

        current = None
        if error is None:
            quantity = int(quantity)
            current = db.execute(
                "SELECT quantity FROM stock WHERE product_id = ? AND location_id = ?",
                (product_id, location_id),
            ).fetchone()
            available = current["quantity"] if current else 0
            if quantity > available:
                error = f"Nicht genug Bestand am Lagerplatz (verfügbar: {available})."

        if error is None:
            db.execute(
                "UPDATE stock SET quantity = quantity - ? WHERE product_id = ? AND location_id = ?",
                (quantity, product_id, location_id),
            )
            db.execute(
                "INSERT INTO movement (product_id, location_id, type, quantity, note) "
                "VALUES (?, ?, 'OUT', ?, ?)",
                (product_id, location_id, quantity, note),
            )
            db.commit()
            flash(f"Warenausgang über {quantity} Stück wurde gebucht.", "success")
            return redirect(url_for("stock.issue"))

        flash(error, "error")

    return render_template("wms/stock/issue.html", products=products, locations=locations)


@bp.route("/bewegungen")
def history():
    db = get_db()
    movements = db.execute(
        """
        SELECT m.*, p.sku, p.name AS product_name, l.code AS location_code
        FROM movement m
        JOIN product p ON p.id = m.product_id
        JOIN location l ON l.id = m.location_id
        ORDER BY m.created_at DESC, m.id DESC
        LIMIT 200
        """
    ).fetchall()
    return render_template("wms/stock/history.html", movements=movements)
