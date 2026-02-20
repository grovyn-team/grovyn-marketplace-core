"""
Test Data Creation Script

Creates test users with different roles and sample products for testing.
"""

from database import SessionLocal
from models.user import User
from models.product import Product
from core.security import hash_password

def create_test_data():
    """Create test users and products"""
    
    db = SessionLocal()
    
    try:
        # Clear existing test data (optional - comment out if you want to keep existing data)
        print("Clearing existing test data...")
        db.query(Product).delete()
        db.query(User).filter(User.email.in_([
            "user@test.com",
            "seller@test.com", 
            "seller2@test.com",
            "admin@test.com"
        ])).delete()
        db.commit()
        
        # Create test users
        print("\nCreating test users...")
        
        # Regular user
        user = User(
            name="Test User",
            email="user@test.com",
            hashed_password=hash_password("password123"),
            role="user",
            contact_no="1234567890",
            address="123 User St"
        )
        db.add(user)
        
        # Seller 1
        seller1 = User(
            name="Test Seller 1",
            email="seller@test.com",
            hashed_password=hash_password("password123"),
            role="seller",
            contact_no="2345678901",
            address="456 Seller Ave"
        )
        db.add(seller1)
        
        # Seller 2
        seller2 = User(
            name="Test Seller 2",
            email="seller2@test.com",
            hashed_password=hash_password("password123"),
            role="seller",
            contact_no="3456789012",
            address="789 Merchant Rd"
        )
        db.add(seller2)
        
        # Admin
        admin = User(
            name="Test Admin",
            email="admin@test.com",
            hashed_password=hash_password("password123"),
            role="admin",
            contact_no="4567890123",
            address="999 Admin Blvd"
        )
        db.add(admin)
        
        db.commit()
        db.refresh(user)
        db.refresh(seller1)
        db.refresh(seller2)
        db.refresh(admin)
        
        print(f"Created user: {user.email} (ID: {user.id})")
        print(f"Created seller: {seller1.email} (ID: {seller1.id})")
        print(f"Created seller: {seller2.email} (ID: {seller2.id})")
        print(f"Created admin: {admin.email} (ID: {admin.id})")
        
        # Create test products
        print("\nCreating test products...")
        
        products = [
            Product(
                name="Laptop",
                description="High-performance laptop",
                price=999.99,
                quantity=10,
                owner_id=seller1.id,
                is_active=True
            ),
            Product(
                name="Mouse",
                description="Wireless mouse",
                price=29.99,
                quantity=50,
                owner_id=seller1.id,
                is_active=True
            ),
            Product(
                name="Keyboard",
                description="Mechanical keyboard",
                price=79.99,
                quantity=30,
                owner_id=seller2.id,
                is_active=True
            ),
            Product(
                name="Monitor",
                description="27-inch 4K monitor",
                price=399.99,
                quantity=15,
                owner_id=seller2.id,
                is_active=True
            ),
        ]
        
        for product in products:
            db.add(product)
        
        db.commit()
        
        for product in products:
            db.refresh(product)
            print(f"Created product: {product.name} (ID: {product.id}, Owner: {product.owner_id})")
        
        # Print test credentials
        print("\n" + "=" * 60)
        print("TEST CREDENTIALS")
        print("=" * 60)
        print("\nRegular User:")
        print("   Email: user@test.com")
        print("   Password: password123")
        print("   Role: user")
        
        print("\nSeller 1:")
        print("   Email: seller@test.com")
        print("   Password: password123")
        print("   Role: seller")
        print(f"   Products: Laptop, Mouse")
        
        print("\nSeller 2:")
        print("   Email: seller2@test.com")
        print("   Password: password123")
        print("   Role: seller")
        print(f"   Products: Keyboard, Monitor")
        
        print("\nAdmin:")
        print("   Email: admin@test.com")
        print("   Password: password123")
        print("   Role: admin")
        
        print("\n" + "=" * 60)
        print("Test data created successfully!")
        print("=" * 60)
        
    except Exception as e:
        db.rollback()
        print(f"\nError creating test data: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("Creating Test Data for Grovyn Marketplace")
    print("=" * 60)
    create_test_data()
