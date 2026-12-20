# Continue adding the authentication and UI methods

ui_code = """
    def show_login(self):
        \"\"\"Display login window\"\"\"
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
        info_text = "Default Login:\\nUsername: admin\\nPassword: admin123"
        tk.Label(login_frame, text=info_text, font=("Arial", 9), 
                bg="#ffffff", fg="#95a5a6", justify="left").pack(pady=(20, 0))
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda event: self.authenticate_user())
        
        # Focus on username entry
        self.username_entry.focus()
    
    def authenticate_user(self):
        \"\"\"Authenticate user login\"\"\"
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
        \"\"\"Show dialog to add new user\"\"\"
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
                \"\"\"INSERT INTO users (username, password, role, full_name, email, phone) 
                   VALUES (?, ?, ?, ?, ?, ?)\"\"\",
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
        \"\"\"Display main dashboard\"\"\"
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
        \"\"\"Logout current user\"\"\"
        self.current_user = None
        self.user_role = None
        self.show_login()
"""

# Append to the existing file
with open('hospital_management_system.py', 'a') as f:
    f.write(ui_code)

print("Added Part 3 (Authentication and Main UI)")
print("Additional characters:", len(ui_code))