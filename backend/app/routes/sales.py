from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Sale, Product

sales_bp = Blueprint('sales', __name__)

@sales_bp.route('/products', methods=['GET'])
@jwt_required()
def get_products():
    try:
        products = Product.query.all()
        return jsonify([{
            'id': p.id,
            'name': p.name,
            'description': p.description,
            'price': float(p.price),  # Ensure float for JSON
            'stock': p.stock
        } for p in products]), 200
    except Exception as e:
        print(f"Error fetching products: {e}")
        return jsonify({'message': 'Error fetching products'}), 500

@sales_bp.route('/buy', methods=['POST'])
@jwt_required()
def buy_product():
    try:
        current_user = get_jwt_identity()
        data = request.get_json()
        
        if not data or 'product_id' not in data or 'quantity' not in data:
            return jsonify({'message': 'Product ID and quantity are required'}), 400

        product_id = data['product_id']
        quantity = data['quantity']

        # Validate quantity
        if quantity <= 0:
            return jsonify({'message': 'Quantity must be greater than 0'}), 400

        product = Product.query.get(product_id)
        if not product:
            return jsonify({'message': 'Product not found'}), 404

        if product.stock < quantity:
            return jsonify({'message': f'Insufficient stock. Only {product.stock} units available.'}), 400

        # Calculate total price
        total_price = product.price * quantity
        
        # Create sale record
        sale = Sale(
            user_id=current_user['id'], 
            product_id=product_id, 
            quantity=quantity, 
            total_price=total_price
        )
        
        # Update product stock
        product.stock -= quantity

        db.session.add(sale)
        db.session.commit()

        return jsonify({
            'message': 'Purchase successful!', 
            'sale_id': sale.id,
            'total_price': float(total_price),
            'product_name': product.name,
            'quantity': quantity
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Purchase error: {e}")
        return jsonify({'message': 'Server error during purchase'}), 500

# NEW: Add endpoint to get user's purchase history
@sales_bp.route('/my-purchases', methods=['GET'])
@jwt_required()
def get_my_purchases():
    try:
        current_user = get_jwt_identity()
        sales = Sale.query.filter_by(user_id=current_user['id']).join(Product).all()
        
        return jsonify([{
            'id': s.id,
            'product_name': s.product.name,
            'quantity': s.quantity,
            'total_price': float(s.total_price),
            'sale_date': s.sale_date.isoformat() if s.sale_date else None
        } for s in sales]), 200
        
    except Exception as e:
        print(f"Error fetching purchases: {e}")
        return jsonify({'message': 'Error fetching purchase history'}), 500