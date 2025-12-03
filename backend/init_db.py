from app import create_app, db
from app.models import Product, User

app = create_app()

with app.app_context():
    # Create all tables
    db.create_all()
    
    # Check if admin user exists
    if not User.query.filter_by(username='admin').first():
        admin_user = User(
            username='admin',
            email='admin@cocolumber.com',
            role='admin'
        )
        admin_user.set_password('admin123')
        db.session.add(admin_user)
        print("✅ Admin user created: username='admin', password='admin123'")
    
    # Check if products exist
    if Product.query.count() == 0:
        sample_products = [
            Product(name="Coconut Lumber 2x4", description="High quality coconut lumber 2x4", price=25.50, stock=100),
            Product(name="Coconut Lumber 2x6", description="High quality coconut lumber 2x6", price=35.75, stock=80),
            Product(name="Coconut Plywood", description="Coconut wood plywood sheet", price=45.00, stock=50),
            Product(name="Coconut Charcoal", description="Premium coconut charcoal", price=15.25, stock=200),
            Product(name="Coconut Shells", description="Processed coconut shells", price=8.50, stock=150)
        ]
        
        for product in sample_products:
            db.session.add(product)
        
        print("✅ Sample products added!")
    
    db.session.commit()
    print("✅ Database initialized successfully!")