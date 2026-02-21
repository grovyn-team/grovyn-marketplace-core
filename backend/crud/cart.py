from sqlalchemy.orm import Session
from models.cart import Cart


def add_to_cart(db: Session, user_id: int, product_id: int, quantity: int):
    # check if product already in cart
    cart_item = db.query(Cart).filter(
        Cart.user_id == user_id,
        Cart.product_id == product_id
    ).first()

    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = Cart(
            user_id=user_id,
            product_id=product_id,
            quantity=quantity
        )
        db.add(cart_item)

    db.commit()
    db.refresh(cart_item)
    return cart_item


def get_cart(db: Session, user_id: int):
    return db.query(Cart).filter(Cart.user_id == user_id).all()


def remove_from_cart(db: Session, cart_id: int, user_id: int):
    cart_item = db.query(Cart).filter(
        Cart.id == cart_id,
        Cart.user_id == user_id
    ).first()

    if cart_item:
        db.delete(cart_item)
        db.commit()

    return cart_item
