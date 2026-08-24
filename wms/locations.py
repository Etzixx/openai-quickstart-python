from flask import Blueprint, flash, redirect, render_template, request, url_for

from .db import get_db

bp = Blueprint("locations", __name__, url_prefix="/lagerplaetze")


@bp.route("/")
def list_locations():
    db = get_db()
    locations = db.execute(
        """
        SELECT l.*, COALESCE(SUM(s.quantity), 0) AS total_quantity
        FROM location l
        LEFT JOIN stock s ON s.location_id = l.id
        GROUP BY l.id
        ORDER BY l.code
        """
    ).fetchall()
    return render_template("wms/locations/list.html", locations=locations)


@bp.route("/neu", methods=("GET", "POST"))
def create():
    if request.method == "POST":
        code = request.form["code"].strip()
        description = request.form.get("description", "").strip()

        error = None
        if not code:
            error = "Platz-Code wird benötigt."

        if error is None:
            db = get_db()
            try:
                db.execute(
                    "INSERT INTO location (code, description) VALUES (?, ?)",
                    (code, description),
                )
                db.commit()
            except db.IntegrityError:
                error = f"Lagerplatz '{code}' existiert bereits."
            else:
                flash(f"Lagerplatz '{code}' wurde angelegt.", "success")
                return redirect(url_for("locations.list_locations"))

        flash(error, "error")

    return render_template("wms/locations/form.html", location=None)


@bp.route("/<int:location_id>/bearbeiten", methods=("GET", "POST"))
def edit(location_id):
    db = get_db()
    location = db.execute("SELECT * FROM location WHERE id = ?", (location_id,)).fetchone()
    if location is None:
        flash("Lagerplatz wurde nicht gefunden.", "error")
        return redirect(url_for("locations.list_locations"))

    if request.method == "POST":
        description = request.form.get("description", "").strip()
        db.execute(
            "UPDATE location SET description = ? WHERE id = ?",
            (description, location_id),
        )
        db.commit()
        flash(f"Lagerplatz '{location['code']}' wurde aktualisiert.", "success")
        return redirect(url_for("locations.list_locations"))

    return render_template("wms/locations/form.html", location=location)


@bp.route("/<int:location_id>/loeschen", methods=("POST",))
def delete(location_id):
    db = get_db()
    in_use = db.execute(
        "SELECT COUNT(*) AS c FROM stock WHERE location_id = ? AND quantity > 0", (location_id,)
    ).fetchone()["c"]
    if in_use:
        flash("Lagerplatz hat noch Bestand und kann nicht gelöscht werden.", "error")
        return redirect(url_for("locations.list_locations"))

    db.execute("DELETE FROM stock WHERE location_id = ?", (location_id,))
    db.execute("DELETE FROM location WHERE id = ?", (location_id,))
    db.commit()
    flash("Lagerplatz wurde gelöscht.", "success")
    return redirect(url_for("locations.list_locations"))
