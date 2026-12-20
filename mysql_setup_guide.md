# MySQL Configuration for Hospital Management System

## Setup Instructions

1. Install MySQL Server on your system
2. Install PyMySQL: `pip install pymysql`
3. Create database and user:

```sql
CREATE DATABASE hospital_management_system;
CREATE USER 'hospital_user'@'localhost' IDENTIFIED BY 'secure_password';
GRANT ALL PRIVILEGES ON hospital_management_system.* TO 'hospital_user'@'localhost';
FLUSH PRIVILEGES;
```

4. Update the database configuration in hospital_management_system.py:

```python
# Replace the DatabaseManager class with this MySQL version
import pymysql

DB_CONFIG = {
    'host': 'localhost',
    'user': 'hospital_user',
    'password': 'secure_password',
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

    # ... rest of the methods remain the same
```

## MySQL vs SQLite Differences

- **Performance**: MySQL better for concurrent users
- **Security**: MySQL has better user authentication
- **Scalability**: MySQL supports larger datasets
- **Backup**: MySQL has built-in backup tools
- **Network**: MySQL supports remote connections

## Production Recommendations

- Use environment variables for credentials
- Enable SSL connections
- Set up regular automated backups
- Monitor database performance
- Implement connection pooling for high traffic
