# Add the remaining core features including doctors, appointments, billing, etc.

remaining_features = """
    def show_doctors(self):
        \"\"\"Show doctor management\"\"\"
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
        \"\"\"Load doctors into the tree view\"\"\"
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
        \"\"\"Add new doctor\"\"\"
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
                messagebox.showinfo("Success", f"Doctor added successfully!\\nDoctor ID: {doctor_id}")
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
        \"\"\"Show appointment management\"\"\"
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
        \"\"\"Load appointments into the tree view\"\"\"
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
        \"\"\"Filter appointments by date\"\"\"
        self.load_appointments()
    
    def set_appointment_date(self, option):
        \"\"\"Set appointment date filter\"\"\"
        if option == 'today':
            self.appointment_date_var.set(date.today().strftime('%Y-%m-%d'))
        elif option == 'tomorrow':
            tomorrow = date.today() + timedelta(days=1)
            self.appointment_date_var.set(tomorrow.strftime('%Y-%m-%d'))
        elif option == 'all':
            self.appointment_date_var.set('all')
        
        self.load_appointments()
    
    def schedule_appointment(self):
        \"\"\"Schedule new appointment\"\"\"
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
                messagebox.showinfo("Success", f"Appointment scheduled successfully!\\nAppointment ID: {appointment_id}")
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
"""

# Append to the existing file
with open('hospital_management_system.py', 'a') as f:
    f.write(remaining_features)

print("Added Part 6 (Doctors and Appointments Management)")
print("Additional characters:", len(remaining_features))