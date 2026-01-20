"""
Supabase Database Setup Script
Run this script to create tables and storage buckets.

Usage:
    1. Set your Supabase credentials in .env
    2. Run: python setup_database.py
"""

import os
from dotenv import load_dotenv
from supabase import create_client

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_SERVICE_KEY", "")

if not SUPABASE_URL or SUPABASE_URL == "https://xxx.supabase.co":
    print("❌ Error: Please configure SUPABASE_URL in .env file")
    print("   Get it from: Supabase Dashboard > Settings > API")
    exit(1)

if not SUPABASE_SERVICE_KEY or SUPABASE_SERVICE_KEY == "xxx":
    print("❌ Error: Please configure SUPABASE_SERVICE_ROLE_KEY in .env file")
    print("   Get it from: Supabase Dashboard > Settings > API > service_role key")
    exit(1)

print(f"🔗 Connecting to Supabase: {SUPABASE_URL}")
client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# Storage buckets to create
BUCKETS = [
    ("user-photos", True),    # (name, public)
    ("dress-images", True),
    ("results", True),
    ("thumbnails", True),
]

def create_storage_buckets():
    """Create storage buckets if they don't exist."""
    print("\n📦 Setting up storage buckets...")
    
    storage = client.storage
    
    for bucket_name, is_public in BUCKETS:
        try:
            # Try to get bucket (to check if exists)
            storage.get_bucket(bucket_name)
            print(f"   ✓ Bucket '{bucket_name}' already exists")
        except Exception:
            try:
                storage.create_bucket(bucket_name, options={"public": is_public})
                print(f"   ✓ Created bucket '{bucket_name}' (public={is_public})")
            except Exception as e:
                print(f"   ⚠ Could not create '{bucket_name}': {e}")

def verify_tables():
    """Check if required tables exist."""
    print("\n🗄️  Verifying database tables...")
    
    tables = ["users", "images", "generations", "generation_metadata"]
    
    for table in tables:
        try:
            result = client.table(table).select("id").limit(1).execute()
            print(f"   ✓ Table '{table}' exists")
        except Exception as e:
            print(f"   ❌ Table '{table}' not found - run database/schema.sql in Supabase SQL Editor")

def main():
    print("=" * 50)
    print("  Virtual Try-On MVP - Database Setup")
    print("=" * 50)
    
    # Create storage buckets
    create_storage_buckets()
    
    # Verify tables
    verify_tables()
    
    print("\n" + "=" * 50)
    print("✅ Setup complete!")
    print("\nNext steps:")
    print("1. If tables are missing, run database/schema.sql in Supabase SQL Editor")
    print("2. Start the server: python -m uvicorn app.main:app --reload")
    print("=" * 50)

if __name__ == "__main__":
    main()
