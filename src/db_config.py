import mysql.connector
from mysql.connector import Error

def create_connection():
    """Create a database connection to MySQL database."""
    connection = None
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',                    # Change to your MySQL username
            password='Madara.2211',                    # Change to your MySQL password
            database='finsmart_advisor'
        )
        print("✅ Connected to MySQL database successfully!")
        return connection
    except Error as e:
        print(f"❌ MySQL connection failed: {e}")
        print("ERROR: Could not connect to MySQL database!")
        print("Please check:")
        print("1. MySQL is running")
        print("2. Database 'finsmart_advisor' exists")
        print("3. Credentials in db_config.py are correct")
        print("4. See MYSQL_SETUP_GUIDE.md for setup instructions")
        raise Exception(f"MySQL connection failed: {e}")

def close_connection(connection):
    """Close the database connection."""
    if connection:
        connection.close()
        print("Connection to MySQL DB closed")
