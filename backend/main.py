from fastapi import FastAPI
from sqlalchemy.orm import Session
from database import SessionLocal, engine,Base
from routers.user import router as user_router
from routers.auth import router as auth_router
from routers.product import router as product_router
from routers.cart import router as cart_router
from routers.wishlist import router as wishlist_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Grovyn Marketplace API")

@app.get("/")
async def root():
    return {"message": "Welcome to Grovyn Marketplace API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

app.include_router(user_router)

app.include_router(auth_router)

app.include_router(product_router)

app.include_router(cart_router)

app.include_router(wishlist_router)


