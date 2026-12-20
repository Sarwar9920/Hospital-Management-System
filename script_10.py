# Let's also create a separate MySQL version configuration file
mysql_config = '''"""
MySQL Configuration for Hospital Management System

To use MySQL instead of SQLite, follow these steps:

1. Install required packages:
   pip install pymysql

2. Set up MySQL database:
   - Create a new database named 'hospital_management_system'
   - Create a MySQL user with appropriate permissions

3. Update the database configuration below with your MySQL credentials
"""

# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Change to your MySQL username
    'password': 'your_password_here',  # Change to your MySQL password
    'database': 'hospital_management_system',
    'charset': 'utf8mb4'
}

# Replace the DatabaseManager class in hospital_management_system.py with this version:

import pymysql

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.cursor = None
        
    def connect(self):
        try:
            self.connection = pymysql.connect(**DB_CONFIG)
            self.cursor = self.connection.cursor()
            return True
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to connect to database: {str(e)}")
            return False
    
    def disconnect(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
    
    def execute_query(self, query, params=None):
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.connection.commit()
            return True
        except Exception as e:
            messagebox.showerror("Query Error", f"Database query failed: {str(e)}")
            return False
    
    def fetch_all(self, query, params=None):
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Query Error", f"Failed to fetch data: {str(e)}")
            return []
    
    def fetch_one(self, query, params=None):
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchone()
        except Exception as e:
            messagebox.showerror("Query Error", f"Failed to fetch data: {str(e)}")
            return None

# MySQL Table Creation Queries (to replace SQLite ones):

MYSQL_TABLES = {
    'users': '''
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            role ENUM('admin', 'doctor', 'nurse', 'receptionist') NOT NULL,
            full_name VARCHAR(100) NOT NULL,
            email VARCHAR(100),
            phone VARCHAR(15),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''',
    
    'patients': '''
        CREATE TABLE IF NOT EXISTS patients (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_id VARCHAR(20) UNIQUE NOT NULL,
            first_name VARCHAR(50) NOT NULL,
            last_name VARCHAR(50) NOT NULL,
            date_of_birth DATE NOT NULL,
            gender ENUM('Male', 'Female', 'Other') NOT NULL,
            phone VARCHAR(15),
            email VARCHAR(100),
            address TEXT,
            emergency_contact VARCHAR(100),
            emergency_phone VARCHAR(15),
            blood_group VARCHAR(5),
            medical_history TEXT,
            allergies TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
    ''',
    
    'doctors': '''
        CREATE TABLE IF NOT EXISTS doctors (
            id INT AUTO_INCREMENT PRIMARY KEY,
            doctor_id VARCHAR(20) UNIQUE NOT NULL,
            first_name VARCHAR(50) NOT NULL,
            last_name VARCHAR(50) NOT NULL,
            specialization VARCHAR(100) NOT NULL,
            qualification VARCHAR(200),
            experience_years INT,
            phone VARCHAR(15),
            email VARCHAR(100),
            room_number VARCHAR(10),
            availability_schedule TEXT,
            consultation_fee DECIMAL(10,2),
            is_available BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''',
    
    'appointments': '''
        CREATE TABLE IF NOT EXISTS appointments (
            id INT AUTO_INCREMENT PRIMARY KEY,
            appointment_id VARCHAR(20) UNIQUE NOT NULL,
            patient_id VARCHAR(20) NOT NULL,
            doctor_id VARCHAR(20) NOT NULL,
            appointment_date DATE NOT NULL,
            appointment_time TIME NOT NULL,
            purpose TEXT,
            status ENUM('scheduled', 'completed', 'cancelled') DEFAULT 'scheduled',
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_patient (patient_id),
            INDEX idx_doctor (doctor_id),
            INDEX idx_date (appointment_date)
        )
    ''',
    
    'medical_records': '''
        CREATE TABLE IF NOT EXISTS medical_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            record_id VARCHAR(20) UNIQUE NOT NULL,
            patient_id VARCHAR(20) NOT NULL,
            doctor_id VARCHAR(20) NOT NULL,
            visit_date DATE NOT NULL,
            diagnosis TEXT,
            treatment TEXT,
            prescription TEXT,
            vital_signs JSON,
            follow_up_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_patient (patient_id),
            INDEX idx_doctor (doctor_id),
            INDEX idx_visit_date (visit_date)
        )
    ''',
    
    'billing': '''
        CREATE TABLE IF NOT EXISTS billing (
            id INT AUTO_INCREMENT PRIMARY KEY,
            bill_id VARCHAR(20) UNIQUE NOT NULL,
            patient_id VARCHAR(20) NOT NULL,
            appointment_id VARCHAR(20),
            total_amount DECIMAL(10,2) NOT NULL,
            paid_amount DECIMAL(10,2) DEFAULT 0.00,
            payment_status ENUM('pending', 'partial', 'paid') DEFAULT 'pending',
            payment_method VARCHAR(50),
            insurance_provider VARCHAR(100),
            insurance_claim_number VARCHAR(50),
            billing_date DATE NOT NULL,
            due_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_patient (patient_id),
            INDEX idx_status (payment_status),
            INDEX idx_date (billing_date)
        )
    ''',
    
    'rooms': '''
        CREATE TABLE IF NOT EXISTS rooms (
            id INT AUTO_INCREMENT PRIMARY KEY,
            room_number VARCHAR(10) UNIQUE NOT NULL,
            room_type ENUM('ICU', 'General Ward', 'Private Room', 'Emergency', 'OPD', 'Operation Theater') NOT NULL,
            bed_count INT DEFAULT 1,
            available_beds INT DEFAULT 1,
            daily_rate DECIMAL(10,2),
            equipment TEXT,
            status ENUM('available', 'occupied', 'maintenance') DEFAULT 'available',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_type (room_type),
            INDEX idx_status (status)
        )
    ''',
    
    'inventory': '''
        CREATE TABLE IF NOT EXISTS inventory (
            id INT AUTO_INCREMENT PRIMARY KEY,
            item_code VARCHAR(20) UNIQUE NOT NULL,
            item_name VARCHAR(100) NOT NULL,
            category VARCHAR(50),
            current_stock INT DEFAULT 0,
            minimum_stock INT DEFAULT 0,
            unit_price DECIMAL(10,2),
            supplier VARCHAR(100),
            expiry_date DATE,
            last_restocked DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_category (category),
            INDEX idx_expiry (expiry_date),
            INDEX idx_stock (current_stock)
        )
    '''
}

# Instructions for switching to MySQL:
print("""
MYSQL SETUP INSTRUCTIONS:

1. Install MySQL Server on your system
2. Create a new database:
   CREATE DATABASE hospital_management_system;
   
3. Create a MySQL user (optional but recommended):
   CREATE USER 'hospital_user'@'localhost' IDENTIFIED BY 'secure_password';
   GRANT ALL PRIVILEGES ON hospital_management_system.* TO 'hospital_user'@'localhost';
   FLUSH PRIVILEGES;
   
4. Update DB_CONFIG in this file with your credentials
5. Replace the DatabaseManager class in hospital_management_system.py
6. Replace table creation queries with MYSQL_TABLES
7. Install pymysql: pip install pymysql

For production use, consider:
- Using environment variables for database credentials
- Setting up SSL connections
- Implementing connection pooling
- Regular database backups
""")
'''

with open('mysql_setup.py', 'w') as f:
    f.write(mysql_config)

print("Created mysql_setup.py with MySQL configuration and instructions")

# Create a simple installation script
install_script = '''#!/usr/bin/env python3
"""
Hospital Management System Installation Script
"""

import os
import sys
import subprocess

def check_python_version():
    """Check if Python version is 3.7+"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required!")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} is compatible")
    return True

def install_requirements():
    """Install MySQL requirements if needed"""
    try:
        choice = input("Do you want to use MySQL instead of SQLite? (y/N): ").lower()
        if choice in ['y', 'yes']:
            print("Installing MySQL requirements...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements_mysql.txt'])
            print("✅ MySQL requirements installed")
            print("📝 Please configure MySQL settings in mysql_setup.py")
        else:
            print("✅ Using SQLite (no additional requirements needed)")
    except subprocess.CalledProcessError:
        print("❌ Failed to install requirements")
        return False
    except FileNotFoundError:
        print("⚠️ requirements_mysql.txt not found, skipping MySQL installation")
    return True

def create_directories():
    """Create necessary directories"""
    directories = ['logs', 'backups', 'reports']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")

def run_application():
    """Run the application"""
    try:
        print("\\n🚀 Starting Hospital Management System...")
        subprocess.run([sys.executable, 'hospital_management_system.py'])
    except FileNotFoundError:
        print("❌ hospital_management_system.py not found!")
        return False
    return True

def main():
    """Main installation function"""
    print("="*50)
    print("HOSPITAL MANAGEMENT SYSTEM INSTALLER")
    print("="*50)
    
    # Check Python version
    if not check_python_version():
        input("Press Enter to exit...")
        return
    
    # Install requirements
    if not install_requirements():
        input("Press Enter to exit...")
        return
    
    # Create directories
    create_directories()
    
    # Ask if user wants to run the application
    choice = input("\\nDo you want to run the application now? (Y/n): ").lower()
    if choice in ['', 'y', 'yes']:
        run_application()
    
    print("\\n✅ Installation complete!")
    print("\\nTo run the application later, use:")
    print("  python hospital_management_system.py")
    print("\\nDefault login credentials:")
    print("  Username: admin")
    print("  Password: admin123")
    
    input("\\nPress Enter to exit...")

if __name__ == "__main__":
    main()
'''

with open('install.py', 'w') as f:
    f.write(install_script)

print("Created install.py - Installation script")

# Create a simple backup script
backup_script = '''#!/usr/bin/env python3
"""
Hospital Management System Database Backup Script
"""

import os
import shutil
import datetime

def backup_database():
    """Create a backup of the SQLite database"""
    db_file = 'hospital_management.db'
    
    if not os.path.exists(db_file):
        print(f"❌ Database file {db_file} not found!")
        return False
    
    # Create backup directory if it doesn't exist
    backup_dir = 'backups'
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
    
    # Generate backup filename with timestamp
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_filename = f'hospital_backup_{timestamp}.db'
    backup_path = os.path.join(backup_dir, backup_filename)
    
    try:
        shutil.copy2(db_file, backup_path)
        print(f"✅ Database backed up to: {backup_path}")
        
        # Get file size
        size = os.path.getsize(backup_path)
        print(f"📊 Backup size: {size:,} bytes")
        
        return True
    except Exception as e:
        print(f"❌ Backup failed: {str(e)}")
        return False

def list_backups():
    """List all available backups"""
    backup_dir = 'backups'
    
    if not os.path.exists(backup_dir):
        print("📂 No backups directory found")
        return
    
    backups = [f for f in os.listdir(backup_dir) if f.endswith('.db')]
    
    if not backups:
        print("📂 No backups found")
        return
    
    print("\\n📋 Available backups:")
    print("-" * 50)
    
    for backup in sorted(backups, reverse=True):
        backup_path = os.path.join(backup_dir, backup)
        size = os.path.getsize(backup_path)
        mtime = os.path.getmtime(backup_path)
        date_str = datetime.datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
        
        print(f"📄 {backup}")
        print(f"   📅 Date: {date_str}")
        print(f"   📊 Size: {size:,} bytes")
        print()

def main():
    """Main backup function"""
    print("="*50)
    print("HOSPITAL MANAGEMENT SYSTEM BACKUP UTILITY")
    print("="*50)
    
    while True:
        print("\\nOptions:")
        print("1. Create new backup")
        print("2. List existing backups")
        print("3. Exit")
        
        choice = input("\\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            print("\\n🔄 Creating backup...")
            backup_database()
        elif choice == '2':
            list_backups()
        elif choice == '3':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()
'''

with open('backup.py', 'w') as f:
    f.write(backup_script)

print("Created backup.py - Database backup utility")

print("\\n" + "="*60)
print("🏥 COMPLETE HOSPITAL MANAGEMENT SYSTEM PROJECT READY! 🏥")
print("="*60)
print("\\n📁 Project Files Created:")
print("🎯 hospital_management_system.py   - Main application (60KB+)")
print("📖 README.md                       - Complete documentation")
print("🔧 mysql_setup.py                  - MySQL configuration")
print("📋 requirements_mysql.txt          - MySQL dependencies")
print("🚀 install.py                      - Installation script")
print("💾 backup.py                       - Database backup utility")
print("🖱️  run_hospital_system.bat        - Windows launcher")

print("\\n✨ SYSTEM FEATURES:")
print("🔐 Multi-user authentication (Admin/Doctor/Nurse/Receptionist)")
print("👥 Complete patient management with medical history")
print("👨‍⚕️ Doctor profiles with specializations and availability")
print("📅 Appointment scheduling system")
print("💊 Medical records and prescription management")
print("💰 Billing system with insurance claims")
print("🛏️  Room and bed management")
print("📦 Inventory management with low stock alerts")
print("📊 Dashboard with real-time statistics")
print("📈 Reports and analytics")

print("\\n🚀 QUICK START:")
print("1️⃣  python hospital_management_system.py")
print("2️⃣  Login: admin / admin123")
print("3️⃣  Explore all modules!")

print("\\n💡 ADVANCED SETUP:")
print("🔹 Run install.py for guided setup")
print("🔹 Use mysql_setup.py for MySQL database")
print("🔹 Use backup.py for database backups")

print("\\n🎉 Your hospital management system is ready for deployment!")
print("="*60)