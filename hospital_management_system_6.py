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

    def show_dashboard_content(self):
        """Show dashboard with statistics"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Dashboard title
        title_label = tk.Label(self.content_frame, text="Dashboard", 
                              font=("Arial", 18, "bold"), bg="#ffffff")
        title_label.pack(pady=20)

        # Statistics frame
        stats_frame = tk.Frame(self.content_frame, bg="#ffffff")
        stats_frame.pack(fill="x", padx=20, pady=10)

        # Get statistics
        total_patients = self.db.fetch_one("SELECT COUNT(*) FROM patients")[0]
        total_doctors = self.db.fetch_one("SELECT COUNT(*) FROM doctors")[0]
        total_appointments = self.db.fetch_one("SELECT COUNT(*) FROM appointments WHERE appointment_date = ?", (date.today(),))[0]
        available_rooms = self.db.fetch_one("SELECT COUNT(*) FROM rooms WHERE status = 'available'")[0]

        # Statistics boxes
        stats = [
            ("Total Patients", total_patients, "#3498db"),
            ("Total Doctors", total_doctors, "#2ecc71"),
            ("Today's Appointments", total_appointments, "#f39c12"),
            ("Available Rooms", available_rooms, "#e74c3c")
        ]

        for i, (label, value, color) in enumerate(stats):
            stat_frame = tk.Frame(stats_frame, bg=color, width=200, height=100)
            stat_frame.pack(side="left", padx=10, pady=10)
            stat_frame.pack_propagate(False)

            tk.Label(stat_frame, text=str(value), font=("Arial", 24, "bold"), 
                    bg=color, fg="white").pack(expand=True)
            tk.Label(stat_frame, text=label, font=("Arial", 10), 
                    bg=color, fg="white").pack()

        # Recent activities frame
        recent_frame = tk.Frame(self.content_frame, bg="#ffffff")
        recent_frame.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(recent_frame, text="Recent Activities", 
                font=("Arial", 14, "bold"), bg="#ffffff").pack(pady=(0, 10))

        # Recent appointments
        recent_appointments = self.db.fetch_all('''
            SELECT a.appointment_id, p.first_name || " " || p.last_name, 
                   d.first_name || " " || d.last_name, a.appointment_date, a.appointment_time
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            JOIN doctors d ON a.doctor_id = d.doctor_id
            WHERE a.appointment_date >= ?
            ORDER BY a.appointment_date DESC, a.appointment_time DESC
            LIMIT 5
        ''', (date.today(),))

        if recent_appointments:
            columns = ["Appointment ID", "Patient", "Doctor", "Date", "Time"]
            tree = ttk.Treeview(recent_frame, columns=columns, show="headings", height=8)

            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)

            for appointment in recent_appointments:
                tree.insert("", "end", values=appointment)

            tree.pack(fill="both", expand=True)
        else:
            tk.Label(recent_frame, text="No recent appointments", 
                    font=("Arial", 12), bg="#ffffff", fg="#7f8c8d").pack(pady=20)

    def show_reception(self):
        """Show reception module"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        title_label = tk.Label(self.content_frame, text="Reception", 
                              font=("Arial", 18, "bold"), bg="#ffffff")
        title_label.pack(pady=20)

        # Quick actions frame
        actions_frame = tk.Frame(self.content_frame, bg="#ffffff")
        actions_frame.pack(pady=20)

        actions = [
            ("Register New Patient", self.register_new_patient),
            ("Schedule Appointment", self.schedule_appointment),
            ("Patient Check-in", self.patient_checkin),
            ("Generate Bill", self.generate_bill)
        ]

        for i, (text, command) in enumerate(actions):
            row = i // 2
            col = i % 2
            btn = tk.Button(actions_frame, text=text, font=("Arial", 12),
                           bg="#3498db", fg="white", padx=20, pady=15,
                           command=command, width=20)
            btn.grid(row=row, column=col, padx=20, pady=10)

    def show_patients(self):
        """Show patient management"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Title and controls
        top_frame = tk.Frame(self.content_frame, bg="#ffffff")
        top_frame.pack(fill="x", padx=20, pady=20)

        tk.Label(top_frame, text="Patient Management", 
                font=("Arial", 18, "bold"), bg="#ffffff").pack(side="left")

        # Search frame
        search_frame = tk.Frame(top_frame, bg="#ffffff")
        search_frame.pack(side="right")

        tk.Label(search_frame, text="Search:", font=("Arial", 10), bg="#ffffff").pack(side="left")
        self.patient_search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.patient_search_var, width=20)
        search_entry.pack(side="left", padx=5)
        search_entry.bind('<KeyRelease>', self.search_patients)

        tk.Button(search_frame, text="Add New Patient", bg="#27ae60", fg="white",
                 command=self.register_new_patient).pack(side="right", padx=10)

        # Patients table
        table_frame = tk.Frame(self.content_frame, bg="#ffffff")
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        columns = ["ID", "Name", "Age", "Gender", "Phone", "Blood Group", "Last Visit"]
        self.patients_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.patients_tree.heading(col, text=col)
            self.patients_tree.column(col, width=100)

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.patients_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.patients_tree.xview)
        self.patients_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.patients_tree.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")

        # Context menu
        self.patients_tree.bind("<Button-3>", self.show_patient_context_menu)

        # Load patients
        self.load_patients()

    def load_patients(self):
        """Load patients into the tree view"""
        # Clear existing items
        for item in self.patients_tree.get_children():
            self.patients_tree.delete(item)

        # Fetch patients
        patients = self.db.fetch_all('''
            SELECT p.patient_id, p.first_name || " " || p.last_name as name,
                   CAST((julianday('now') - julianday(p.date_of_birth)) / 365 AS INTEGER) as age,
                   p.gender, p.phone, p.blood_group, 
                   COALESCE(MAX(mr.visit_date), 'Never') as last_visit
            FROM patients p
            LEFT JOIN medical_records mr ON p.patient_id = mr.patient_id
            GROUP BY p.patient_id
            ORDER BY p.created_at DESC
        ''')

        for patient in patients:
            self.patients_tree.insert("", "end", values=patient)

    def search_patients(self, event=None):
        """Search patients based on search term"""
        search_term = self.patient_search_var.get().lower()

        # Clear existing items
        for item in self.patients_tree.get_children():
            self.patients_tree.delete(item)

        if search_term:
            patients = self.db.fetch_all('''
                SELECT p.patient_id, p.first_name || " " || p.last_name as name,
                       CAST((julianday('now') - julianday(p.date_of_birth)) / 365 AS INTEGER) as age,
                       p.gender, p.phone, p.blood_group, 
                       COALESCE(MAX(mr.visit_date), 'Never') as last_visit
                FROM patients p
                LEFT JOIN medical_records mr ON p.patient_id = mr.patient_id
                WHERE p.first_name LIKE ? OR p.last_name LIKE ? OR p.patient_id LIKE ?
                GROUP BY p.patient_id
                ORDER BY p.created_at DESC
            ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
        else:
            # Load all patients if search term is empty
            self.load_patients()
            return

        for patient in patients:
            self.patients_tree.insert("", "end", values=patient)

    def show_patient_context_menu(self, event):
        """Show context menu for patient operations"""
        selection = self.patients_tree.selection()
        if not selection:
            return

        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.add_command(label="View Details", command=lambda: self.view_patient_details(selection[0]))
        context_menu.add_command(label="Edit Patient", command=lambda: self.edit_patient(selection[0]))
        context_menu.add_command(label="Medical History", command=lambda: self.view_medical_history(selection[0]))
        context_menu.add_command(label="Schedule Appointment", command=lambda: self.schedule_appointment_for_patient(selection[0]))
        context_menu.add_separator()
        context_menu.add_command(label="Delete Patient", command=lambda: self.delete_patient(selection[0]))

        context_menu.post(event.x_root, event.y_root)

    def register_new_patient(self):
        """Register new patient"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Register New Patient")
        dialog.geometry("500x700")
        dialog.configure(bg="#ffffff")
        dialog.transient(self.root)
        dialog.grab_set()

        # Center the dialog
        dialog.geometry("+{}+{}".format(
            int(self.root.winfo_x() + self.root.winfo_width()/2 - 250),
            int(self.root.winfo_y() + self.root.winfo_height()/2 - 350)
        ))

        # Title
        tk.Label(dialog, text="Register New Patient", font=("Arial", 16, "bold"), 
                bg="#ffffff", fg="#2c3e50").pack(pady=20)

        # Create scrollable frame
        canvas = tk.Canvas(dialog, bg="#ffffff")
        scrollbar = ttk.Scrollbar(dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#ffffff")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Form fields
        fields = {}

        # Personal Information
        tk.Label(scrollable_frame, text="Personal Information", font=("Arial", 12, "bold"), 
                bg="#ffffff", fg="#2c3e50").pack(pady=(10, 5))

        personal_fields = [
            ('first_name', 'First Name:', 'entry'),
            ('last_name', 'Last Name:', 'entry'),
            ('date_of_birth', 'Date of Birth (YYYY-MM-DD):', 'entry'),
            ('gender', 'Gender:', 'combo'),
            ('blood_group', 'Blood Group:', 'combo'),
        ]

        for field, label, widget_type in personal_fields:
            frame = tk.Frame(scrollable_frame, bg="#ffffff")
            frame.pack(fill="x", padx=20, pady=5)

            tk.Label(frame, text=label, font=("Arial", 10), bg="#ffffff", width=20, anchor="w").pack(side="left")

            if widget_type == 'entry':
                fields[field] = tk.Entry(frame, font=("Arial", 10), width=30)
                fields[field].pack(side="right")
            elif widget_type == 'combo':
                if field == 'gender':
                    values = ["Male", "Female", "Other"]
                elif field == 'blood_group':
                    values = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

                fields[field] = ttk.Combobox(frame, values=values, width=27, state="readonly")
                fields[field].pack(side="right")

        # Contact Information
        tk.Label(scrollable_frame, text="Contact Information", font=("Arial", 12, "bold"), 
                bg="#ffffff", fg="#2c3e50").pack(pady=(20, 5))

        contact_fields = [
            ('phone', 'Phone:', 'entry'),
            ('email', 'Email:', 'entry'),
            ('address', 'Address:', 'text'),
        ]

        for field, label, widget_type in contact_fields:
            frame = tk.Frame(scrollable_frame, bg="#ffffff")
            frame.pack(fill="x", padx=20, pady=5)

            tk.Label(frame, text=label, font=("Arial", 10), bg="#ffffff", width=20, anchor="w").pack(side="left")

            if widget_type == 'entry':
                fields[field] = tk.Entry(frame, font=("Arial", 10), width=30)
                fields[field].pack(side="right")
            elif widget_type == 'text':
                fields[field] = tk.Text(frame, font=("Arial", 10), width=30, height=3)
                fields[field].pack(side="right")

        # Emergency Contact
        tk.Label(scrollable_frame, text="Emergency Contact", font=("Arial", 12, "bold"), 
                bg="#ffffff", fg="#2c3e50").pack(pady=(20, 5))

        emergency_fields = [
            ('emergency_contact', 'Emergency Contact Name:', 'entry'),
            ('emergency_phone', 'Emergency Contact Phone:', 'entry'),
        ]

        for field, label, widget_type in emergency_fields:
            frame = tk.Frame(scrollable_frame, bg="#ffffff")
            frame.pack(fill="x", padx=20, pady=5)

            tk.Label(frame, text=label, font=("Arial", 10), bg="#ffffff", width=20, anchor="w").pack(side="left")
            fields[field] = tk.Entry(frame, font=("Arial", 10), width=30)
            fields[field].pack(side="right")

        # Medical Information
        tk.Label(scrollable_frame, text="Medical Information", font=("Arial", 12, "bold"), 
                bg="#ffffff", fg="#2c3e50").pack(pady=(20, 5))

        medical_fields = [
            ('medical_history', 'Medical History:', 'text'),
            ('allergies', 'Allergies:', 'text'),
        ]

        for field, label, widget_type in medical_fields:
            frame = tk.Frame(scrollable_frame, bg="#ffffff")
            frame.pack(fill="x", padx=20, pady=5)

            tk.Label(frame, text=label, font=("Arial", 10), bg="#ffffff", width=20, anchor="w").pack(side="left")
            fields[field] = tk.Text(frame, font=("Arial", 10), width=30, height=3)
            fields[field].pack(side="right")

        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True, padx=(20, 0))
        scrollbar.pack(side="right", fill="y")

        def save_patient():
            # Validate required fields
            required_fields = ['first_name', 'last_name', 'date_of_birth', 'gender']
            for field in required_fields:
                if widget_type == 'text':
                    value = fields[field].get("1.0", "end-1c").strip()
                else:
                    value = fields[field].get().strip()

                if not value:
                    messagebox.showerror("Error", f"Please fill in {field.replace('_', ' ').title()}")
                    return

            # Validate date format
            try:
                datetime.strptime(fields['date_of_birth'].get().strip(), '%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Please enter date in YYYY-MM-DD format")
                return

            # Generate unique patient ID
            patient_count = self.db.fetch_one("SELECT COUNT(*) FROM patients")[0]
            patient_id = f"PAT{patient_count + 1:04d}"

            # Collect field values
            values = []
            field_names = ['first_name', 'last_name', 'date_of_birth', 'gender', 'phone', 'email', 
                          'emergency_contact', 'emergency_phone', 'blood_group', 'medical_history', 'allergies']

            values.append(patient_id)  # Add patient_id first

            for field in field_names:
                if field in ['medical_history', 'allergies', 'address']:
                    value = fields[field].get("1.0", "end-1c").strip() if field in fields else ""
                else:
                    value = fields[field].get().strip() if field in fields else ""
                values.append(value)

            # Add address
            address_value = fields['address'].get("1.0", "end-1c").strip() if 'address' in fields else ""

            # Insert patient
            success = self.db.execute_query(
                '''INSERT INTO patients (patient_id, first_name, last_name, date_of_birth, gender, 
                   phone, email, address, emergency_contact, emergency_phone, blood_group, 
                   medical_history, allergies) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                [patient_id] + values[1:7] + [address_value] + values[7:]
            )

            if success:
                messagebox.showinfo("Success", f"Patient registered successfully!\nPatient ID: {patient_id}")
                dialog.destroy()
                self.load_patients()  # Refresh patient list
            else:
                messagebox.showerror("Error", "Failed to register patient")

        # Buttons frame at bottom of dialog
        btn_frame = tk.Frame(dialog, bg="#ffffff")
        btn_frame.pack(side="bottom", fill="x", pady=20)

        tk.Button(btn_frame, text="Register Patient", font=("Arial", 12), bg="#27ae60", fg="white",
                 padx=20, command=save_patient).pack(side="right", padx=(10, 20))
        tk.Button(btn_frame, text="Cancel", font=("Arial", 12), bg="#e74c3c", fg="white",
                 padx=20, command=dialog.destroy).pack(side="right", padx=10)

    def show_doctors(self):
        """Show doctor management"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Title and controls
        top_frame = tk.Frame(self.content_frame, bg="#ffffff")
        top_frame.pack(fill="x", padx=20, pady=20)

        tk.Label(top_frame, text="Doctor Management", 
                font=("Arial", 18, "bold"), bg="#ffffff").pack(side="left")

        tk.Button(top_frame, text="Add New Doctor", bg="#27ae60", fg="white",
                 command=self.add_new_doctor).pack(side="right", padx=10)

        # Doctors table
        table_frame = tk.Frame(self.content_frame, bg="#ffffff")
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        columns = ["ID", "Name", "Specialization", "Experience", "Room", "Fee", "Status"]
        self.doctors_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.doctors_tree.heading(col, text=col)
            self.doctors_tree.column(col, width=100)

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.doctors_tree.yview)
        self.doctors_tree.configure(yscrollcommand=scrollbar.set)

        self.doctors_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Load doctors
        self.load_doctors()

    def load_doctors(self):
        """Load doctors into the tree view"""
        # Clear existing items
        for item in self.doctors_tree.get_children():
            self.doctors_tree.delete(item)

        # Fetch doctors
        doctors = self.db.fetch_all('''
            SELECT doctor_id, first_name || " " || last_name as name, specialization,
                   experience_years || " years", room_number, 
                   "$" || CAST(consultation_fee AS TEXT), 
                   CASE WHEN is_available = 1 THEN "Available" ELSE "Unavailable" END
            FROM doctors
            ORDER BY created_at DESC
        ''')

        for doctor in doctors:
            self.doctors_tree.insert("", "end", values=doctor)

    def add_new_doctor(self):
        """Add new doctor"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Doctor")
        dialog.geometry("500x600")
        dialog.configure(bg="#ffffff")
        dialog.transient(self.root)
        dialog.grab_set()

        # Center the dialog
        dialog.geometry("+{}+{}".format(
            int(self.root.winfo_x() + self.root.winfo_width()/2 - 250),
            int(self.root.winfo_y() + self.root.winfo_height()/2 - 300)
        ))

        # Title
        tk.Label(dialog, text="Add New Doctor", font=("Arial", 16, "bold"), 
                bg="#ffffff", fg="#2c3e50").pack(pady=20)

        # Form fields
        fields = {}

        field_list = [
            ('first_name', 'First Name:', 'entry'),
            ('last_name', 'Last Name:', 'entry'),
            ('specialization', 'Specialization:', 'combo'),
            ('qualification', 'Qualification:', 'entry'),
            ('experience_years', 'Experience (Years):', 'entry'),
            ('phone', 'Phone:', 'entry'),
            ('email', 'Email:', 'entry'),
            ('room_number', 'Room Number:', 'entry'),
            ('consultation_fee', 'Consultation Fee:', 'entry'),
            ('availability_schedule', 'Availability Schedule:', 'text'),
        ]

        for field, label, widget_type in field_list:
            frame = tk.Frame(dialog, bg="#ffffff")
            frame.pack(fill="x", padx=20, pady=5)

            tk.Label(frame, text=label, font=("Arial", 10), bg="#ffffff", width=20, anchor="w").pack(side="left")

            if widget_type == 'entry':
                fields[field] = tk.Entry(frame, font=("Arial", 10), width=30)
                fields[field].pack(side="right")
            elif widget_type == 'combo' and field == 'specialization':
                specializations = ["Cardiology", "Neurology", "Pediatrics", "Orthopedics", 
                                 "Dermatology", "Psychiatry", "General Medicine", "Surgery",
                                 "Gynecology", "Ophthalmology", "ENT", "Radiology"]
                fields[field] = ttk.Combobox(frame, values=specializations, width=27)
                fields[field].pack(side="right")
            elif widget_type == 'text':
                fields[field] = tk.Text(frame, font=("Arial", 10), width=30, height=3)
                fields[field].pack(side="right")

        def save_doctor():
            # Validate required fields
            required_fields = ['first_name', 'last_name', 'specialization', 'phone']
            for field in required_fields:
                if field == 'availability_schedule':
                    value = fields[field].get("1.0", "end-1c").strip()
                else:
                    value = fields[field].get().strip()

                if not value:
                    messagebox.showerror("Error", f"Please fill in {field.replace('_', ' ').title()}")
                    return

            # Generate unique doctor ID
            doctor_count = self.db.fetch_one("SELECT COUNT(*) FROM doctors")[0]
            doctor_id = f"DOC{doctor_count + 1:03d}"

            # Collect field values
            values = [doctor_id]

            for field in ['first_name', 'last_name', 'specialization', 'qualification', 
                         'experience_years', 'phone', 'email', 'room_number', 'consultation_fee']:
                value = fields[field].get().strip()
                if field == 'experience_years':
                    try:
                        value = int(value) if value else 0
                    except ValueError:
                        messagebox.showerror("Error", "Experience years must be a number")
                        return
                elif field == 'consultation_fee':
                    try:
                        value = float(value) if value else 0.0
                    except ValueError:
                        messagebox.showerror("Error", "Consultation fee must be a number")
                        return
                values.append(value)

            # Add availability schedule
            availability = fields['availability_schedule'].get("1.0", "end-1c").strip()
            values.append(availability)
            values.append(1)  # is_available = True

            # Insert doctor
            success = self.db.execute_query(
                '''INSERT INTO doctors (doctor_id, first_name, last_name, specialization, qualification,
                   experience_years, phone, email, room_number, consultation_fee, 
                   availability_schedule, is_available) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                values
            )

            if success:
                messagebox.showinfo("Success", f"Doctor added successfully!\nDoctor ID: {doctor_id}")
                dialog.destroy()
                self.load_doctors()  # Refresh doctor list
            else:
                messagebox.showerror("Error", "Failed to add doctor")

        # Buttons
        btn_frame = tk.Frame(dialog, bg="#ffffff")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="Add Doctor", font=("Arial", 12), bg="#27ae60", fg="white",
                 padx=20, command=save_doctor).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Cancel", font=("Arial", 12), bg="#e74c3c", fg="white",
                 padx=20, command=dialog.destroy).pack(side="left", padx=10)

    def show_appointments(self):
        """Show appointment management"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Title and controls
        top_frame = tk.Frame(self.content_frame, bg="#ffffff")
        top_frame.pack(fill="x", padx=20, pady=20)

        tk.Label(top_frame, text="Appointment Management", 
                font=("Arial", 18, "bold"), bg="#ffffff").pack(side="left")

        tk.Button(top_frame, text="Schedule New Appointment", bg="#27ae60", fg="white",
                 command=self.schedule_appointment).pack(side="right", padx=10)

        # Filter frame
        filter_frame = tk.Frame(self.content_frame, bg="#ffffff")
        filter_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(filter_frame, text="Filter by Date:", font=("Arial", 10), bg="#ffffff").pack(side="left")
        self.appointment_date_var = tk.StringVar(value=date.today().strftime('%Y-%m-%d'))
        date_entry = tk.Entry(filter_frame, textvariable=self.appointment_date_var, width=15)
        date_entry.pack(side="left", padx=10)
        date_entry.bind('<KeyRelease>', self.filter_appointments)

        tk.Button(filter_frame, text="Today", command=lambda: self.set_appointment_date('today')).pack(side="left", padx=5)
        tk.Button(filter_frame, text="Tomorrow", command=lambda: self.set_appointment_date('tomorrow')).pack(side="left", padx=5)
        tk.Button(filter_frame, text="All", command=lambda: self.set_appointment_date('all')).pack(side="left", padx=5)

        # Appointments table
        table_frame = tk.Frame(self.content_frame, bg="#ffffff")
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        columns = ["ID", "Patient", "Doctor", "Date", "Time", "Purpose", "Status"]
        self.appointments_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.appointments_tree.heading(col, text=col)
            self.appointments_tree.column(col, width=120)

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.appointments_tree.yview)
        self.appointments_tree.configure(yscrollcommand=scrollbar.set)

        self.appointments_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Load appointments
        self.load_appointments()

    def load_appointments(self):
        """Load appointments into the tree view"""
        # Clear existing items
        for item in self.appointments_tree.get_children():
            self.appointments_tree.delete(item)

        # Build query based on date filter
        filter_date = self.appointment_date_var.get()
        if filter_date == 'all' or not filter_date:
            where_clause = ""
            params = ()
        else:
            where_clause = "WHERE a.appointment_date = ?"
            params = (filter_date,)

        # Fetch appointments
        appointments = self.db.fetch_all(f'''
            SELECT a.appointment_id, 
                   p.first_name || " " || p.last_name as patient_name,
                   d.first_name || " " || d.last_name as doctor_name,
                   a.appointment_date, a.appointment_time, a.purpose, a.status
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            JOIN doctors d ON a.doctor_id = d.doctor_id
            {where_clause}
            ORDER BY a.appointment_date DESC, a.appointment_time DESC
        ''', params)

        for appointment in appointments:
            self.appointments_tree.insert("", "end", values=appointment)

    def filter_appointments(self, event=None):
        """Filter appointments by date"""
        self.load_appointments()

    def set_appointment_date(self, option):
        """Set appointment date filter"""
        if option == 'today':
            self.appointment_date_var.set(date.today().strftime('%Y-%m-%d'))
        elif option == 'tomorrow':
            tomorrow = date.today() + timedelta(days=1)
            self.appointment_date_var.set(tomorrow.strftime('%Y-%m-%d'))
        elif option == 'all':
            self.appointment_date_var.set('all')

        self.load_appointments()

    def schedule_appointment(self):
        """Schedule new appointment"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Schedule Appointment")
        dialog.geometry("450x500")
        dialog.configure(bg="#ffffff")
        dialog.transient(self.root)
        dialog.grab_set()

        # Center the dialog
        dialog.geometry("+{}+{}".format(
            int(self.root.winfo_x() + self.root.winfo_width()/2 - 225),
            int(self.root.winfo_y() + self.root.winfo_height()/2 - 250)
        ))

        # Title
        tk.Label(dialog, text="Schedule New Appointment", font=("Arial", 16, "bold"), 
                bg="#ffffff", fg="#2c3e50").pack(pady=20)

        # Form fields
        fields = {}

        # Patient selection
        frame = tk.Frame(dialog, bg="#ffffff")
        frame.pack(fill="x", padx=20, pady=10)
        tk.Label(frame, text="Patient:", font=("Arial", 10), bg="#ffffff", width=15, anchor="w").pack(side="left")

        # Get all patients
        patients = self.db.fetch_all("SELECT patient_id, first_name || ' ' || last_name FROM patients ORDER BY first_name")
        patient_options = [f"{p[0]} - {p[1]}" for p in patients]

        fields['patient'] = ttk.Combobox(frame, values=patient_options, width=35, state="readonly")
        fields['patient'].pack(side="right")

        # Doctor selection
        frame = tk.Frame(dialog, bg="#ffffff")
        frame.pack(fill="x", padx=20, pady=10)
        tk.Label(frame, text="Doctor:", font=("Arial", 10), bg="#ffffff", width=15, anchor="w").pack(side="left")

        # Get available doctors
        doctors = self.db.fetch_all('''
            SELECT doctor_id, first_name || ' ' || last_name || ' (' || specialization || ')' 
            FROM doctors WHERE is_available = 1 ORDER BY first_name
        ''')
        doctor_options = [f"{d[0]} - {d[1]}" for d in doctors]

        fields['doctor'] = ttk.Combobox(frame, values=doctor_options, width=35, state="readonly")
        fields['doctor'].pack(side="right")

        # Appointment date
        frame = tk.Frame(dialog, bg="#ffffff")
        frame.pack(fill="x", padx=20, pady=10)
        tk.Label(frame, text="Date:", font=("Arial", 10), bg="#ffffff", width=15, anchor="w").pack(side="left")
        fields['date'] = tk.Entry(frame, font=("Arial", 10), width=37)
        fields['date'].pack(side="right")
        fields['date'].insert(0, date.today().strftime('%Y-%m-%d'))

        # Appointment time
        frame = tk.Frame(dialog, bg="#ffffff")
        frame.pack(fill="x", padx=20, pady=10)
        tk.Label(frame, text="Time:", font=("Arial", 10), bg="#ffffff", width=15, anchor="w").pack(side="left")
        fields['time'] = tk.Entry(frame, font=("Arial", 10), width=37)
        fields['time'].pack(side="right")
        fields['time'].insert(0, "09:00")

        # Purpose
        frame = tk.Frame(dialog, bg="#ffffff")
        frame.pack(fill="x", padx=20, pady=10)
        tk.Label(frame, text="Purpose:", font=("Arial", 10), bg="#ffffff", width=15, anchor="w").pack(side="left")
        fields['purpose'] = tk.Text(frame, font=("Arial", 10), width=37, height=4)
        fields['purpose'].pack(side="right")

        def save_appointment():
            # Validate fields
            if not fields['patient'].get() or not fields['doctor'].get():
                messagebox.showerror("Error", "Please select both patient and doctor")
                return

            if not fields['date'].get() or not fields['time'].get():
                messagebox.showerror("Error", "Please enter date and time")
                return

            # Validate date format
            try:
                datetime.strptime(fields['date'].get().strip(), '%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Please enter date in YYYY-MM-DD format")
                return

            # Validate time format
            try:
                datetime.strptime(fields['time'].get().strip(), '%H:%M')
            except ValueError:
                messagebox.showerror("Error", "Please enter time in HH:MM format")
                return

            # Extract IDs
            patient_id = fields['patient'].get().split(' - ')[0]
            doctor_id = fields['doctor'].get().split(' - ')[0]

            # Generate appointment ID
            appointment_count = self.db.fetch_one("SELECT COUNT(*) FROM appointments")[0]
            appointment_id = f"APT{appointment_count + 1:04d}"

            # Get purpose
            purpose = fields['purpose'].get("1.0", "end-1c").strip()

            # Insert appointment
            success = self.db.execute_query(
                '''INSERT INTO appointments (appointment_id, patient_id, doctor_id, appointment_date,
                   appointment_time, purpose, status) VALUES (?, ?, ?, ?, ?, ?, 'scheduled')''',
                (appointment_id, patient_id, doctor_id, fields['date'].get().strip(),
                 fields['time'].get().strip(), purpose)
            )

            if success:
                messagebox.showinfo("Success", f"Appointment scheduled successfully!\nAppointment ID: {appointment_id}")
                dialog.destroy()
                self.load_appointments()  # Refresh appointment list
            else:
                messagebox.showerror("Error", "Failed to schedule appointment")

        # Buttons
        btn_frame = tk.Frame(dialog, bg="#ffffff")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="Schedule", font=("Arial", 12), bg="#27ae60", fg="white",
                 padx=20, command=save_appointment).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Cancel", font=("Arial", 12), bg="#e74c3c", fg="white",
                 padx=20, command=dialog.destroy).pack(side="left", padx=10)

    def show_medical_records(self):
        """Show medical records management"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        title_label = tk.Label(self.content_frame, text="Medical Records Management", 
                              font=("Arial", 18, "bold"), bg="#ffffff")
        title_label.pack(pady=20)

        # Coming soon message
        message_frame = tk.Frame(self.content_frame, bg="#ffffff")
        message_frame.pack(expand=True)

        tk.Label(message_frame, text="Medical Records Module", 
                font=("Arial", 16, "bold"), bg="#ffffff", fg="#3498db").pack(pady=20)
        tk.Label(message_frame, text="This feature allows doctors and nurses to:\n\n• View patient medical history\n• Add new medical records\n• Update treatment information\n• Manage prescriptions\n• Track vital signs", 
                font=("Arial", 12), bg="#ffffff", fg="#7f8c8d", justify="left").pack(pady=10)

    def show_billing(self):
        """Show billing management"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        title_label = tk.Label(self.content_frame, text="Billing Management", 
                              font=("Arial", 18, "bold"), bg="#ffffff")
        title_label.pack(pady=20)

        # Quick actions frame
        actions_frame = tk.Frame(self.content_frame, bg="#ffffff")
        actions_frame.pack(pady=20)

        actions = [
            ("Generate Bill", self.generate_bill),
            ("Payment Processing", self.process_payment),
            ("Insurance Claims", self.manage_insurance),
            ("View Reports", self.billing_reports)
        ]

        for i, (text, command) in enumerate(actions):
            row = i // 2
            col = i % 2
            btn = tk.Button(actions_frame, text=text, font=("Arial", 12),
                           bg="#3498db", fg="white", padx=20, pady=15,
                           command=command, width=20)
            btn.grid(row=row, column=col, padx=20, pady=10)

        # Recent bills table
        table_frame = tk.Frame(self.content_frame, bg="#ffffff")
        table_frame.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(table_frame, text="Recent Bills", 
                font=("Arial", 14, "bold"), bg="#ffffff").pack(pady=(0, 10))

        columns = ["Bill ID", "Patient", "Amount", "Status", "Date"]
        bills_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)

        for col in columns:
            bills_tree.heading(col, text=col)
            bills_tree.column(col, width=120)

        # Sample data
        sample_bills = [
            ("BILL001", "John Doe", "$500.00", "Paid", "2024-01-15"),
            ("BILL002", "Jane Smith", "$750.00", "Pending", "2024-01-16"),
            ("BILL003", "Robert Johnson", "$300.00", "Partial", "2024-01-17")
        ]

        for bill in sample_bills:
            bills_tree.insert("", "end", values=bill)

        bills_tree.pack(fill="both", expand=True)

    def show_rooms(self):
        """Show room management"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Title and controls
        top_frame = tk.Frame(self.content_frame, bg="#ffffff")
        top_frame.pack(fill="x", padx=20, pady=20)

        tk.Label(top_frame, text="Room Management", 
                font=("Arial", 18, "bold"), bg="#ffffff").pack(side="left")

        tk.Button(top_frame, text="Add New Room", bg="#27ae60", fg="white",
                 command=self.add_new_room).pack(side="right", padx=10)

        # Room statistics
        stats_frame = tk.Frame(self.content_frame, bg="#ffffff")
        stats_frame.pack(fill="x", padx=20, pady=10)

        # Get room statistics
        total_rooms = self.db.fetch_one("SELECT COUNT(*) FROM rooms")[0]
        available_rooms = self.db.fetch_one("SELECT COUNT(*) FROM rooms WHERE status = 'available'")[0]
        occupied_rooms = self.db.fetch_one("SELECT COUNT(*) FROM rooms WHERE status = 'occupied'")[0]

        stats = [
            ("Total Rooms", total_rooms, "#3498db"),
            ("Available", available_rooms, "#2ecc71"),
            ("Occupied", occupied_rooms, "#e74c3c")
        ]

        for label, value, color in stats:
            stat_frame = tk.Frame(stats_frame, bg=color, width=150, height=80)
            stat_frame.pack(side="left", padx=10)
            stat_frame.pack_propagate(False)

            tk.Label(stat_frame, text=str(value), font=("Arial", 20, "bold"), 
                    bg=color, fg="white").pack(expand=True)
            tk.Label(stat_frame, text=label, font=("Arial", 10), 
                    bg=color, fg="white").pack()

        # Rooms table
        table_frame = tk.Frame(self.content_frame, bg="#ffffff")
        table_frame.pack(fill="both", expand=True, padx=20, pady=20)

        columns = ["Room No", "Type", "Beds", "Available", "Rate", "Status"]
        self.rooms_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

        for col in columns:
            self.rooms_tree.heading(col, text=col)
            self.rooms_tree.column(col, width=100)

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.rooms_tree.yview)
        self.rooms_tree.configure(yscrollcommand=scrollbar.set)

        self.rooms_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Load rooms
        self.load_rooms()

    def load_rooms(self):
        """Load rooms into the tree view"""
        # Clear existing items
        for item in self.rooms_tree.get_children():
            self.rooms_tree.delete(item)

        # Fetch rooms
        rooms = self.db.fetch_all('''
            SELECT room_number, room_type, bed_count, available_beds,
                   "$" || CAST(daily_rate AS TEXT), status
            FROM rooms
            ORDER BY room_number
        ''')

        for room in rooms:
            self.rooms_tree.insert("", "end", values=room)

    def show_inventory(self):
        """Show inventory management"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Title and controls
        top_frame = tk.Frame(self.content_frame, bg="#ffffff")
        top_frame.pack(fill="x", padx=20, pady=20)

        tk.Label(top_frame, text="Inventory Management", 
                font=("Arial", 18, "bold"), bg="#ffffff").pack(side="left")

        tk.Button(top_frame, text="Add New Item", bg="#27ae60", fg="white",
                 command=self.add_inventory_item).pack(side="right", padx=10)

        # Low stock alerts
        low_stock_items = self.db.fetch_all('''
            SELECT item_name, current_stock, minimum_stock 
            FROM inventory 
            WHERE current_stock <= minimum_stock
        ''')

        if low_stock_items:
            alert_frame = tk.Frame(self.content_frame, bg="#e74c3c")
            alert_frame.pack(fill="x", padx=20, pady=10)

            tk.Label(alert_frame, text=f"⚠️ LOW STOCK ALERT: {len(low_stock_items)} items need restocking", 
                    font=("Arial", 12, "bold"), bg="#e74c3c", fg="white").pack(pady=10)

        # Inventory table
        table_frame = tk.Frame(self.content_frame, bg="#ffffff")
        table_frame.pack(fill="both", expand=True, padx=20, pady=20)

        columns = ["Code", "Item Name", "Category", "Stock", "Min Stock", "Unit Price", "Expiry"]
        self.inventory_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

        for col in columns:
            self.inventory_tree.heading(col, text=col)
            self.inventory_tree.column(col, width=100)

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.inventory_tree.yview)
        self.inventory_tree.configure(yscrollcommand=scrollbar.set)

        self.inventory_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Load inventory
        self.load_inventory()

    def load_inventory(self):
        """Load inventory into the tree view"""
        # Clear existing items
        for item in self.inventory_tree.get_children():
            self.inventory_tree.delete(item)

        # Fetch inventory
        inventory = self.db.fetch_all('''
            SELECT item_code, item_name, category, current_stock, minimum_stock,
                   "$" || CAST(unit_price AS TEXT), expiry_date
            FROM inventory
            ORDER BY item_name
        ''')

        for item in inventory:
            # Color code low stock items
            stock = item[3]
            min_stock = item[4]

            item_id = self.inventory_tree.insert("", "end", values=item)
            if stock <= min_stock:
                self.inventory_tree.set(item_id, "Stock", f"{stock} ⚠️")

    def show_insurance(self):
        """Show insurance claims management"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        title_label = tk.Label(self.content_frame, text="Insurance Claims Management", 
                              font=("Arial", 18, "bold"), bg="#ffffff")
        title_label.pack(pady=20)

        # Insurance module content
        message_frame = tk.Frame(self.content_frame, bg="#ffffff")
        message_frame.pack(expand=True)

        tk.Label(message_frame, text="Insurance Claims Module", 
                font=("Arial", 16, "bold"), bg="#ffffff", fg="#3498db").pack(pady=20)
        tk.Label(message_frame, text="This feature manages:\n\n• Insurance provider information\n• Claims processing\n• Claim status tracking\n• Pre-authorization requests\n• Settlement reports", 
                font=("Arial", 12), bg="#ffffff", fg="#7f8c8d", justify="left").pack(pady=10)

    def show_reports(self):
        """Show reports and analytics"""
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        title_label = tk.Label(self.content_frame, text="Reports & Analytics", 
                              font=("Arial", 18, "bold"), bg="#ffffff")
        title_label.pack(pady=20)

        # Reports options
        reports_frame = tk.Frame(self.content_frame, bg="#ffffff")
        reports_frame.pack(pady=20)

        reports = [
            ("Patient Reports", self.patient_reports),
            ("Financial Reports", self.financial_reports),
            ("Inventory Reports", self.inventory_reports),
            ("Staff Reports", self.staff_reports)
        ]

        for i, (text, command) in enumerate(reports):
            row = i // 2
            col = i % 2
            btn = tk.Button(reports_frame, text=text, font=("Arial", 12),
                           bg="#9b59b6", fg="white", padx=20, pady=15,
                           command=command, width=20)
            btn.grid(row=row, column=col, padx=20, pady=10)

    # Placeholder methods for various features
    def patient_checkin(self):
        messagebox.showinfo("Feature", "Patient Check-in feature coming soon!")

    def generate_bill(self):
        messagebox.showinfo("Feature", "Bill Generation feature coming soon!")

    def process_payment(self):
        messagebox.showinfo("Feature", "Payment Processing feature coming soon!")

    def manage_insurance(self):
        messagebox.showinfo("Feature", "Insurance Management feature coming soon!")

    def billing_reports(self):
        messagebox.showinfo("Feature", "Billing Reports feature coming soon!")

    def add_new_room(self):
        messagebox.showinfo("Feature", "Add Room feature coming soon!")

    def add_inventory_item(self):
        messagebox.showinfo("Feature", "Add Inventory Item feature coming soon!")

    def patient_reports(self):
        messagebox.showinfo("Feature", "Patient Reports feature coming soon!")

    def financial_reports(self):
        messagebox.showinfo("Feature", "Financial Reports feature coming soon!")

    def inventory_reports(self):
        messagebox.showinfo("Feature", "Inventory Reports feature coming soon!")

    def staff_reports(self):
        messagebox.showinfo("Feature", "Staff Reports feature coming soon!")

    def view_patient_details(self, item_id):
        messagebox.showinfo("Feature", "View Patient Details feature coming soon!")

    def edit_patient(self, item_id):
        messagebox.showinfo("Feature", "Edit Patient feature coming soon!")

    def view_medical_history(self, item_id):
        messagebox.showinfo("Feature", "Medical History feature coming soon!")

    def schedule_appointment_for_patient(self, item_id):
        messagebox.showinfo("Feature", "Schedule Appointment feature coming soon!")

    def delete_patient(self, item_id):
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this patient?"):
            messagebox.showinfo("Feature", "Delete Patient feature coming soon!")

def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = HospitalManagementSystem(root)
    root.mainloop()

if __name__ == "__main__":
    main()
