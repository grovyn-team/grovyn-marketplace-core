import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from database import Base, get_db
from models.user import User
from models.product import Product
from core.security import hash_password

# Use the existing database for testing since we just populated it with test_data.py
# In a strict CI/CD environment we would use a separate test DB, but here we want to verifying against the data we just created.

client = TestClient(app)

# Test Data Credentials (from test_data.py)
USER_EMAIL = "user@test.com"
USER_PASS = "password123"
SELLER_EMAIL = "seller@test.com"
SELLER_PASS = "password123"
ADMIN_EMAIL = "admin@test.com"
ADMIN_PASS = "password123"

def get_auth_token(email, password):
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

# -----------------------------------------------------------------------------
# Authentication Tests
# -----------------------------------------------------------------------------

def test_login_success():
    response = client.post("/auth/login", json={"email": USER_EMAIL, "password": USER_PASS})
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_failure():
    response = client.post("/auth/login", json={"email": USER_EMAIL, "password": "wrongpassword"})
    assert response.status_code == 401

def test_signup():
    # Unique email for every run
    import time
    new_email = f"newuser_{int(time.time())}@test.com"
    response = client.post("/auth/signup", json={
        "name": "New User",
        "email": new_email,
        "password": "password123",
        "role": "user" 
    })
    # Note: Signup might not automatically log in or return token depending on implementation
    # Based on auth.py, it returns the user object.
    assert response.status_code == 200
    assert response.json()["email"] == new_email

# -----------------------------------------------------------------------------
# Product Tests (Public & User)
# -----------------------------------------------------------------------------

def test_get_all_products():
    response = client.get("/products/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_user_cannot_create_product():
    token = get_auth_token(USER_EMAIL, USER_PASS)
    response = client.post(
        "/products/",
        json={
            "name": "User Product",
            "price": 100.0,
            "quantity": 10
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    # Should be 403 Forbidden because users are not sellers
    assert response.status_code == 403

# -----------------------------------------------------------------------------
# Seller Tests
# -----------------------------------------------------------------------------

def test_seller_create_product():
    token = get_auth_token(SELLER_EMAIL, SELLER_PASS)
    response = client.post(
        "/products/",
        json={
            "name": "Seller Product",
            "description": "Created by test",
            "price": 50.0,
            "quantity": 5
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Seller Product"
    return data["id"]

def test_seller_update_own_product():
    # First create a product
    token = get_auth_token(SELLER_EMAIL, SELLER_PASS)
    create_res = client.post(
        "/products/",
        json={"name": "To Update", "price": 10, "quantity": 1},
        headers={"Authorization": f"Bearer {token}"}
    )
    product_id = create_res.json()["id"]

    # Now update it
    update_res = client.put(
        f"/products/{product_id}",
        json={"name": "Updated Name", "price": 20.0},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert update_res.status_code == 200
    assert update_res.json()["name"] == "Updated Name"

def test_seller_delete_own_product():
    # First create
    token = get_auth_token(SELLER_EMAIL, SELLER_PASS)
    create_res = client.post(
        "/products/",
        json={"name": "To Delete", "price": 10, "quantity": 1},
        headers={"Authorization": f"Bearer {token}"}
    )
    product_id = create_res.json()["id"]

    # Delete
    del_res = client.delete(
        f"/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert del_res.status_code == 200

# -----------------------------------------------------------------------------
# Admin Tests
# -----------------------------------------------------------------------------

def test_admin_get_all_users():
    token = get_auth_token(ADMIN_EMAIL, ADMIN_PASS)
    response = client.get("/users/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_user_cannot_get_all_users():
    token = get_auth_token(USER_EMAIL, USER_PASS)
    response = client.get("/users/", headers={"Authorization": f"Bearer {token}"})
    # Should be 403 Forbidden
    assert response.status_code == 403

def test_admin_can_delete_user():
    # Create specific user to delete
    import time
    token = get_auth_token(ADMIN_EMAIL, ADMIN_PASS)
    new_email = f"delete_me_{int(time.time())}@test.com"
    
    # Create user first (public endpoint usually, or admin create)
    # Using signup for simplicity
    client.post("/auth/signup", json={
        "name": "Delete Me",
        "email": new_email,
        "password": "password123"
    })
    
    # Get user id - need to login as admin and search or assume it's the last one
    # Let's search in the list
    users_res = client.get("/users/", headers={"Authorization": f"Bearer {token}"})
    users = users_res.json()
    user_id = next((u["id"] for u in users if u["email"] == new_email), None)
    assert user_id is not None
    
    # Delete
    response = client.delete(f"/users/{user_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200

# -----------------------------------------------------------------------------
# Cart & Wishlist Tests
# -----------------------------------------------------------------------------

def test_cart_workflow():
    token = get_auth_token(USER_EMAIL, USER_PASS)
    headers = {"Authorization": f"Bearer {token}"}
    
    # 1. Get a product ID (e.g., from public list)
    products = client.get("/products/").json()
    product_id = products[0]["id"]
    
    # 2. Add to cart
    add_res = client.post("/cart/", json={"product_id": product_id, "quantity": 1}, headers=headers)
    assert add_res.status_code == 200
    
    # 3. View cart
    view_res = client.get("/cart/", headers=headers)
    assert view_res.status_code == 200
    cart_items = view_res.json()
    cart_item_id = next((item["id"] for item in cart_items if item["product_id"] == product_id), None)
    assert cart_item_id is not None
    
    # 4. Remove from cart
    del_res = client.delete(f"/cart/{cart_item_id}", headers=headers)
    assert del_res.status_code == 200

def test_wishlist_workflow():
    token = get_auth_token(USER_EMAIL, USER_PASS)
    headers = {"Authorization": f"Bearer {token}"}
    
    # 1. Get a product ID
    products = client.get("/products/").json()
    product_id = products[0]["id"]
    
    # 2. Add to wishlist
    add_res = client.post("/wishlist/", json={"product_id": product_id}, headers=headers)
    assert add_res.status_code == 200
    
    # 3. View wishlist
    view_res = client.get("/wishlist/", headers=headers)
    assert view_res.status_code == 200
    wishlist_items = view_res.json()
    wishlist_item_id = next((item["id"] for item in wishlist_items if item["product_id"] == product_id), None)
    assert wishlist_item_id is not None
    
    # 4. Remove from wishlist
    del_res = client.delete(f"/wishlist/{wishlist_item_id}", headers=headers)
    assert del_res.status_code == 200

# -----------------------------------------------------------------------------
# Cross-Seller & Admin Product Tests
# -----------------------------------------------------------------------------

def test_seller_cannot_modify_others_product():
    # Login as Seller 1
    token1 = get_auth_token(SELLER_EMAIL, SELLER_PASS)
    
    # Get a product owned by Seller 2 (from test_data.py, Seller 2 owns products 3 & 4 usually)
    # We can find one by checking owner_id, but we don't know Seller 2's ID easily without query.
    # Alternatively, Seller 1 creates a product, Seller 2 tries to delete it.
    
    # Seller 1 creates product
    create_res = client.post(
        "/products/",
        json={"name": "S1 Product", "price": 10, "quantity": 1},
        headers={"Authorization": f"Bearer {token1}"}
    )
    p_id = create_res.json()["id"]
    
    # Login as Seller 2 (we need credentials, assuming we have them from test_data.py)
    # test_data.py created seller2@test.com / password123
    token2 = get_auth_token("seller2@test.com", "password123")
    
    # Seller 2 tries to delete Seller 1's product
    del_res = client.delete(f"/products/{p_id}", headers={"Authorization": f"Bearer {token2}"})
    assert del_res.status_code == 403

def test_admin_can_manage_products():
    # Admin deletes the product created by Seller 1 above (or any product)
    # First re-create one to be sure
    token1 = get_auth_token(SELLER_EMAIL, SELLER_PASS)
    create_res = client.post(
        "/products/",
        json={"name": "Admin Target", "price": 10, "quantity": 1},
        headers={"Authorization": f"Bearer {token1}"}
    )
    p_id = create_res.json()["id"]
    
    # Login as Admin
    admin_token = get_auth_token(ADMIN_EMAIL, ADMIN_PASS)
    
    # Admin updates it
    update_res = client.put(
        f"/products/{p_id}",
        json={"name": "Admin Updated", "price": 999.0},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert update_res.status_code == 200
    assert update_res.json()["name"] == "Admin Updated"
    
    # Admin deletes it
    del_res = client.delete(f"/products/{p_id}", headers={"Authorization": f"Bearer {admin_token}"})
    assert del_res.status_code == 200


if __name__ == "__main__":
    print("Running tests manually...")
    try:
        test_health_check()
        print("[PASS] Health Check")
        
        test_login_success()
        print("[PASS] Login Success")
        
        test_login_failure()
        print("[PASS] Login Failure")
        
        test_signup()
        print("[PASS] Signup")
        
        test_get_all_products()
        print("[PASS] Get All Products")
        
        test_user_cannot_create_product()
        print("[PASS] User Cannot Create Product")
        
        test_seller_create_product()
        print("[PASS] Seller Create Product")
        
        test_seller_update_own_product()
        print("[PASS] Seller Update Product")
        
        test_seller_delete_own_product()
        print("[PASS] Seller Delete Product")
        
        test_admin_get_all_users()
        print("[PASS] Admin Get Users")
        
        test_user_cannot_get_all_users()
        print("[PASS] User Cannot Get Users")
        
        test_admin_can_delete_user()
        print("[PASS] Admin Delete User")
        
        test_cart_workflow()
        print("[PASS] Cart Workflow")
        
        test_wishlist_workflow()
        print("[PASS] Wishlist Workflow")
        
        test_seller_cannot_modify_others_product()
        print("[PASS] Cross-Seller Restriction")
        
        test_admin_can_manage_products()
        print("[PASS] Admin Product Management")
        
        print("\nALL TESTS PASSED SUCCESSFULLY!")
    except Exception as e:
        print(f"\n[FAIL] TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
