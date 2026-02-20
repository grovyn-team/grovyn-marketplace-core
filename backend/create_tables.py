from database import Base, engine
from models.user import User  # Import all your models
from models.product import Product
from models.cart import Cart
from models.wishlist import Wishlist



# Drop all tables first (This deletes all data!)
print("[WARNING] Dropping all tables...")
Base.metadata.drop_all(bind=engine)
print("Tables dropped.")

# Create tables again
print("Recreating tables...")
Base.metadata.create_all(bind=engine)
print("[SUCCESS] Tables recreated successfully!")