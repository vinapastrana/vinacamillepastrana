from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from flask_cors import CORS
from datetime import timedelta
import os

app = Flask(__name__)

# MySQL Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or 'mysql+pymysql://root:@localhost/cocolumber'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'your-secret-key-change-this-in-production'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

db = SQLAlchemy(app)
jwt = JWTManager(app)

# SIMPLE CORS FIX - WALANG COMPLICATION
CORS(app)

# Product Model
class Product(db.Model):
    __tablename__ = 'product'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False)

# Sale Model
class Sale(db.Model):
    __tablename__ = 'sale'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    product_id = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Numeric(10, 2), nullable=False)
    sale_date = db.Column(db.DateTime, default=db.func.current_timestamp())

# User Model
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')

# ===== SIMPLE TEST ROUTES =====
@app.route('/')
def home():
    return jsonify({'message': '✅ CocoLumber Backend API is running!'})

@app.route('/test')
def test():
    return jsonify({'message': '✅ Backend is working!'})

@app.route('/test-db')
def test_db():
    try:
        product_count = Product.query.count()
        return jsonify({
            'message': '✅ MySQL Database connected!',
            'total_products': product_count
        }), 200
    except Exception as e:
        return jsonify({'message': f'❌ Database error: {str(e)}'}), 500

# ===== AUTH ROUTES =====
@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')

        user = User.query.filter_by(username=username, password=password).first()
        if not user:
            return jsonify({'message': 'Invalid credentials'}), 401

        access_token = create_access_token(
            identity={'id': user.id, 'username': user.username, 'role': user.role}
        )

        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'role': user.role
            }
        }), 200

    except Exception as e:
        return jsonify({'message': f'Login failed: {str(e)}'}), 500

# ===== PRODUCT ROUTES =====
@app.route('/api/sales/products', methods=['GET'])
@jwt_required()
def get_products():
    try:
        print("🔄 Fetching products from database...")
        products = Product.query.all()
        print(f"✅ Found {len(products)} products")
        
        products_list = []
        for product in products:
            products_list.append({
                'id': product.id,
                'name': product.name,
                'description': product.description,
                'price': float(product.price),
                'stock': product.stock
            })
        
        return jsonify(products_list), 200
        
    except Exception as e:
        print(f"❌ Error fetching products: {e}")
        return jsonify({'message': f'Error: {str(e)}'}), 500

@app.route('/api/sales/buy', methods=['POST'])
@jwt_required()
def buy_product():
    try:
        current_user = get_jwt_identity()
        data = request.get_json()
        
        product_id = data.get('product_id')
        quantity = data.get('quantity')

        product = Product.query.get(product_id)
        if not product:
            return jsonify({'message': 'Product not found'}), 404

        if product.stock < quantity:
            return jsonify({'message': 'Insufficient stock'}), 400

        total_price = product.price * quantity
        
        sale = Sale(
            user_id=current_user['id'],
            product_id=product_id,
            quantity=quantity,
            total_price=total_price
        )
        
        product.stock -= quantity
        db.session.add(sale)
        db.session.commit()

        return jsonify({
            'message': 'Purchase successful!',
            'total_price': float(total_price)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Purchase failed: {str(e)}'}), 500

# ===== CREATE SAMPLE DATA =====
def create_sample_data():
    """Create sample products if database is empty"""
    try:
        if Product.query.count() == 0:
            print("📦 Creating sample products...")
            sample_products = [
                Product(name="Premium Coco Lumber Plank (8ft)", description="High-quality premium coconut lumber plank, 8 feet in length", price=899.00, stock=100),
                Product(name="Premium Coco Lumber Plank (10ft)", description="High-quality premium coconut lumber plank, 10 feet in length", price=1299.00, stock=60),
                Product(name="Premium Coco Lumber Plank (12ft)", description="High-quality premium coconut lumber plank, 12 feet in length", price=1599.00, stock=40),
                Product(name="Standard Coco Lumber (8ft)", description="Standard quality coconut lumber, 8 feet in length", price=499.00, stock=150),
                Product(name="Standard Coco Lumber (10ft)", description="Standard quality coconut lumber, 10 feet in length", price=699.00, stock=120),
                Product(name="Standard Coco Lumber (12ft)", description="Standard quality coconut lumber, 12 feet in length", price=899.00, stock=90)
            ]
            
            db.session.bulk_save_objects(sample_products)
            db.session.commit()
            print("✅ Sample products created!")
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_sample_data()
    
    print("🚀 Server starting on http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)