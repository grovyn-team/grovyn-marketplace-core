"""
Database Migration Script: Add role column to users table

This script safely adds a 'role' column to existing users table
and sets default role to 'user' for all existing users.
"""

from sqlalchemy import text
from database import engine, SessionLocal
from models.user import User

def migrate_add_role():
    """Add role column to users table if it doesn't exist"""
    
    db = SessionLocal()
    
    try:
        # Check if role column already exists
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='users' AND column_name='role'
        """))
        
        if result.fetchone():
            print("✓ Role column already exists. No migration needed.")
            return
        
        # Add role column with default value
        print("Adding 'role' column to users table...")
        db.execute(text("""
            ALTER TABLE users 
            ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'user'
        """))
        
        db.commit()
        print("✓ Successfully added 'role' column to users table")
        print("✓ All existing users have been assigned 'user' role by default")
        
    except Exception as e:
        db.rollback()
        print(f"✗ Migration failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("Database Migration: Add Role Column")
    print("=" * 60)
    migrate_add_role()
    print("=" * 60)
    print("Migration complete!")
