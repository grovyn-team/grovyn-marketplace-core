from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from schemas.cart import CartCreate, CartResponse
from crud.cart import add_to_cart, get_cart, remove_from_cart
from core.dependencies import get_current_user
from models.user import User

router = APIRouter(prefix="/cart", tags=["Cart"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=CartResponse)
def add_item(
    item: CartCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return add_to_cart(
        db,
        user_id=current_user.id,
        product_id=item.product_id,
        quantity=item.quantity
    )


@router.get("/", response_model=list[CartResponse])
def view_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_cart(db, current_user.id)


@router.delete("/{cart_id}")
def remove_item(
    cart_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    removed = remove_from_cart(db, cart_id, current_user.id)
    if not removed:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"message": "Item removed from cart"}
