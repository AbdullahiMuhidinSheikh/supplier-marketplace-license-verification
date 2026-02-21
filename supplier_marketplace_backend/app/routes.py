import os
from decimal import Decimal
from flask import Blueprint, current_app, request, jsonify
from werkzeug.utils import secure_filename
from flask_jwt_extended import jwt_required, create_access_token, get_jwt
from . import db
from .models import Supplier, Product


api_bp = Blueprint("api", __name__, url_prefix="/api")


ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# --- Admin auth ---
@api_bp.post("/admin/login")
def admin_login():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    admin_email = current_app.config.get("ADMIN_EMAIL")
    admin_password = current_app.config.get("ADMIN_PASSWORD")
    if email != admin_email or password != admin_password:
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_access_token(identity=email, additional_claims={"role": "admin"})
    return jsonify({"access_token": token}), 200


def require_admin():
    claims = get_jwt()
    if claims.get("role") != "admin":
        return False
    return True


@api_bp.post("/suppliers/register")
def register_supplier():
    data = request.get_json(silent=True) or {}
    company_name = data.get("company_name")
    email = data.get("email")

    if not company_name or not email:
        return jsonify({"error": "company_name and email are required"}), 400

    existing = Supplier.query.filter_by(email=email).first()
    if existing:
        return jsonify({"error": "Supplier with this email already exists"}), 409

    supplier = Supplier(company_name=company_name, email=email)
    db.session.add(supplier)
    db.session.commit()

    return jsonify({
        "id": supplier.id,
        "company_name": supplier.company_name,
        "email": supplier.email,
        "verified": supplier.verified,
        "license_url": supplier.license_url,
    }), 201


@api_bp.post("/suppliers/<int:supplier_id>/upload_license")
def upload_license(supplier_id: int):
    supplier = Supplier.query.get(supplier_id)
    if not supplier:
        return jsonify({"error": "Supplier not found"}), 404

    # Handle file upload or URL
    if "license" in request.files:
        file = request.files["license"]
        if file.filename == "":
            return jsonify({"error": "No selected file"}), 400
        if not allowed_file(file.filename):
            return jsonify({"error": "Invalid file type"}), 400
        filename = secure_filename(file.filename)
        # Make filename unique
        base, ext = os.path.splitext(filename)
        unique_name = f"{base}_{supplier_id}{ext}"
        save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        file.save(save_path)
        supplier.license_url = f"/uploads/licenses/{unique_name}"  # web-accessible URL
    else:
        data = request.get_json(silent=True) or {}
        license_url = data.get("license_url")
        if not license_url:
            return jsonify({"error": "Provide license file or license_url"}), 400
        supplier.license_url = license_url

    # Reset verification status until approved by admin
    supplier.verified = False
    supplier.rejection_reason = None
    db.session.commit()

    return jsonify({"message": "License uploaded", "supplier_id": supplier.id, "license_url": supplier.license_url}), 200


@api_bp.post("/admin/suppliers/<int:supplier_id>/approve")
@jwt_required()
def approve_supplier(supplier_id: int):
    if not require_admin():
        return jsonify({"error": "Admin privileges required"}), 403

    supplier = Supplier.query.get(supplier_id)
    if not supplier:
        return jsonify({"error": "Supplier not found"}), 404

    if not supplier.license_url:
        return jsonify({"error": "No license uploaded"}), 400

    supplier.verified = True
    supplier.rejection_reason = None
    db.session.commit()

    current_app.send_mock_approval_email(supplier.email, supplier.company_name)

    return jsonify({"message": "Supplier approved", "supplier_id": supplier.id}), 200


@api_bp.post("/admin/suppliers/<int:supplier_id>/reject")
@jwt_required()
def reject_supplier(supplier_id: int):
    if not require_admin():
        return jsonify({"error": "Admin privileges required"}), 403

    supplier = Supplier.query.get(supplier_id)
    if not supplier:
        return jsonify({"error": "Supplier not found"}), 404

    data = request.get_json(silent=True) or {}
    reason = data.get("reason")
    if not reason:
        return jsonify({"error": "reason is required"}), 400

    supplier.verified = False
    supplier.rejection_reason = reason
    db.session.commit()

    return jsonify({"message": "Supplier rejected", "supplier_id": supplier.id, "reason": reason}), 200


@api_bp.get("/admin/suppliers/pending")
@jwt_required()
def list_pending_suppliers():
    if not require_admin():
        return jsonify({"error": "Admin privileges required"}), 403

    query = Supplier.query.filter(
        Supplier.verified.is_(False),
        Supplier.license_url.isnot(None),
        Supplier.rejection_reason.is_(None),
    ).order_by(Supplier.created_at.desc())

    suppliers = query.all()

    def serialize(s: Supplier):
        return {
            "id": s.id,
            "company_name": s.company_name,
            "email": s.email,
            "license_url": s.license_url,
            "verified": s.verified,
        }

    return jsonify([serialize(s) for s in suppliers]), 200


@api_bp.post("/suppliers/<int:supplier_id>/products")
def add_product(supplier_id: int):
    supplier = Supplier.query.get(supplier_id)
    if not supplier:
        return jsonify({"error": "Supplier not found"}), 404

    if not supplier.verified:
        return jsonify({"error": "Supplier not verified"}), 403

    data = request.get_json(silent=True) or {}
    title = data.get("title")
    description = data.get("description")
    price = data.get("price")
    stock = data.get("stock", 0)
    image_url = data.get("image_url")
    category = data.get("category")

    if not title or price is None:
        return jsonify({"error": "title and price are required"}), 400

    try:
        # Convert to Decimal-friendly value
        price_val = Decimal(str(price))
    except Exception:
        return jsonify({"error": "price must be a number"}), 400

    try:
        stock_val = int(stock)
    except Exception:
        return jsonify({"error": "stock must be an integer"}), 400

    product = Product(
        supplier_id=supplier.id,
        title=title,
        description=description,
        price=price_val,
        stock=stock_val,
        image_url=image_url,
        category=category,
    )
    db.session.add(product)
    db.session.commit()

    return jsonify({
        "id": product.id,
        "supplier_id": product.supplier_id,
        "title": product.title,
        "description": product.description,
        "price": float(product.price),
        "stock": product.stock,
        "image_url": product.image_url,
        "category": product.category,
    }), 201


@api_bp.get("/products")
def list_products():
    # Optional filters (bonus)
    q = request.args.get("q")
    category = request.args.get("category")
    min_price = request.args.get("min_price")
    max_price = request.args.get("max_price")

    query = Product.query.join(Supplier).filter(Supplier.verified.is_(True))

    if q:
        like = f"%{q}%"
        query = query.filter(Product.title.ilike(like))

    if category:
        query = query.filter(Product.category == category)

    def to_decimal(val):
        try:
            return Decimal(str(val))
        except Exception:
            return None

    if min_price is not None:
        mp = to_decimal(min_price)
        if mp is not None:
            query = query.filter(Product.price >= mp)
    if max_price is not None:
        xp = to_decimal(max_price)
        if xp is not None:
            query = query.filter(Product.price <= xp)

    products = query.order_by(Product.created_at.desc()).all()

    def serialize(p: Product):
        return {
            "id": p.id,
            "title": p.title,
            "description": p.description,
            "price": float(p.price),
            "stock": p.stock,
            "image_url": p.image_url,
            "category": p.category,
            "supplier": {
                "id": p.supplier.id,
                "company_name": p.supplier.company_name,
                "verified": p.supplier.verified,
            },
        }

    return jsonify([serialize(p) for p in products]), 200


@api_bp.get("/suppliers/<int:supplier_id>")
def get_supplier(supplier_id: int):
    supplier = Supplier.query.get(supplier_id)
    if not supplier:
        return jsonify({"error": "Supplier not found"}), 404

    return jsonify({
        "id": supplier.id,
        "company_name": supplier.company_name,
        "email": supplier.email,
        "verified": supplier.verified,
        "license_url": supplier.license_url,
        "rejection_reason": supplier.rejection_reason,
    }), 200


# --- Supplier login (lookup by email) ---
@api_bp.post("/suppliers/login")
def supplier_login():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    if not email:
        return jsonify({"error": "email is required"}), 400

    supplier = Supplier.query.filter_by(email=email).first()
    if not supplier:
        return jsonify({"error": "Supplier not found"}), 404

    return jsonify({
        "id": supplier.id,
        "company_name": supplier.company_name,
        "email": supplier.email,
        "verified": supplier.verified,
        "license_url": supplier.license_url,
        "rejection_reason": supplier.rejection_reason,
    }), 200


# --- Supplier's own products ---
@api_bp.get("/suppliers/<int:supplier_id>/products")
def get_supplier_products(supplier_id: int):
    supplier = Supplier.query.get(supplier_id)
    if not supplier:
        return jsonify({"error": "Supplier not found"}), 404

    products = Product.query.filter_by(supplier_id=supplier_id).order_by(
        Product.created_at.desc()
    ).all()

    def serialize(p: Product):
        return {
            "id": p.id,
            "title": p.title,
            "description": p.description,
            "price": float(p.price),
            "stock": p.stock,
            "image_url": p.image_url,
            "category": p.category,
        }

    return jsonify([serialize(p) for p in products]), 200


# --- Admin: list all suppliers ---
@api_bp.get("/admin/suppliers")
@jwt_required()
def list_all_suppliers():
    if not require_admin():
        return jsonify({"error": "Admin privileges required"}), 403

    suppliers = Supplier.query.order_by(Supplier.created_at.desc()).all()

    def serialize(s: Supplier):
        return {
            "id": s.id,
            "company_name": s.company_name,
            "email": s.email,
            "license_url": s.license_url,
            "verified": s.verified,
            "rejection_reason": s.rejection_reason,
        }

    return jsonify([serialize(s) for s in suppliers]), 200