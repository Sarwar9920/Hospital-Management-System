# Let's create the complete Hospital Management System code properly
# I'll create the main file first with proper indentation

main_app_code = '''"""
Hospital Management System - Main Application
A comprehensive desktop application for hospital management using Python Tkinter and SQLite

Features:
- User Authentication (Admin, Doctor, Nurse, Receptionist roles)
- Patient Management
- Doctor Management  
- Appointment Scheduling
- Medical Records Management
- Billing System
- Room Management
- Inventory Management
- Insurance Claims
- Reporting

Requirements:
- Python 3.7+
- tkinter (usually comes with Python)
- sqlite3 (built-in with Python)

Author: AI Assistant
Version: 1.0
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
import hashlib
from datetime import datetime, date, timedelta
import re
import os
import json

class DatabaseManager:
    def __init__(self):
        self.db_path = 'hospital_management.db'
        self.connection = None
        self.cursor = None
        
    def connect(self):
        try:
            self.connection = sqlite3.connect(self.db_path)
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

class HospitalManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Hospital Management System v1.0")
        self.root.geometry("1400x900")
        self.root.configure(bg="#f0f0f0")
        
        # Try to maximize window
        try:
            self.root.state('zoomed')  # Windows
        except:
            try:
                self.root.attributes('-zoomed', True)  # Linux
            except:
                pass  # macOS or other systems
        
        # Initialize database
        self.db = DatabaseManager()
        if not self.db.connect():
            return
        
        self.setup_database()
        
        # Current user info
        self.current_user = None
        self.user_role = None
        
        # Create login window first
        self.show_login()
    
    def setup_database(self):
        """Create database tables if they don't exist"""
        tables = [
            '''CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'doctor', 'nurse', 'receptionist')),
                full_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''',
            
            '''CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT UNIQUE NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                date_of_birth DATE NOT NULL,
                gender TEXT NOT NULL CHECK(gender IN ('Male', 'Female', 'Other')),
                phone TEXT,
                email TEXT,
                address TEXT,
                emergency_contact TEXT,
                emergency_phone TEXT,
                blood_group TEXT,
                medical_history TEXT,
                allergies TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''',
            
            '''CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                doctor_id TEXT UNIQUE NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                specialization TEXT NOT NULL,
                qualification TEXT,
                experience_years INTEGER,
                phone TEXT,
                email TEXT,
                room_number TEXT,
                availability_schedule TEXT,
                consultation_fee REAL,
                is_available INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''',
            
            '''CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appointment_id TEXT UNIQUE NOT NULL,
                patient_id TEXT NOT NULL,
                doctor_id TEXT NOT NULL,
                appointment_date DATE NOT NULL,
                appointment_time TIME NOT NULL,
                purpose TEXT,
                status TEXT DEFAULT 'scheduled' CHECK(status IN ('scheduled', 'completed', 'cancelled')),
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''',
            
            '''CREATE TABLE IF NOT EXISTS medical_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id TEXT UNIQUE NOT NULL,
                patient_id TEXT NOT NULL,
                doctor_id TEXT NOT NULL,
                visit_date DATE NOT NULL,
                diagnosis TEXT,
                treatment TEXT,
                prescription TEXT,
                vital_signs TEXT,
                follow_up_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''',
            
            '''CREATE TABLE IF NOT EXISTS billing (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bill_id TEXT UNIQUE NOT NULL,
                patient_id TEXT NOT NULL,
                appointment_id TEXT,
                total_amount REAL NOT NULL,
                paid_amount REAL DEFAULT 0.00,
                payment_status TEXT DEFAULT 'pending' CHECK(payment_status IN ('pending', 'partial', 'paid')),
                payment_method TEXT,
                insurance_provider TEXT,
                insurance_claim_number TEXT,
                billing_date DATE NOT NULL,
                due_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''',
            
            '''CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_number TEXT UNIQUE NOT NULL,
                room_type TEXT NOT NULL CHECK(room_type IN ('ICU', 'General Ward', 'Private Room', 'Emergency', 'OPD', 'Operation Theater')),
                bed_count INTEGER DEFAULT 1,
                available_beds INTEGER DEFAULT 1,
                daily_rate REAL,
                equipment TEXT,
                status TEXT DEFAULT 'available' CHECK(status IN ('available', 'occupied', 'maintenance')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''',
            
            '''CREATE TABLE IF NOT EXISTS inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_code TEXT UNIQUE NOT NULL,
                item_name TEXT NOT NULL,
                category TEXT,
                current_stock INTEGER DEFAULT 0,
                minimum_stock INTEGER DEFAULT 0,
                unit_price REAL,
                supplier TEXT,
                expiry_date DATE,
                last_restocked DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )'''
        ]
        
        for table_sql in tables:
            self.db.execute_query(table_sql)
        
        # Create default admin user if doesn't exist
        admin_check = self.db.fetch_one("SELECT id FROM users WHERE username = 'admin'")
        if not admin_check:
            admin_password = hashlib.sha256('admin123'.encode()).hexdigest()
            self.db.execute_query(
                "INSERT INTO users (username, password, role, full_name, email) VALUES (?, ?, ?, ?, ?)",
                ('admin', admin_password, 'admin', 'System Administrator', 'admin@hospital.com')
            )
            
        # Add sample data if tables are empty
        self.add_sample_data()
'''

# Save the first part
with open('hospital_management_main_part1.py', 'w') as f:
    f.write(main_app_code)

print("Created hospital_management_main_part1.py with database setup")
print("File size:", len(main_app_code), "characters")