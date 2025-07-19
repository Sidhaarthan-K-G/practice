import psycopg2
import traceback


class Execute:
    def __init__(self):
        self.conn = None
        self.db_config = {
            "host": "localhost",
            "database": "Zentask",
            "user": "postgres",
            "password": "Cyber@Titan22",
        }
        self.connect()

    def connect(self):
        try:
            if self.conn is None:
                import psycopg2.extras

                self.conn = psycopg2.connect(**self.db_config)
        except Exception:
            traceback.print_exc()
            self.conn = None

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None

    def table(self, query):
        try:
            self.connect()
            cur = self.conn.cursor()
            cur.execute(query)
            self.conn.commit()
            cur.close()
        except Exception:
            traceback.print_exc()

    def login_table(self):
        self.table(
            """
            CREATE TABLE IF NOT EXISTS login_details (
                login_id SERIAL PRIMARY KEY,
                email VARCHAR(255) NOT NULL,
                password VARCHAR(255) NOT NULL
            );
            """
        )

    def signup_table(self):
        self.table(
            """
            CREATE TABLE IF NOT EXISTS signup_details (
                signup_id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL,
                username VARCHAR(255),
                password VARCHAR(255) NOT NULL
            );
            """
        )

    def task_table(self):
        self.table(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                task_id SERIAL PRIMARY KEY,
                task VARCHAR(255) NOT NULL,
                due_date VARCHAR(255) NOT NULL,
                priority VARCHAR(255) NOT NULL,
                status VARCHAR(255) DEFAULT 'Not Done',
                email VARCHAR(255) NOT NULL
            );
            """
        )

    def insert(self, query, data):
        try:
            self.connect()
            cur = self.conn.cursor()
            cur.execute(query, data)
            self.conn.commit()
            cur.close()
        except Exception:
            traceback.print_exc()

    def login_values(self, data):
        self.insert(
            """
            INSERT INTO login_details (email, password)
            VALUES (%s, %s)
            """,
            (data["email"], data["password"]),
        )

    def signup_values(self, data):
        self.insert(
            """
            INSERT INTO signup_details (name, email, username, password)
            VALUES (%s, %s, %s, %s)
            """,
            (data["name"], data["email"], data["username"], data["password"]),
        )

    def verify_login(self, email, password):
        try:
            self.connect()
            import psycopg2.extras

            cur = self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute(
                """
                SELECT * FROM signup_details
                WHERE email = %s AND password = %s
                """,
                (email, password),
            )
            user = cur.fetchone()
            cur.close()
            return user
        except Exception:
            traceback.print_exc()
            return None

    def verify_email(self, email):
        try:
            self.connect()
            import psycopg2.extras

            cur = self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute(
                """
                SELECT * FROM signup_details
                WHERE email = %s
                """,
                (email,),
            )
            user = cur.fetchone()
            cur.close()
            return user
        except Exception:
            traceback.print_exc()
            return None

    def verify_signup(self, username, email):
        try:
            self.connect()
            import psycopg2.extras

            cur = self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute(
                """
                SELECT * FROM signup_details
                WHERE username = %s OR email = %s
                """,
                (username, email),
            )
            users = cur.fetchall()
            cur.close()
            return users
        except Exception:
            traceback.print_exc()
            return []

    def insert_task(self, data):
        self.insert(
            """
            INSERT INTO tasks (task, due_date, priority, status, email)
            VALUES (%s, %s, %s, 'Not Done', %s)
            """,
            (data["task"], data["date"], data["priority"], data["email"]),
        )

    def get_user_by_email(self, email):
        try:
            self.connect()
            cur = self.conn.cursor()
            cur.execute(
                """
                SELECT username FROM signup_details
                WHERE email = %s
                """,
                (email,),
            )
            user = cur.fetchone()
            cur.close()
            return user
        except Exception:
            traceback.print_exc()
            return None

    def get_tasks(self, email):
        try:
            self.connect()
            cur = self.conn.cursor()
            cur.execute(
                """
                SELECT * FROM tasks
                WHERE email = %s
                ORDER BY status ASC
                """,
                (email,),
            )
            tasks = cur.fetchall()
            cur.close()
            return tasks
        except Exception:
            traceback.print_exc()
            return []

    def update_tasks(self, task):
        try:
            self.connect()
            cur = self.conn.cursor()
            cur.execute(
                """
                UPDATE tasks
                SET status = %s
                WHERE task = %s AND email = %s
                """,
                (task["Status"], task["task"], task["email"]),
            )
            self.conn.commit()
            cur.close()
        except Exception:
            traceback.print_exc()

    def update_status_by_id(self, task_id, new_status):
        try:
            self.connect()
            cur = self.conn.cursor()
            cur.execute(
                """
                UPDATE tasks
                SET status = %s
                WHERE task_id = %s
                """,
                (new_status, task_id),
            )
            self.conn.commit()
            cur.close()
            return True
        except Exception:
            traceback.print_exc()
            return False

    def update_pwd(self, password, email):
        try:
            self.connect()
            cur = self.conn.cursor()
            cur.execute(
                """
                UPDATE signup_details
                SET password = %s
                WHERE email = %s
                """,
                (password, email),
            )
            self.conn.commit()
            cur.close()
        except Exception:
            traceback.print_exc()

    def delete_by_id(self, task_id):
        try:
            self.connect()
            cur = self.conn.cursor()
            cur.execute(
                """
                DELETE FROM tasks
                WHERE task_id = %s
                """,
                (task_id,),
            )
            self.conn.commit()
            deleted = cur.rowcount > 0
            cur.close()
            return deleted
        except Exception:
            traceback.print_exc()
            return False
