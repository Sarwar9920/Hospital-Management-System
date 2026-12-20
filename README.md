# Hospital Management System

A comprehensive desktop application for hospital management built with Python, Tkinter, and SQLite.

## Features

### User Management
- **Multi-role authentication system** (Admin, Doctor, Nurse, Receptionist)
- **Secure login** with password hashing
- **Role-based access control** for different functionalities

### Patient Management
- **Patient registration** with comprehensive information
- **Patient search and filtering**
- **Medical history tracking**
- **Emergency contact management**

### Doctor Management
- **Doctor profiles** with specializations
- **Availability scheduling**
- **Experience and qualification tracking**
- **Room assignments**

### Appointment System
- **Schedule appointments** between patients and doctors
- **Date and time management**
- **Appointment status tracking** (scheduled, completed, cancelled)
- **Purpose and notes management**

### Room Management
- **Room inventory** with different types (ICU, General Ward, Private Room, etc.)
- **Bed availability tracking**
- **Daily rate management**
- **Equipment listings**

### Billing & Insurance
- **Bill generation** and management
- **Payment tracking** (pending, partial, paid)
- **Insurance claims processing**
- **Payment method tracking**

### Inventory Management
- **Medical supplies tracking**
- **Stock level monitoring**
- **Low stock alerts**
- **Supplier information**
- **Expiry date tracking**

### Medical Records
- **Patient visit records**
- **Diagnosis and treatment tracking**
- **Prescription management**
- **Vital signs recording**
- **Follow-up scheduling**

### Reports & Analytics
- **Dashboard with statistics**
- **Patient reports**
- **Financial reports**
- **Inventory reports**
- **Staff reports**

## Requirements

- **Python 3.7 or higher**
- **tkinter** (usually comes with Python)
- **sqlite3** (built-in with Python)
- **hashlib** (built-in with Python)

## Installation

1. **Download the project files**
2. **Ensure Python 3.7+ is installed** on your system
3. **Run the application**:
   ```bash
   python hospital_management_system.py
   ```

## Usage

### First Time Setup
1. **Run the application**
2. **Use the default admin login**:
   - Username: `admin`
   - Password: `admin123`
3. **Add new users** as needed through the "Add New User" button

### Navigation
- **Dashboard**: Overview of hospital statistics
- **Reception**: Quick access to common tasks
- **Patients**: Manage patient information
- **Doctors**: Manage doctor profiles
- **Appointments**: Schedule and manage appointments
- **Rooms**: Track room availability
- **Billing**: Manage bills and payments
- **Medical Records**: Track patient visits and treatments
- **Inventory**: Manage medical supplies
- **Insurance**: Process insurance claims
- **Reports**: Generate various reports

### Database
- The application uses **SQLite database** (`hospital_management.db`)
- **Sample data** is automatically created on first run
- **Database tables** are created automatically

## File Structure

```
hospital_management_system.py    # Main application file
hospital_management.db          # SQLite database (created automatically)
README.md                       # This file
```

## Default Users

The system creates a default admin user:
- **Username**: admin
- **Password**: admin123

## Customization

### Adding New Features
The application is modular and can be extended with additional features:
- Add new database tables in `setup_database()` method
- Create new UI modules following the existing pattern
- Add new user roles by modifying the role constraints

### Database Migration
To use **MySQL instead of SQLite**:
1. Install PyMySQL: `pip install pymysql`
2. Modify the `DatabaseManager` class to use MySQL connection
3. Update database configuration in the `DB_CONFIG` dictionary

### Styling
- Modify colors and fonts in the UI methods
- Add custom themes by updating the color schemes
- Use ttk.Style() for more advanced theming

## Security Features

- **Password hashing** using SHA-256
- **Role-based access control**
- **Database parameterized queries** to prevent SQL injection
- **User session management**

## Database Schema

### Main Tables
- **users**: System users with roles
- **patients**: Patient information and medical details
- **doctors**: Doctor profiles and specializations
- **appointments**: Appointment scheduling
- **medical_records**: Patient visit records
- **billing**: Financial transactions
- **rooms**: Hospital room management
- **inventory**: Medical supplies tracking

## Troubleshooting

### Common Issues
1. **Database connection errors**: Ensure write permissions in the application directory
2. **Module import errors**: Make sure Python environment is properly set up
3. **Display issues**: Check screen resolution and DPI settings

### Performance
- The application is optimized for small to medium-sized hospitals
- For large datasets, consider upgrading to PostgreSQL or MySQL
- Regular database maintenance is recommended

## Future Enhancements

- **Web-based interface** using Flask/Django
- **Barcode scanning** for inventory management
- **Email notifications** for appointments
- **PDF report generation**
- **Data backup and restore** functionality
- **Multi-language support**
- **Mobile app integration**

## Support

For technical support or feature requests, please refer to the documentation or contact the system administrator.

## License

This project is provided as-is for educational and commercial use. Please ensure compliance with local healthcare data regulations.
