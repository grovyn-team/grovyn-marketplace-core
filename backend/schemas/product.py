from pydantic import BaseModel
from typing import Optional


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    quantity: int
    is_active: Optional[bool] = True


class ProductCreate(ProductBase):
    # owner_id: Optional[int] = None #Reason: owner_id should come ONLY from logged-in user (JWT),
    # not from client request (industry standard)
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    quantity: Optional[int] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    id: int
    owner_id: Optional[int]

    class Config:
        from_attributes = True
