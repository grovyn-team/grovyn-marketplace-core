from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models.user import User
from core.security import hash_password

def create_default_user():
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == 1).first()
        if not user:
            print("User with ID 1 not found. Creating default user...")
            new_user = User(
                id=1,
                name="Default User",
                email="default@example.com",
                hashed_password=hash_password("password123"), # You should change this!
                contact_no="1234567890",
                address="Default Address"
            )
            db.add(new_user)
            db.commit()
            print("Default user created successfully.")
        else:
            print("User with ID 1 already exists.")
    except Exception as e:
        print(f"Error creating user: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_default_user()
