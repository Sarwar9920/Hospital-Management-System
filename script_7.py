# Add patient registration and other key features

patient_features = """
    def show_patient_context_menu(self, event):
        \"\"\"Show context menu for patient operations\"\"\"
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
        \"\"\"Register new patient\"\"\"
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
                messagebox.showinfo("Success", f"Patient registered successfully!\\nPatient ID: {patient_id}")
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
"""

# Append to the existing file
with open('hospital_management_system.py', 'a') as f:
    f.write(patient_features)

print("Added Part 5 (Patient Registration and Context Menu)")
print("Additional characters:", len(patient_features))