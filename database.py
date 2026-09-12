import sqlite3
import time
import json


class Database:

    def __init__(self):

        # Create in-memory SQLite database
        self.connection = sqlite3.connect(":memory:")

        self.cursor = self.connection.cursor()

        # Remember the latest value of each variable
        self.latest_values = {}

        self.create_table()

    # ==========================================
    # Create table
    # ==========================================

    def create_table(self):

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS variable_states (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                snapshot_number INTEGER,
                timestamp REAL,
                line_number INTEGER,
                variable_name TEXT,
                serialized_value TEXT
            )
        """)

        self.connection.commit()

    # ==========================================
    # Save variable
    # ==========================================

    def save_variable(
        self,
        snapshot_number,
        line_number,
        variable_name,
        value
    ):

        # Check previous value
        previous_value = self.latest_values.get(
            variable_name
        )

        # If value has not changed, don't save it
        if (
            variable_name in self.latest_values
            and previous_value == value
        ):

            print(
                f"[SKIP] {variable_name} "
                f"has not changed ({value})"
            )

            return False

        # Update latest value
        self.latest_values[variable_name] = value

        timestamp = time.time()

        serialized_value = json.dumps(
            value,
            default=str
        )

        self.cursor.execute("""
            INSERT INTO variable_states
            (
                snapshot_number,
                timestamp,
                line_number,
                variable_name,
                serialized_value
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            snapshot_number,
            timestamp,
            line_number,
            variable_name,
            serialized_value
        ))

        self.connection.commit()

        return True

    # ==========================================
    # Get all database records
    # ==========================================

    def get_all(self):

        self.cursor.execute("""
            SELECT
                id,
                snapshot_number,
                timestamp,
                line_number,
                variable_name,
                serialized_value
            FROM variable_states
            ORDER BY id
        """)

        return self.cursor.fetchall()

    # ==========================================
    # Reconstruct historical state
    # ==========================================

    def get_state_at_snapshot(self, snapshot_number):

        self.cursor.execute("""
            SELECT
                variable_name,
                serialized_value
            FROM variable_states
            WHERE snapshot_number <= ?
            ORDER BY id
        """, (snapshot_number,))

        rows = self.cursor.fetchall()

        state = {}

        for variable_name, serialized_value in rows:

            state[variable_name] = json.loads(
                serialized_value
            )

        return state

    # ==========================================
    # Close database
    # ==========================================

    def close(self):

        self.connection.close()


# ==============================================
# Test the database
# ==============================================

if __name__ == "__main__":

    database = Database()

    print("\n===== Delta Compression Test =====")

    database.save_variable(
        1,
        1,
        "x",
        10
    )

    database.save_variable(
        2,
        2,
        "x",
        10
    )

    database.save_variable(
        3,
        3,
        "x",
        10
    )

    database.save_variable(
        4,
        4,
        "x",
        20
    )

    database.save_variable(
        5,
        5,
        "x",
        20
    )

    print("\n===== SQLite Timeline =====")

    rows = database.get_all()

    for row in rows:
        print(row)

    print("\n===== State At Snapshot 4 =====")

    state = database.get_state_at_snapshot(4)

    for name, value in state.items():

        print(
            f"{name} = {value}"
        )

    database.close()