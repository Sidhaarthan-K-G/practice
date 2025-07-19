import psycopg2
import psycopg2.extras

class Execute:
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
            return conn
        except psycopg2.Error as e:
            print("PostgreSQL Connection Error:", e)
            return None

    def table(self, query):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(query)
            self.conn.commit()
        except Exception as e:
            print("Execution Failed:", e)
        finally:
            if cur:
                cur.close()

    def login_table(self):
        try:
            self.table(
                """
                CREATE TABLE IF NOT EXISTS login_details(
                    login_id SERIAL PRIMARY KEY,
                    email VARCHAR(255) NOT NULL,
                    password VARCHAR(255) NOT NULL
                );
                """
            )
        except Exception as e:
            print("Table not created:", e)

    def pwd_reset(self):
        try:
            self.table(
                """
                CREATE TABLE IF NOT EXISTS password_resets (
                    reset_id SERIAL PRIMARY KEY,
                    email VARCHAR(255) NOT NULL UNIQUE,
                    password VARCHAR(255)
                );
                """
            )
        except Exception as e:
            print("Table not created:", e)

    def insert(self, query, data):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(query, data)
            self.conn.commit()
            print("Data inserted successfully:", data)
        except Exception as e:
            print("Execution Failed:", e)
            return []
        finally:
            if cur:
                cur.close()

    def login_values(self, data):
        try:
            self.insert(
                """
                INSERT INTO login_details (email, password)
                VALUES (%(email)s, %(password)s)
                """,
                data,
            )
        except Exception as e:
            print("Data not inserted:", e)
            return []

    def signup_table(self):
        try:
            self.table(
                """
                CREATE TABLE IF NOT EXISTS signup_details(
                    signup_id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) NOT NULL,
                    username VARCHAR(255),
                    password VARCHAR(255) NOT NULL
                );
                """
            )
        except Exception as e:
            print("Table not created:", e)

    def signup_values(self, data):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(
                """
                INSERT INTO signup_details (name, email, username, password)
                VALUES (%s, %s, %s, %s)
                """,
                (data["name"], data["email"], data["username"], data["password"]),
            )
            self.conn.commit()
        except Exception as e:
            print("Error in signup_values:", e)
        finally:
            if cur:
                cur.close()

    def insert_or_update_reset_email(self, email):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("SELECT reset_id FROM password_resets WHERE email = %s", (email,))
            exists = cur.fetchone()
            if exists:
                cur.execute("UPDATE password_resets SET password = %s WHERE email = %s", (email, email))
            else:
                cur.execute("INSERT INTO password_resets (email) VALUES (%s)", (email,))
            self.conn.commit()
        except Exception as e:
            print("Error in password reset:", e)
        finally:
            if cur:
                cur.close()

    def verify_login(self, email, password):
        cur = None
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
            cur.execute(
                "SELECT * FROM signup_details WHERE email = %s AND password = %s",
                (email, password),
            )
            user = cur.fetchone()
            return dict(user) if user else None
        except Exception as e:
            print("Login verification error:", e)
            return None
        finally:
            if cur:
                cur.close()

    def verify_email(self, email):
        cur = None
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
            cur.execute("SELECT * FROM signup_details WHERE email = %s", (email,))
            user = cur.fetchone()
            return dict(user) if user else None
        except Exception as e:
            print("Email verification error:", e)
            return None
        finally:
            if cur:
                cur.close()

    def verify_signup(self, username, email):
        cur = None
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
            cur.execute(
                """
                SELECT * FROM signup_details
                WHERE username = %s OR email = %s
                """,
                (username, email),
            )
            return [dict(row) for row in cur.fetchall()]
        except Exception as e:
            print("Not able to fetch data", e)
            return None
        finally:
            if cur:
                cur.close()

    def task_table(self):
        try:
            self.table(
                """
                CREATE TABLE IF NOT EXISTS tasks(
                    Task_id SERIAL PRIMARY KEY,
                    Task VARCHAR(255) NOT NULL,
                    Due_date VARCHAR(255) NOT NULL,
                    Priority VARCHAR(255) NOT NULL,
                    Status VARCHAR(255) DEFAULT 'Not Done',
                    email VARCHAR(255) NOT NULL
                );
                """
            )
        except Exception as e:
            print("Table not created", e)

    def insert_task(self, data):
        try:
            self.insert(
                """
                INSERT INTO tasks (Task, Due_date, Priority, Status, email)
                VALUES (%(task)s, %(date)s, %(priority)s, 'Not Done', %(email)s)
                """,
                data,
            )
        except Exception as e:
            print("Task not added:", e)
            return []

    def get_user_by_email(self, email):
        cur = None
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
            cur.execute(
                "SELECT username FROM signup_details WHERE email = %s", (email,)
            )
            user = cur.fetchone()
            return dict(user) if user else None
        except Exception as e:
            print("Error fetching user info:", e)
            return None
        finally:
            if cur:
                cur.close()

    def get_tasks(self, email):
        cur = None
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
            cur.execute(
                "SELECT * FROM tasks WHERE email = %s ORDER BY Status ASC", (email,)
            )
            tasks = cur.fetchall()
            return [dict(row) for row in tasks]
        except Exception as e:
            print("Error fetching tasks:", e)
            return []
        finally:
            if cur:
                cur.close()

    def update_tasks(self, task):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(
                "UPDATE tasks SET Status = %s WHERE Task = %s AND email = %s",
                (task["Status"], task["task"], task["email"]),
            )
            self.conn.commit()
        except Exception as e:
            print("Error updating the status:", e)
            return []

    def update_pwd(self, password, email):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(
                "UPDATE signup_details SET password = %s WHERE email = %s",
                (password, email)
            )
            cur.execute("SELECT reset_id FROM password_resets WHERE email = %s", (email,))
            exists = cur.fetchone()
            if exists:
                cur.execute(
                    "UPDATE password_resets SET password = %s WHERE email = %s",
                    (password, email)
                )
            else:
                cur.execute(
                    "INSERT INTO password_resets (email, password) VALUES (%s, %s)",
                    (email, password)
                )
            self.conn.commit()
        except Exception as e:
            print("❌ Error updating password:", e)
        finally:
            if cur:
                cur.close()

    def update_status_by_id(self, task_id, new_status):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(
                "UPDATE tasks SET Status = %s WHERE Task_id = %s", (new_status, task_id)
            )
            self.conn.commit()
            return True
        except Exception as e:
            print("Error updating task status by ID:", e)
            return False
        finally:
            if cur:
                cur.close()

    def delete_by_id(self, task_id):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("DELETE FROM tasks WHERE Task_id = %s", (task_id,))
            self.conn.commit()
            return cur.rowcount > 0
        except Exception as e:
            print("Error deleting row", e)
            return False
        finally:
            if cur:
                cur.close()
                
    def get_task_stats(self,email):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("select status,count(*) as count from tasks where email=%s group by status",(email,))
            rows = cur.fetchall()
            stats = {
                'Not Done':0,
                'In Progress':0,
                'Done':0,
                'Overdue':0
            }
            for status,count in rows:
                if status in stats:
                    stats[status]=count
                    
            return stats
        except Exception as e:
            print("❌ Error in get_task_stats:", e)
            return None
        finally:
            if cur:
                cur.close()
            

    def __del__(self):
        if self.conn:
            self.conn.close()