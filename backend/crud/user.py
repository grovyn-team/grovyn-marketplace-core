from sqlalchemy.orm import Session
from models.user import User
from schemas.user import UserCreate, UserUpdate,UserResponse,UserLogin
from core.security import hash_password, verify_password
from core.dependencies import get_current_user

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def create_user(db: Session, user: UserCreate):
    existing_user = get_user_by_email(db, user.email)
    if existing_user:
        return None
    # Hash the password before saving
    hashed_pw = hash_password(user.password)
    db_user = User(
        name=user.name,
        email=user.email,
        hashed_password=hashed_pw,
        profile_pic=user.profile_pic,
        address=user.address,
        contact_no=user.contact_no,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def update_user(db: Session, user_id: int, user: UserUpdate):
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        return None

    if user.name:
        db_user.name = user.name
    if user.email:
        db_user.email = user.email
    if user.contact_no:
        db_user.contact_no = user.contact_no
    if user.address:
        db_user.address = user.address
    if user.profile_pic:
        db_user.profile_pic = user.profile_pic
    if user.role:
        db_user.role = user.role

    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        return None

    db.delete(db_user)
    db.commit()
    return db_user

def get_alluser(db: Session):
    return db.query(User).all()

# Authenticate User (LOGIN)
def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    return user
