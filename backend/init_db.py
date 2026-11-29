from app.database import engine, Base
from app.models import Product, Admin, User, Order, OrderItem, CarouselSlide, HomeCategory
from app.auth.jwt_handler import get_password_hash

def init_database():
    # Drop all tables (if they exist)
    Base.metadata.drop_all(bind=engine)
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created successfully")
    
    # Create default admin
    from sqlalchemy.orm import Session
    from app.database import SessionLocal
    
    db = SessionLocal()
    try:
        # Check if admin exists
        admin = db.query(Admin).filter(Admin.email == "admin@example.com").first()
        if not admin:
            default_admin = Admin(
                email="admin@example.com",
                password_hash=get_password_hash("admin123")
            )
            db.add(default_admin)
            db.commit()
            print("✓ Default admin created: admin@example.com / admin123")
        else:
            print("✓ Default admin already exists")
    except Exception as e:
        print(f"Error creating admin: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_database()