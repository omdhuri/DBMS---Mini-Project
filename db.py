import mysql.connector

def get_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="om1705",
        database="gym_db"
    )
    return conn
