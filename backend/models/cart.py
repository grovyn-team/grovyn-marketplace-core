from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Cart(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)

    # user who owns this cart item
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # product added to cart
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)

    # quantity user wants to buy
    quantity = Column(Integer, nullable=False, default=1)

    user = relationship("User", backref="cart_items")
    product = relationship("Product")
