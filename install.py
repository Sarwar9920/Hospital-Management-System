#!/usr/bin/env python3
"""
Hospital Management System Installation Script
Helps set up the application and dependencies
"""

import os
import sys
import subprocess

def check_python():
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ required!")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} OK")
    return True

def install_mysql():
    choice = input("Use MySQL instead of SQLite? (y/N): ")
    if choice.lower() in ['y', 'yes']:
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pymysql'])
            print("✅ MySQL support installed")
            return True
        except:
            print("❌ MySQL installation failed")
    return False

def main():
    print("🏥 Hospital Management System Setup")
    print("=" * 40)

    if not check_python():
        return

    mysql_installed = install_mysql()

    print("\n🚀 Setup complete!")
    print("\nTo run: python hospital_management_system.py")
    print("Login: admin / admin123")

    if mysql_installed:
        print("\n📝 Configure MySQL in mysql_setup_guide.md")

if __name__ == "__main__":
    main()
