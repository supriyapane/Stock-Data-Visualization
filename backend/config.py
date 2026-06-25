import os


DB_CONFIG = {
    "server":   os.getenv("DB_SERVER", "15.207.148.114"),          # or "localhost\\SQLEXPRESS"
    "database": os.getenv("DB_NAME", "PACT2C1080_New"),
    "username": os.getenv("DB_USER", "root_pre"),
    "password": os.getenv("DB_PASSWORD", "KX8vTQUJV@k@M7^Q"),
    "driver":   os.getenv("DB_DRIVER", "ODBC Driver 18 for SQL Server"),
    "port":     int(os.getenv("DB_PORT", 1433)),
}