#!/usr/bin/env python3
"""
Simple PostgreSQL Database Setup for Milestone 5
Run this after configuring database credentials in .env
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=" * 80)
print(" PostgreSQL Database Setup - Milestone 5")
print("=" * 80)
print()

# Check if psycopg2 is installed
try:
    import psycopg2
    from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
    print("✅ psycopg2-binary is installed")
except ImportError:
    print("❌ psycopg2-binary not installed")
    print("Run: pip install psycopg2-binary")
    sys.exit(1)

print()
print("=" * 80)
print(" Database Configuration from .env")
print("=" * 80)
print()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'healthcare_anomaly_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres')
}

print(f"Host: {DB_CONFIG['host']}")
print(f"Port: {DB_CONFIG['port']}")
print(f"Database: {DB_CONFIG['database']}")
print(f"User: {DB_CONFIG['user']}")
print(f"Password: {'*' * len(DB_CONFIG['password'])}")
print()

# Try to connect to PostgreSQL
print("=" * 80)
print(" Step 1: Testing PostgreSQL Connection")
print("=" * 80)
print()

try:
    # First connect to default 'postgres' database to create our database
    conn = psycopg2.connect(
        host=DB_CONFIG['host'],
        port=DB_CONFIG['port'],
        database='postgres',  # Connect to default database first
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password']
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    print("✅ Connected to PostgreSQL server")
    
    # Get PostgreSQL version
    cursor.execute("SELECT version();")
    version = cursor.fetchone()[0]
    print(f"✅ PostgreSQL Version: {version.split(',')[0]}")
    print()
    
    # Check if database exists
    print("=" * 80)
    print(" Step 2: Creating Database")
    print("=" * 80)
    print()
    
    cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{DB_CONFIG['database']}'")
    exists = cursor.fetchone()
    
    if exists:
        print(f"⚠️  Database '{DB_CONFIG['database']}' already exists")
    else:
        cursor.execute(f"CREATE DATABASE {DB_CONFIG['database']}")
        print(f"✅ Database '{DB_CONFIG['database']}' created successfully")
    
    cursor.close()
    conn.close()
    print()
    
except psycopg2.OperationalError as e:
    print(f"❌ Connection failed: {e}")
    print()
    print("Troubleshooting:")
    print("1. Make sure PostgreSQL is running:")
    print("   sudo systemctl status postgresql")
    print()
    print("2. Update .env file with correct credentials:")
    print("   DB_HOST=localhost")
    print("   DB_PORT=5432")
    print("   DB_USER=postgres")
    print("   DB_PASSWORD=your_postgres_password")
    print()
    print("3. If you don't know the postgres password, set it:")
    print("   sudo -u postgres psql")
    print("   ALTER USER postgres PASSWORD 'new_password';")
    print("   \\q")
    print()
    sys.exit(1)

# Now connect to our database and create tables
print("=" * 80)
print(" Step 3: Creating Tables and Indexes")
print("=" * 80)
print()

try:
    from database_config import init_database, test_connection
    
    if test_connection():
        print("✅ Connected to healthcare_anomaly_db")
        print()
        
        if init_database():
            print("✅ Tables and indexes created successfully")
        else:
            print("❌ Failed to create tables")
            sys.exit(1)
    else:
        print("❌ Failed to connect to database")
        sys.exit(1)
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("=" * 80)
print(" ✅ Database Setup Complete!")
print("=" * 80)
print()
print("Database is ready for use:")
print(f"  • Database: {DB_CONFIG['database']}")
print(f"  • Host: {DB_CONFIG['host']}:{DB_CONFIG['port']}")
print(f"  • User: {DB_CONFIG['user']}")
print()
print("Next Steps:")
print("  1. Start Flask API: python app.py")
print("  2. Start Consumer: python streaming_consumer_enhanced.py")
print("  3. Start Producer: python streaming_producer.py")
print("  4. Open Dashboard: http://localhost:5000")
print()
print("To view database contents:")
print(f"  psql -U {DB_CONFIG['user']} -d {DB_CONFIG['database']}")
print()
