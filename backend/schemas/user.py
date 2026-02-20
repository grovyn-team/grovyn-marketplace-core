from pydantic import BaseModel, Field

# from pydantic import BaseModel, EmailStr
from typing import Optional, Literal


# -------------------------
# Base schema (shared fields)
# -------------------------
class UserBase(BaseModel):
    name: str
    email: str
    password: str
    contact_no: Optional[str] = None
    address: Optional[str] = None
    profile_pic: Optional[str] = None
    role: Literal["user", "seller", "admin"] = "user"


# -------------------------
# Create user schema
# -------------------------
class UserCreate(UserBase):
    pass


# -------------------------
# Update user schema
# -------------------------
class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    contact_no: Optional[str] = None
    address: Optional[str] = None
    profile_pic: Optional[str] = None
    role: Optional[Literal["user", "seller", "admin"]] = None



# Login schema (NEW - ADD THIS)
# -------------------------
class UserLogin(BaseModel):
    email: str
    password: str



# -------------------------
# Response schema
# -------------------------


# Response (NO password)
# --------------------
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    contact_no: Optional[str]
    address: Optional[str]
    profile_pic: Optional[str]
    role: str

    class Config:
        from_attributes = True
# class UserResponse(UserBase):
#     id: int

#     class Config:
#         from_attributes = True


# -------------------------


# token schema
# --------------------
class Token(BaseModel):
    access_token: str
    token_type: str


