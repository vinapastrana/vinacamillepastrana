from app import create_app, db
from app.models import Product

app = create_app()

with app.app_context():
    # Update existing products and create new ones if needed
    products_data = [
        {'name': 'Premium Coco Lumber Plank (8ft)', 'price': 899.00, 'description': 'High-quality premium coconut lumber plank, 8 feet in length', 'stock': 100},
        {'name': 'Premium Coco Lumber Plank (10ft)', 'price': 1099.00, 'description': 'High-quality premium coconut lumber plank, 10 feet in length', 'stock': 80},
        {'name': 'Premium Coco Lumber Plank (12ft)', 'price': 1299.00, 'description': 'High-quality premium coconut lumber plank, 12 feet in length', 'stock': 60},
        {'name': 'Standard Coco Lumber (8ft)', 'price': 499.00, 'description': 'Standard quality coconut lumber, 8 feet in length', 'stock': 150},
        {'name': 'Standard Coco Lumber (10ft)', 'price': 699.00, 'description': 'Standard quality coconut lumber, 10 feet in length', 'stock': 120},
        {'name': 'Standard Coco Lumber (12ft)', 'price': 899.00, 'description': 'Standard quality coconut lumber, 12 feet in length', 'stock': 90},
    ]

    # Clear existing products
    Product.query.delete()

    # Create new products
    for data in products_data:
        product = Product(**data)
        db.session.add(product)

    db.session.commit()
    print("Products updated successfully!")