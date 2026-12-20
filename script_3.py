# Let's create the Hospital Management System files properly
# I'll create each part separately

# First, create the main structure file
main_code = """\"\"\"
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
\"\"\"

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
"""

# Save the first part
with open('hospital_management_system.py', 'w') as f:
    f.write(main_code)

print("Created hospital_management_system.py - Part 1 (Database Manager)")
print("File size:", len(main_code), "characters")