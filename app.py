import os
from datetime import datetime
from functools import wraps

import pandas as pd
from flask import Flask, flash, redirect, render_template, request, send_file, session, url_for

import database
from scraper import fetch_product_india

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")

EXPORT_DIR = os.path.join(os.path.dirname(__file__), "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

database.init_db()


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to access this feature.", "info")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


@app.route("/")
def index():
    products = database.get_products()
    stats = database.get_stats()
    return render_template("index.html", featured_products=products[:3], stats=stats)


@app.route("/dashboard")
def dashboard():
    q = request.args.get("q", "").strip()
    availability = request.args.get("availability", "").strip()
    sort = request.args.get("sort", "date_desc").strip()
    products = database.get_products(q=q, availability=availability, sort=sort)
    stats = database.get_stats()
    filters = {"q": q, "availability": availability, "sort": sort}
    return render_template("dashboard.html", products=products, stats=stats, filters=filters)


@app.route("/process", methods=["POST"])
def process_product():
    url_or_asin = request.form.get("product_url", "").strip()
    if not url_or_asin:
        flash("Please enter an Amazon India product URL or ASIN.", "error")
        return redirect(request.referrer or url_for("index"))

    try:
        data = fetch_product_india(url_or_asin)
        product_id, is_new = database.upsert_product(data)
        msg = "Product added successfully!" if is_new else "Product already existed — price & details updated!"
        flash(f"{msg} ({data['source_mode']} Mode)", "success")
        return redirect(url_for("product_details", product_id=product_id))
    except ValueError as exc:
        flash(str(exc), "error")
        return redirect(request.referrer or url_for("index"))


@app.route("/product/<int:product_id>")
def product_details(product_id):
    product, history = database.get_product_by_id(product_id)
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("dashboard"))
    return render_template("product_details.html", product=product, history=history)


@app.route("/product/<int:product_id>/update", methods=["POST"])
@login_required
def update_product(product_id):
    new_price = request.form.get("product_price", type=float)
    availability = request.form.get("availability", "In Stock")
    if new_price is None or new_price < 0:
        flash("Please enter a valid price.", "error")
        return redirect(url_for("product_details", product_id=product_id))
    database.update_product_price(product_id, new_price, availability)
    flash("Product price updated and recorded in price history.", "success")
    return redirect(url_for("product_details", product_id=product_id))


@app.route("/product/<int:product_id>/delete", methods=["POST"])
def delete_product(product_id):
    database.delete_product_by_id(product_id)
    flash("Product deleted.", "success")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/saved")
def saved_products():
    products = database.get_products()
    return render_template("saved_products.html", products=products)


@app.route("/compare")
def comparison():
    all_products = database.get_products()
    selected_ids = request.args.getlist("ids", type=int)
    if not selected_ids and len(all_products) >= 2:
        selected_ids = [p["id"] for p in all_products[:2]]
    selected_ids = selected_ids[:3]
    selected_products = [p for p in all_products if p["id"] in selected_ids]
    return render_template("comparison.html", all_products=all_products, selected_products=selected_products, selected_ids=selected_ids)


@app.route("/export/<fmt>")
def export_data(fmt):
    scope = request.args.get("scope", "all")
    if scope == "filtered":
        q = request.args.get("q", "").strip()
        availability = request.args.get("availability", "").strip()
        sort = request.args.get("sort", "date_desc").strip()
        products = database.get_products(q=q, availability=availability, sort=sort)
    else:
        products = database.get_products()

    df = pd.DataFrame(products)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if fmt == "csv":
        path = os.path.join(EXPORT_DIR, f"amazon_products_{scope}_{timestamp}.csv")
        df.to_csv(path, index=False)
        return send_file(path, as_attachment=True)
    elif fmt == "xlsx":
        path = os.path.join(EXPORT_DIR, f"amazon_products_{scope}_{timestamp}.xlsx")
        df.to_excel(path, index=False, engine="openpyxl")
        return send_file(path, as_attachment=True)

    flash("Unsupported export format.", "error")
    return redirect(url_for("dashboard"))


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        user = database.authenticate_user(email, password)
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash("Welcome back!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
            return render_template("signup.html")
        ok, msg = database.create_user(username, email, password)
        if ok:
            flash(msg + " Please log in.", "success")
            return redirect(url_for("login"))
        flash(msg, "error")
    return render_template("signup.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
from flask import jsonify

@app.route("/api/products", methods=["GET", "POST"])
def api_products():
    if request.method == "GET":
        q = request.args.get("q", "").strip()
        availability = request.args.get("availability", "").strip()
        sort = request.args.get("sort", "date_desc").strip()
        return jsonify({"products": database.get_products(q=q, availability=availability, sort=sort)})

    payload = request.get_json(silent=True) or {}
    url_or_asin = (payload.get("product_url") or "").strip()
    if not url_or_asin:
        return jsonify({"error": "product_url is required"}), 400
    try:
        data = fetch_product_india(url_or_asin)
        product_id, is_new = database.upsert_product(data)
        product, _ = database.get_product_by_id(product_id)
        return jsonify({"product": product, "created": is_new}), 201 if is_new else 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/products/<int:product_id>", methods=["GET", "DELETE"])
def api_product_detail(product_id):
    product, history = database.get_product_by_id(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    if request.method == "DELETE":
        database.delete_product_by_id(product_id)
        return jsonify({"deleted": True, "id": product_id})
    return jsonify({"product": product, "price_history": history})

@app.after_request
def add_no_cache_headers(response):
    if response.content_type and "text/html" in response.content_type:
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response
