from flask import Blueprint, flash, redirect, render_template, request, url_for

from .db import get_db

bp = Blueprint("products", __name__, url_prefix="/produkte")


@bp.route("/")
def list_products():
    db = get_db()
    products = db.execute(
        """
        SELECT p.*, COALESCE(SUM(s.quantity), 0) AS total_quantity
        FROM product p
        LEFT JOIN stock s ON s.product_id = p.id
        GROUP BY p.id
        ORDER BY p.name
        """
    ).fetchall()
    return render_template("wms/products/list.html", products=products)


@bp.route("/neu", methods=("GET", "POST"))
def create():
    if request.method == "POST":
        sku = request.form["sku"].strip()
        name = request.form["name"].strip()
        description = request.form.get("description", "").strip()
        min_stock = request.form.get("min_stock", "0").strip() or "0"

        error = None
        if not sku:
            error = "SKU wird benötigt."
        elif not name:
            error = "Name wird benötigt."
        elif not min_stock.isdigit():
            error = "Mindestbestand muss eine ganze Zahl sein."

        if error is None:
            db = get_db()
            try:
                db.execute(
                    "INSERT INTO product (sku, name, description, min_stock) VALUES (?, ?, ?, ?)",
                    (sku, name, description, int(min_stock)),
                )
                db.commit()
            except db.IntegrityError:
                error = f"Artikel mit SKU '{sku}' existiert bereits."
            else:
                flash(f"Artikel '{name}' wurde angelegt.", "success")
                return redirect(url_for("products.list_products"))

        flash(error, "error")

    return render_template("wms/products/form.html", product=None)


@bp.route("/<int:product_id>/bearbeiten", methods=("GET", "POST"))
def edit(product_id):
    db = get_db()
    product = db.execute("SELECT * FROM product WHERE id = ?", (product_id,)).fetchone()
    if product is None:
        flash("Artikel wurde nicht gefunden.", "error")
        return redirect(url_for("products.list_products"))

    if request.method == "POST":
        name = request.form["name"].strip()
        description = request.form.get("description", "").strip()
        min_stock = request.form.get("min_stock", "0").strip() or "0"

        error = None
        if not name:
            error = "Name wird benötigt."
        elif not min_stock.isdigit():
            error = "Mindestbestand muss eine ganze Zahl sein."

        if error is None:
            db.execute(
                "UPDATE product SET name = ?, description = ?, min_stock = ? WHERE id = ?",
                (name, description, int(min_stock), product_id),
            )
            db.commit()
            flash(f"Artikel '{name}' wurde aktualisiert.", "success")
            return redirect(url_for("products.list_products"))

        flash(error, "error")

    return render_template("wms/products/form.html", product=product)


@bp.route("/<int:product_id>/loeschen", methods=("POST",))
def delete(product_id):
    db = get_db()
    in_use = db.execute(
        "SELECT COUNT(*) AS c FROM stock WHERE product_id = ? AND quantity > 0", (product_id,)
    ).fetchone()["c"]
    if in_use:
        flash("Artikel hat noch Bestand und kann nicht gelöscht werden.", "error")
        return redirect(url_for("products.list_products"))

    db.execute("DELETE FROM stock WHERE product_id = ?", (product_id,))
    db.execute("DELETE FROM product WHERE id = ?", (product_id,))
    db.commit()
    flash("Artikel wurde gelöscht.", "success")
    return redirect(url_for("products.list_products"))
