#!/usr/bin/env python3
"""
Database backup utility for Hospital Management System
"""

import os
import shutil
import datetime

def backup_database():
    db_file = 'hospital_management.db'

    if not os.path.exists(db_file):
        print("❌ Database not found!")
        return False

    # Create backup directory
    os.makedirs('backups', exist_ok=True)

    # Create backup with timestamp
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f'backups/hospital_backup_{timestamp}.db'

    try:
        shutil.copy2(db_file, backup_file)
        size = os.path.getsize(backup_file)
        print(f"✅ Backup created: {backup_file}")
        print(f"📊 Size: {size:,} bytes")
        return True
    except Exception as e:
        print(f"❌ Backup failed: {e}")
        return False

def list_backups():
    if not os.path.exists('backups'):
        print("📂 No backups found")
        return

    backups = [f for f in os.listdir('backups') if f.endswith('.db')]
    if not backups:
        print("📂 No backup files found")
        return

    print("\n📋 Available backups:")
    for backup in sorted(backups, reverse=True):
        path = os.path.join('backups', backup)
        size = os.path.getsize(path)
        mtime = datetime.datetime.fromtimestamp(os.path.getmtime(path))
        print(f"📄 {backup} ({size:,} bytes) - {mtime.strftime('%Y-%m-%d %H:%M')}")

def main():
    print("💾 Hospital Management System Backup Utility")
    print("=" * 45)

    while True:
        print("\n1. Create backup")
        print("2. List backups")
        print("3. Exit")

        choice = input("\nChoice (1-3): ").strip()

        if choice == '1':
            backup_database()
        elif choice == '2':
            list_backups()
        elif choice == '3':
            break
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()
