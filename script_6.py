# Add the dashboard and patient management methods

dashboard_code = """
    def show_dashboard_content(self):
        \"\"\"Show dashboard with statistics\"\"\"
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
        \"\"\"Show reception module\"\"\"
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
        \"\"\"Show patient management\"\"\"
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
        \"\"\"Load patients into the tree view\"\"\"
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
        \"\"\"Search patients based on search term\"\"\"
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
"""

# Append to the existing file
with open('hospital_management_system.py', 'a') as f:
    f.write(dashboard_code)

print("Added Part 4 (Dashboard and Patient Management)")
print("Additional characters:", len(dashboard_code))