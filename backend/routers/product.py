from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from schemas.product import ProductCreate, ProductUpdate, ProductResponse
from crud.product import (create_product,get_product_by_id,get_all_products,update_product,delete_product)
from core.dependencies import get_current_user, get_current_seller
from models.user import User
from database import get_db


router = APIRouter(prefix="/products", tags=["Products"])


# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()


@router.post("/", response_model=ProductResponse)
def create(product: ProductCreate, db: Session = Depends(get_db), seller: User = Depends(get_current_seller)):
    return create_product(db, product, owner_id=seller.id)


@router.get("/{product_id}", response_model=ProductResponse)
def read(product_id: int, db: Session = Depends(get_db)):
    product = get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/", response_model=list[ProductResponse])
def read_all(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return get_all_products(db, skip, limit)


@router.put("/{product_id}", response_model=ProductResponse)
def update(product_id: int, product: ProductUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    existing_product = get_product_by_id(db, product_id)
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if existing_product.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this product")
        
    updated = update_product(db, product_id, product)
    return updated


@router.delete("/{product_id}")
def delete(product_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    existing_product = get_product_by_id(db, product_id)
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")

    if existing_product.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this product")

    delete_product(db, product_id)
    return {"message": "Product deleted successfully"}
