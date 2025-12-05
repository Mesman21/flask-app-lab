from flask import render_template
from . import products_bp

@products_bp.route("/")
def list_products():
    products = [
        {"id": 1, "name": "Laptop", "description": "High performance laptop"},
        {"id": 2, "name": "Mouse", "description": "Wireless optical mouse"},
        {"id": 3, "name": "Keyboard", "description": "Mechanical keyboard"}
    ]
    return render_template("products/list.html", products=products)

@products_bp.route("/<int:product_id>")
def product_detail(product_id):
    products = {
        1: {"name": "Laptop", "description": "High performance laptop"},
        2: {"name": "Mouse", "description": "Wireless optical mouse"},
        3: {"name": "Keyboard", "description": "Mechanical keyboard"}
    }
    product = products.get(product_id)
    return render_template("products/detail.html", product=product, product_id=product_id)