from app import create_app, db

app = create_app()

with app.app_context():
    # Drop all tables
    db.drop_all()
    print("✅ All tables dropped")
    
    # Create tables
    db.create_all()
    print("✅ All tables created")
    
    print("✅ Database reset complete! Run the backend to create sample data.")