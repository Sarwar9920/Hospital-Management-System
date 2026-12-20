"""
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

Usage:
    python hospital_management_system.py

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

        # Create users table
        self.db.execute_query('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create patients table
        self.db.execute_query('''
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT UNIQUE NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                date_of_birth DATE NOT NULL,
                gender TEXT NOT NULL,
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
        ''')

        # Create doctors table
        self.db.execute_query('''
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
        ''')

        # Create appointments table
        self.db.execute_query('''
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appointment_id TEXT UNIQUE NOT NULL,
                patient_id TEXT NOT NULL,
                doctor_id TEXT NOT NULL,
                appointment_date DATE NOT NULL,
                appointment_time TIME NOT NULL,
                purpose TEXT,
                status TEXT DEFAULT 'scheduled',
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create medical_records table
        self.db.execute_query('''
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
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create billing table
        self.db.execute_query('''
            CREATE TABLE IF NOT EXISTS billing (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bill_id TEXT UNIQUE NOT NULL,
                patient_id TEXT NOT NULL,
                appointment_id TEXT,
                total_amount REAL NOT NULL,
                paid_amount REAL DEFAULT 0.00,
                payment_status TEXT DEFAULT 'pending',
                payment_method TEXT,
                insurance_provider TEXT,
                insurance_claim_number TEXT,
                billing_date DATE NOT NULL,
                due_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create rooms table
        self.db.execute_query('''
            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_number TEXT UNIQUE NOT NULL,
                room_type TEXT NOT NULL,
                bed_count INTEGER DEFAULT 1,
                available_beds INTEGER DEFAULT 1,
                daily_rate REAL,
                equipment TEXT,
                status TEXT DEFAULT 'available',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create inventory table
        self.db.execute_query('''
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
        ''')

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

    def show_login(self):
        """Display login window"""
        # Clear the main window
        for widget in self.root.winfo_children():
            widget.destroy()

        # Create login frame
        login_frame = tk.Frame(self.root, bg="#ffffff", padx=50, pady=50)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Title
        title_label = tk.Label(login_frame, text="Hospital Management System", 
                              font=("Arial", 24, "bold"), bg="#ffffff", fg="#2c3e50")
        title_label.pack(pady=(0, 30))

        # Subtitle
        subtitle_label = tk.Label(login_frame, text="Please login to continue", 
                                 font=("Arial", 12), bg="#ffffff", fg="#7f8c8d")
        subtitle_label.pack(pady=(0, 20))

        # Login form
        tk.Label(login_frame, text="Username:", font=("Arial", 12), bg="#ffffff").pack(pady=(10, 5))
        self.username_entry = tk.Entry(login_frame, font=("Arial", 12), width=25)
        self.username_entry.pack(pady=(0, 10))

        tk.Label(login_frame, text="Password:", font=("Arial", 12), bg="#ffffff").pack(pady=(10, 5))
        self.password_entry = tk.Entry(login_frame, font=("Arial", 12), width=25, show="*")
        self.password_entry.pack(pady=(0, 20))

        # Login button
        login_btn = tk.Button(login_frame, text="Login", font=("Arial", 14, "bold"),
                             bg="#3498db", fg="white", padx=30, pady=10,
                             command=self.authenticate_user)
        login_btn.pack(pady=10)

        # Add user button (for admin to add new users)
        add_user_btn = tk.Button(login_frame, text="Add New User", font=("Arial", 10),
                                bg="#95a5a6", fg="white", command=self.show_add_user_dialog)
        add_user_btn.pack(pady=5)

        # Default login info
        info_text = "Default Login:\nUsername: admin\nPassword: admin123"
        tk.Label(login_frame, text=info_text, font=("Arial", 9), 
                bg="#ffffff", fg="#95a5a6", justify="left").pack(pady=(20, 0))

        # Bind Enter key to login
        self.root.bind('<Return>', lambda event: self.authenticate_user())

        # Focus on username entry
        self.username_entry.focus()

    def authenticate_user(self):
        """Authenticate user login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        # Hash the password
        password_hash = hashlib.sha256(password.encode()).hexdigest()

        # Check credentials
        user = self.db.fetch_one(
            "SELECT id, username, role, full_name FROM users WHERE username = ? AND password = ?",
            (username, password_hash)
        )

        if user:
            self.current_user = {
                'id': user[0],
                'username': user[1],
                'role': user[2],
                'full_name': user[3]
            }
            messagebox.showinfo("Success", f"Welcome, {user[3]}!")
            self.show_main_dashboard()
        else:
            messagebox.showerror("Error", "Invalid username or password")

    def show_add_user_dialog(self):
        """Show dialog to add new user"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New User")
        dialog.geometry("400x600")
        dialog.configure(bg="#ffffff")
        dialog.transient(self.root)
        dialog.grab_set()

        # Center the dialog
        dialog.geometry("+{}+{}".format(
            int(self.root.winfo_x() + self.root.winfo_width()/2 - 200),
            int(self.root.winfo_y() + self.root.winfo_height()/2 - 300)
        ))

        # Title
        tk.Label(dialog, text="Add New User", font=("Arial", 16, "bold"), 
                bg="#ffffff", fg="#2c3e50").pack(pady=20)

        # Form fields
        fields = {}

        field_list = [
            ('full_name', 'Full Name:'),
            ('username', 'Username:'),
            ('password', 'Password:'),
            ('email', 'Email:'),
            ('phone', 'Phone:')
        ]

        for field, label in field_list:
            tk.Label(dialog, text=label, font=("Arial", 10), bg="#ffffff").pack(pady=(10, 5))
            if field == 'password':
                fields[field] = tk.Entry(dialog, font=("Arial", 10), width=30, show="*")
            else:
                fields[field] = tk.Entry(dialog, font=("Arial", 10), width=30)
            fields[field].pack(pady=(0, 5))

        # Role selection
        tk.Label(dialog, text="Role:", font=("Arial", 10), bg="#ffffff").pack(pady=(10, 5))
        role_var = tk.StringVar(value="receptionist")
        role_combo = ttk.Combobox(dialog, textvariable=role_var, width=27,
                                 values=["admin", "doctor", "nurse", "receptionist"],
                                 state="readonly")
        role_combo.pack(pady=(0, 20))

        def save_user():
            # Validate inputs
            for field, entry in fields.items():
                if not entry.get().strip():
                    messagebox.showerror("Error", f"Please enter {field.replace('_', ' ').title()}")
                    return

            if not role_var.get():
                messagebox.showerror("Error", "Please select a role")
                return

            # Check if username already exists
            existing_user = self.db.fetch_one(
                "SELECT id FROM users WHERE username = ?", (fields['username'].get().strip(),)
            )
            if existing_user:
                messagebox.showerror("Error", "Username already exists")
                return

            # Hash password
            password_hash = hashlib.sha256(fields['password'].get().strip().encode()).hexdigest()

            # Insert new user
            success = self.db.execute_query(
                """INSERT INTO users (username, password, role, full_name, email, phone) 
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (fields['username'].get().strip(), password_hash, role_var.get(),
                 fields['full_name'].get().strip(), fields['email'].get().strip(),
                 fields['phone'].get().strip())
            )

            if success:
                messagebox.showinfo("Success", "User added successfully!")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to add user")

        # Buttons
        btn_frame = tk.Frame(dialog, bg="#ffffff")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="Save", font=("Arial", 12), bg="#27ae60", fg="white",
                 padx=20, command=save_user).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Cancel", font=("Arial", 12), bg="#e74c3c", fg="white",
                 padx=20, command=dialog.destroy).pack(side="left", padx=10)

    def show_main_dashboard(self):
        """Display main dashboard"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()

        # Create main frame
        main_frame = tk.Frame(self.root, bg="#ecf0f1")
        main_frame.pack(fill="both", expand=True)

        # Header frame
        header_frame = tk.Frame(main_frame, bg="#2c3e50", height=80)
        header_frame.pack(fill="x", pady=(0, 10))
        header_frame.pack_propagate(False)

        # Title and user info
        tk.Label(header_frame, text="Hospital Management System", 
                font=("Arial", 20, "bold"), bg="#2c3e50", fg="white").pack(side="left", padx=20, pady=20)

        user_info = f"Welcome, {self.current_user['full_name']} ({self.current_user['role'].title()})"
        tk.Label(header_frame, text=user_info, font=("Arial", 12), 
                bg="#2c3e50", fg="white").pack(side="right", padx=20, pady=20)

        # Navigation frame
        nav_frame = tk.Frame(main_frame, bg="#34495e", height=60)
        nav_frame.pack(fill="x", pady=(0, 10))
        nav_frame.pack_propagate(False)

        # Navigation buttons based on user role
        nav_buttons = []

        if self.current_user['role'] in ['admin', 'receptionist']:
            nav_buttons.extend([
                ("Dashboard", self.show_dashboard_content),
                ("Reception", self.show_reception),
                ("Patients", self.show_patients),
                ("Doctors", self.show_doctors),
                ("Appointments", self.show_appointments),
                ("Rooms", self.show_rooms),
                ("Billing", self.show_billing),
            ])

        if self.current_user['role'] in ['admin', 'doctor', 'nurse']:
            nav_buttons.extend([
                ("Medical Records", self.show_medical_records),
                ("Inventory", self.show_inventory),
            ])

        if self.current_user['role'] == 'admin':
            nav_buttons.extend([
                ("Insurance", self.show_insurance),
                ("Reports", self.show_reports),
            ])

        nav_buttons.append(("Logout", self.logout))

        for text, command in nav_buttons:
            btn = tk.Button(nav_frame, text=text, font=("Arial", 10), 
                           bg="#3498db", fg="white", padx=15, pady=5,
                           command=command, relief="flat")
            btn.pack(side="left", padx=5, pady=10)

        # Content frame
        self.content_frame = tk.Frame(main_frame, bg="#ffffff", relief="raised", bd=1)
        self.content_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Show default content (dashboard)
        self.show_dashboard_content()

    def logout(self):
        """Logout current user"""
        self.current_user = None
        self.user_role = None
        self.show_login()
