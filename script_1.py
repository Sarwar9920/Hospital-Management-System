# Let's create the complete Hospital Management System code and save it to files
# We'll create multiple Python files for better organization

# First, let's create the main application file with sqlite instead of MySQL for simplicity
# and provide installation instructions for both sqlite and MySQL versions

main_app_code = '''
"""
Hospital Management System - Main Application
A comprehensive desktop application for hospital management using Python Tkinter and SQLite/MySQL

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
    def __init__(self, db_type='sqlite'):
        self.db_type = db_type
        self.connection = None
        self.cursor = None
        
        if db_type == 'sqlite':
            self.db_path = 'hospital_management.db'
        
    def connect(self):
        try:
            if self.db_type == 'sqlite':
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
        self.root.state('zoomed')  # Maximize window
        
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
        tables = {
            'users': '''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('admin', 'doctor', 'nurse', 'receptionist')),
                    full_name TEXT NOT NULL,
                    email TEXT,
                    phone TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            'patients': '''
                CREATE TABLE IF NOT EXISTS patients (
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
                )
            ''',
            'doctors': '''
                CREATE TABLE IF NOT EXISTS doctors (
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
                )
            ''',
            'appointments': '''
                CREATE TABLE IF NOT EXISTS appointments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    appointment_id TEXT UNIQUE NOT NULL,
                    patient_id TEXT NOT NULL,
                    doctor_id TEXT NOT NULL,
                    appointment_date DATE NOT NULL,
                    appointment_time TIME NOT NULL,
                    purpose TEXT,
                    status TEXT DEFAULT 'scheduled' CHECK(status IN ('scheduled', 'completed', 'cancelled')),
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
                    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
                )
            ''',
            'medical_records': '''
                CREATE TABLE IF NOT EXISTS medical_records (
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
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
                    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
                )
            ''',
            'billing': '''
                CREATE TABLE IF NOT EXISTS billing (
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
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                )
            ''',
            'rooms': '''
                CREATE TABLE IF NOT EXISTS rooms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    room_number TEXT UNIQUE NOT NULL,
                    room_type TEXT NOT NULL CHECK(room_type IN ('ICU', 'General Ward', 'Private Room', 'Emergency', 'OPD', 'Operation Theater')),
                    bed_count INTEGER DEFAULT 1,
                    available_beds INTEGER DEFAULT 1,
                    daily_rate REAL,
                    equipment TEXT,
                    status TEXT DEFAULT 'available' CHECK(status IN ('available', 'occupied', 'maintenance')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            'inventory': '''
                CREATE TABLE IF NOT EXISTS inventory (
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
                )
            '''
        }
        
        for table_name, table_sql in tables.items():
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
    
    def add_sample_data(self):
        """Add sample data for demonstration"""
        # Check if sample data already exists
        if self.db.fetch_one("SELECT id FROM patients LIMIT 1"):
            return
        
        # Sample patients
        sample_patients = [
            ('PAT001', 'John', 'Doe', '1985-03-15', 'Male', '9876543210', 'john.doe@email.com', 
             '123 Main St, City', 'Jane Doe', '9876543211', 'A+', 'No significant history', 'None'),
            ('PAT002', 'Jane', 'Smith', '1990-07-22', 'Female', '9876543212', 'jane.smith@email.com',
             '456 Oak Ave, City', 'Bob Smith', '9876543213', 'B+', 'Diabetes', 'Penicillin'),
            ('PAT003', 'Robert', 'Johnson', '1978-11-08', 'Male', '9876543214', 'robert.j@email.com',
             '789 Pine St, City', 'Mary Johnson', '9876543215', 'O-', 'Hypertension', 'None')
        ]
        
        for patient in sample_patients:
            self.db.execute_query(
                '''INSERT INTO patients (patient_id, first_name, last_name, date_of_birth, gender, 
                   phone, email, address, emergency_contact, emergency_phone, blood_group, 
                   medical_history, allergies) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                patient
            )
        
        # Sample doctors
        sample_doctors = [
            ('DOC001', 'Dr. Sarah', 'Wilson', 'Cardiology', 'MD, Cardiology', 15, '9876543216',
             'sarah.wilson@hospital.com', 'R101', 'Mon-Fri 9AM-5PM', 500.00, 1),
            ('DOC002', 'Dr. Michael', 'Brown', 'Pediatrics', 'MD, Pediatrics', 12, '9876543217',
             'michael.brown@hospital.com', 'R102', 'Mon-Sat 8AM-4PM', 400.00, 1),
            ('DOC003', 'Dr. Emily', 'Davis', 'Orthopedics', 'MD, Orthopedic Surgery', 18, '9876543218',
             'emily.davis@hospital.com', 'R103', 'Tue-Sat 10AM-6PM', 600.00, 1)
        ]
        
        for doctor in sample_doctors:
            self.db.execute_query(
                '''INSERT INTO doctors (doctor_id, first_name, last_name, specialization, qualification,
                   experience_years, phone, email, room_number, availability_schedule, 
                   consultation_fee, is_available) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                doctor
            )
        
        # Sample rooms
        sample_rooms = [
            ('101', 'General Ward', 4, 2, 100.00, 'Basic equipment', 'available'),
            ('102', 'Private Room', 1, 1, 250.00, 'AC, TV, Private bathroom', 'available'),
            ('201', 'ICU', 1, 0, 500.00, 'Ventilator, Monitors', 'occupied'),
            ('OT1', 'Operation Theater', 1, 1, 1000.00, 'Surgical equipment', 'available')
        ]
        
        for room in sample_rooms:
            self.db.execute_query(
                '''INSERT INTO rooms (room_number, room_type, bed_count, available_beds,
                   daily_rate, equipment, status) VALUES (?, ?, ?, ?, ?, ?, ?)''',
                room
            )
        
        # Sample inventory
        sample_inventory = [
            ('MED001', 'Paracetamol 500mg', 'Medicine', 1000, 100, 0.50, 'MedSupply Co', '2025-12-31'),
            ('MED002', 'Amoxicillin 250mg', 'Antibiotic', 500, 50, 2.00, 'MedSupply Co', '2025-08-15'),
            ('EQP001', 'Disposable Syringes', 'Equipment', 5000, 500, 0.25, 'MedTech Ltd', '2026-01-01'),
            ('SUP001', 'Surgical Gloves', 'Supplies', 2000, 200, 0.75, 'SafeMed Inc', '2025-10-30')
        ]
        
        for item in sample_inventory:
            self.db.execute_query(
                '''INSERT INTO inventory (item_code, item_name, category, current_stock, minimum_stock,
                   unit_price, supplier, expiry_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                item
            )

    # Continue with the rest of the methods in the next code block...
'''

# Save the main application code to a file
with open('hospital_management_main.py', 'w') as f:
    f.write(main_app_code)

print("Created hospital_management_main.py")
print("File size:", len(main_app_code), "characters")