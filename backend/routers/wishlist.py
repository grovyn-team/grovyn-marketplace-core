from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from schemas.wishlist import WishlistCreate, WishlistResponse
from crud.wishlist import add_to_wishlist, get_wishlist, remove_from_wishlist
from core.dependencies import get_current_user
from models.user import User

router = APIRouter(prefix="/wishlist", tags=["Wishlist"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=WishlistResponse)
def add(
    item: WishlistCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return add_to_wishlist(db, current_user.id, item.product_id)


@router.get("/", response_model=list[WishlistResponse])
def view(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_wishlist(db, current_user.id)


@router.delete("/{wishlist_id}")
def remove(
    wishlist_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    removed = remove_from_wishlist(db, wishlist_id, current_user.id)
    if not removed:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"message": "Removed from wishlist"}
