import psycopg2
import psycopg2.extras
from flask import jsonify
import traceback

class Admin:
    def __init__(self):
        self.conn = self.connect()

    def connect(self):
        try:
            conn = psycopg2.connect(
                host="localhost",
                dbname="Zentask",
                user="postgres",
                password="Cyber@Titan22",
            )
            conn.autocommit = True
            return conn
        except psycopg2.Error as e:
            print("Database Connection error:", e)

    def table(self, query):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(query)
        except Exception as e:
            print("Execution Failed:", e)
        finally:
            if cur:
                cur.close()

    def admin_table(self):
        try:
            self.table(
                """
                CREATE TABLE IF NOT EXISTS admin_login(
                    admin_id SERIAL PRIMARY KEY,
                    email VARCHAR(255) NOT NULL,
                    password VARCHAR(255) NOT NULL
                )
                """
            )
        except Exception as e:
            print("table not created:", e)

    def verify_admin(self, email, password):
        cur = None
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute(
                "SELECT * FROM admin_login WHERE email=%s AND password=%s",
                (email, password),
            )
            user = cur.fetchone()
            return user
        except Exception as e:
            print("Admin verification error:", e)

    def get_user_by_email(self, email):
        cur = None
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute(
                "SELECT username FROM signup_details WHERE email = %s", (email,)
            )
            return cur.fetchone()
        except Exception as e:
            print("Error fetching user info:", e)
            return None
        finally:
            if cur:
                cur.close()

    def signup_table(self):
        cur = None
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT * FROM signup_details ORDER BY signup_id DESC")
            return cur.fetchall()
        except Exception as e:
            print("Error loading signup table:", e)
            return []
        
    def login_table(self):
        cur = None
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT * FROM login_details ORDER BY login_id DESC")
            return cur.fetchall()
        except Exception as e:
            print("Error loading login table:", e)
            return []

    def delete_by_id(self, signup_id):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("DELETE FROM signup_details WHERE signup_id = %s", (signup_id,))
            return cur.rowcount > 0
        except Exception as e:
            print("Error deleting row", e)
            return False
        
    def get_password_reset_history(self):
        cur = None
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT email, password FROM password_resets ORDER BY reset_id DESC")
            return cur.fetchall()
        except Exception as e:
            print("Error fetching password reset history:", e)
            return []
        finally:
            if cur:
                cur.close()

    def __del__(self):
        if self.conn:
            self.conn.close()
