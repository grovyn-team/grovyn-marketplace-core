from sqlalchemy.orm import Session
from database import SessionLocal, get_db
from crud.user import create_user, authenticate_user
from schemas.user import UserCreate, UserLogin

def verify_fix():
    db = SessionLocal()
    try:
        # Create User
        print("Creating user...")
        user_in = UserCreate(
            name="Test User",
            email="test@example.com",
            password="securepassword",
            contact_no="1234567890",
            address="Test Address",
            profile_pic="https://example.com/pic.jpg"
        )
        user = create_user(db, user_in)
        if not user:
            print("User creation failed!")
            return

        print(f"User created with ID: {user.id}")
        if user.id == 1:
            print("SUCCESS: ID is 1 (Reset worked)")
        else:
            print(f"WARNING: ID is {user.id} (Expected 1)")

        # Verify Password
        print("Verifying password...")
        authenticated_user = authenticate_user(db, "test@example.com", "securepassword")
        if authenticated_user:
            print("SUCCESS: Password verification passed (Hash is correct)")
        else:
            print("FAILURE: Password verification failed!")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    verify_fix()
