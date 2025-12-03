from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Product, User, Sale

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/products', methods=['POST'])
@jwt_required()
def add_product():
    current_user = get_jwt_identity()
    if current_user['role'] != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    data = request.get_json()
    product = Product(name=data['name'], description=data.get('description'), price=data['price'], stock=data['stock'])
    db.session.add(product)
    db.session.commit()

    return jsonify({'message': 'Product added successfully'}), 201

@admin_bp.route('/sales', methods=['GET'])
@jwt_required()
def get_sales():
    current_user = get_jwt_identity()
    if current_user['role'] != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    sales = Sale.query.all()
    return jsonify([{
        'id': s.id,
        'user_id': s.user_id,
        'product_id': s.product_id,
        'quantity': s.quantity,
        'total_price': s.total_price,
        'sale_date': s.sale_date.isoformat()
    } for s in sales]), 200

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    current_user = get_jwt_identity()
    if current_user['role'] != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    users = User.query.all()
    return jsonify([{
        'id': u.id,
        'username': u.username,
        'email': u.email,
        'role': u.role
    } for u in users]), 200