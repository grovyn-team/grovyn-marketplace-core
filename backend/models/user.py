# from sqlalchemy import Column, Integer, String
# from database import engine
# from sqlalchemy.orm import declarative_base
# from database import Base
# from crud import create_user, get_user_by_id, update_user
# from database import SessionLocal


# # from backend.crud import create_user, get_user_by_id
# # from backend.database import SessionLocal

# Base = declarative_base()

# class User(Base):
#     __tablename__ = "users"

#     id = Column(Integer, primary_key=True, index=True)
#     name = Column(String, nullable=False)
#     email = Column(String, unique=True, index=True, nullable=False)
from sqlalchemy import Column, Integer, String, Enum
from database import Base
import enum


class UserRole(str, enum.Enum):
    USER = "user"
    SELLER = "seller"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    contact_no = Column(String(15), nullable=True)
    address = Column(String(500), nullable=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False, default="user")  # user, seller, admin

    profile_pic = Column(String(255), nullable=True)  



    #Base.metadata.create_all(bind=engine)
#This will create the users table automatically.
