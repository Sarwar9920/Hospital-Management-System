# Create a comprehensive Hospital Management System in Python with Tkinter and MySQL
# This will be a complete standalone desktop application

# First, let's create the main application file
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import pymysql
import hashlib
from datetime import datetime, date
import re

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'admin',  # Change this to your MySQL password
    'database': 'hospital_management_system',
    'charset': 'utf8mb4'
}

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

class HospitalManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Hospital Management System")
        self.root.geometry("1200x800")
        self.root.configure(bg="#f0f0f0")
        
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
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
                    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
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
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
                    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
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
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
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
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
                "INSERT INTO users (username, password, role, full_name, email) VALUES (%s, %s, %s, %s, %s)",
                ('admin', admin_password, 'admin', 'System Administrator', 'admin@hospital.com')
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
        
        # Login form
        tk.Label(login_frame, text="Username:", font=("Arial", 12), bg="#ffffff").pack(pady=(10, 5))
        self.username_entry = tk.Entry(login_frame, font=("Arial", 12), width=25)
        self.username_entry.pack(pady=(0, 10))
        
        tk.Label(login_frame, text="Password:", font=("Arial", 12), bg="#ffffff").pack(pady=(10, 5))
        self.password_entry = tk.Entry(login_frame, font=("Arial", 12), width=25, show="*")
        self.password_entry.pack(pady=(0, 20))
        
        # Login button
        login_btn = tk.Button(login_frame, text="Login", font=("Arial", 14, "bold"),
                             bg="#3498db", fg="white", padx=20, pady=10,
                             command=self.authenticate_user)
        login_btn.pack(pady=10)
        
        # Add user button (for admin to add new users)
        add_user_btn = tk.Button(login_frame, text="Add New User", font=("Arial", 10),
                                bg="#95a5a6", fg="white", command=self.show_add_user_dialog)
        add_user_btn.pack(pady=5)
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda event: self.authenticate_user())
    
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
            "SELECT id, username, role, full_name FROM users WHERE username = %s AND password = %s",
            (username, password_hash)
        )
        
        if user:
            self.current_user = {
                'id': user[0],
                'username': user[1],
                'role': user[2],
                'full_name': user[3]
            }
            self.show_main_dashboard()
        else:
            messagebox.showerror("Error", "Invalid username or password")
    
    def show_add_user_dialog(self):
        """Show dialog to add new user"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New User")
        dialog.geometry("400x500")
        dialog.configure(bg="#ffffff")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.geometry("+{}+{}".format(
            int(self.root.winfo_x() + self.root.winfo_width()/2 - 200),
            int(self.root.winfo_y() + self.root.winfo_height()/2 - 250)
        ))
        
        # Title
        tk.Label(dialog, text="Add New User", font=("Arial", 16, "bold"), 
                bg="#ffffff", fg="#2c3e50").pack(pady=20)
        
        # Form fields
        fields = {}
        
        for field, label in [
            ('full_name', 'Full Name:'),
            ('username', 'Username:'),
            ('password', 'Password:'),
            ('email', 'Email:'),
            ('phone', 'Phone:')
        ]:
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
                "SELECT id FROM users WHERE username = %s", (fields['username'].get().strip(),)
            )
            if existing_user:
                messagebox.showerror("Error", "Username already exists")
                return
            
            # Hash password
            password_hash = hashlib.sha256(fields['password'].get().strip().encode()).hexdigest()
            
            # Insert new user
            success = self.db.execute_query(
                """INSERT INTO users (username, password, role, full_name, email, phone) 
                   VALUES (%s, %s, %s, %s, %s, %s)""",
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
        
        # Navigation buttons
        nav_buttons = [
            ("Reception", self.show_reception),
            ("Patients", self.show_patients),
            ("Doctors", self.show_doctors),
            ("Appointments", self.show_appointments),
            ("Medical Records", self.show_medical_records),
            ("Billing", self.show_billing),
            ("Rooms", self.show_rooms),
            ("Inventory", self.show_inventory),
            ("Reports", self.show_reports),
            ("Logout", self.logout)
        ]
        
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

print("Hospital Management System base structure created successfully!")
print("This includes:")
print("- Database setup with all required tables")
print("- User authentication system")
print("- Main application framework")
print("- Navigation structure")
print("")
print("Next, we'll continue with the specific modules...")