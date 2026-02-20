from database import engine, Base
from models.user import User

print("Dropping all tables...")
Base.metadata.drop_all(bind=engine)
print("Tables dropped.")

print("Recreating tables...")
Base.metadata.create_all(bind=engine)
print("Tables recreated. IDs should be reset.")
