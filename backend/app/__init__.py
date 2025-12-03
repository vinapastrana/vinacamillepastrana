from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    
    # Enable CORS with specific origins
    CORS(app, origins=["http://localhost:3000", "http://localhost:5173"], supports_credentials=True)

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.sales import sales_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(sales_bp, url_prefix='/api/sales')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')

    # Create tables and sample data
    with app.app_context():
        db.create_all()
        create_sample_data()

    return app

def create_sample_data():
    from app.models import Product, User
    try:
        # Check if products already exist
        if Product.query.count() == 0:
            print("Creating sample products...")
            
            # Create sample products with CocoLumber prices
            sample_products = [
                # Premium Coco Lumber Plank
                Product(name='Premium Coco Lumber Plank (8ft)', description='High-quality premium coconut lumber plank, 8 feet in length', price=899.00, stock=100),
                Product(name='Premium Coco Lumber Plank (10ft)', description='High-quality premium coconut lumber plank, 10 feet in length', price=1099.00, stock=80),
                Product(name='Premium Coco Lumber Plank (12ft)', description='High-quality premium coconut lumber plank, 12 feet in length', price=1299.00, stock=60),
                
                # Standard Coco Lumber
                Product(name='Standard Coco Lumber (8ft)', description='Standard quality coconut lumber, 8 feet in length', price=499.00, stock=150),
                Product(name='Standard Coco Lumber (10ft)', description='Standard quality coconut lumber, 10 feet in length', price=699.00, stock=120),
                Product(name='Standard Coco Lumber (12ft)', description='Standard quality coconut lumber, 12 feet in length', price=899.00, stock=90),
            ]
            
            for product in sample_products:
                db.session.add(product)
            
            print(f"Created {len(sample_products)} sample products")
        
        # Create admin user if not exists
        if User.query.filter_by(username='admin').first() is None:
            admin_user = User(username='admin', email='admin@cocolumber.com', role='admin')
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            print("Created admin user")
        
        db.session.commit()
        print("✅ Sample data created successfully!")
        
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        db.session.rollback()