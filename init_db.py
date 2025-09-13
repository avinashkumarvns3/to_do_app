from app import db, app

# Create database tables
with app.app_context():
    db.create_all()
    print("✅ Database initialized successfully!")
