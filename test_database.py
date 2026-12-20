#!/usr/bin/env python3
"""
Simple test script for Hospital Management System
Tests basic database functionality
"""

import sqlite3
import os

def test_database():
    """Test basic database operations"""
    print("🧪 Testing Hospital Management System Database...")

    # Check if database exists
    if os.path.exists('hospital_management.db'):
        print("✅ Database file exists")
    else:
        print("❌ Database file not found")
        return False

    try:
        # Connect to database
        conn = sqlite3.connect('hospital_management.db')
        cursor = conn.cursor()

        # Test tables exist
        tables = ['users', 'patients', 'doctors', 'appointments', 'rooms', 'inventory']
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"✅ {table}: {count} records")

        # Test sample data
        cursor.execute("SELECT username FROM users WHERE role = 'admin'")
        admin = cursor.fetchone()
        if admin:
            print(f"✅ Admin user found: {admin[0]}")
        else:
            print("❌ No admin user found")

        conn.close()
        print("\n🎉 Database test completed successfully!")
        return True

    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

if __name__ == "__main__":
    test_database()
