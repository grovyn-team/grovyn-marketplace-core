

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from schemas.user import UserCreate, UserUpdate, UserResponse,UserLogin
from crud import user as crud_user
from models.user import User
from core.dependencies import get_current_user, get_current_admin

# Single router definition
router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --------------------
# Get all users (BEFORE /{user_id} to avoid conflicts)
# --------------------
@router.get("/", response_model=list[UserResponse])
def get_all_users(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    users = db.query(User).all()
    return users

# --------------------
# Get user by ID
# --------------------
@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = crud_user.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# --------------------
# Create user
# --------------------
# --------------------
# Create user
# --------------------
@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = crud_user.create_user(db, user)
    if not db_user:
        raise HTTPException(
            status_code=400,
            detail="User with this email already exists"
        )
    return db_user

    
# --------------------
# Update user
# --------------------
@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Users can only update themselves unless they're admin
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Not authorized to update this user"
        )
    
    updated_user = crud_user.update_user(db, user_id, user)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user

# --------------------
# Delete user
# --------------------
@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    deleted_user = crud_user.delete_user(db, user_id)
    if not deleted_user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}


# # Login User
# # --------------------
# @router.post("/login", response_model=UserResponse)
# def login_user(credentials: UserLogin, db: Session = Depends(get_db)):
#     user = crud.authenticate_user(db, credentials.email, credentials.password)
#     if not user:
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid email or password"
#         )
#     return user

@router.get("/me")
def read_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "name": current_user.name
    }
