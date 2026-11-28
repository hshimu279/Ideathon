
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "foodsaver.db"


# =========================================
# DATABASE CONNECTION
# =========================================

def get_connection():

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    # Enable foreign key checking
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# =========================================
# INITIALIZE DATABASE
# =========================================

def initialize_database():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        # =====================================
        # USERS TABLE
        # =====================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (

                user_id INTEGER PRIMARY KEY AUTOINCREMENT,

                name TEXT NOT NULL,

                email TEXT NOT NULL UNIQUE,

                password_hash TEXT NOT NULL,

                role TEXT NOT NULL
                    CHECK(role IN ('customer', 'restaurant', 'admin')),

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # =====================================
        # RESTAURANTS TABLE
        # =====================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS restaurants (

                restaurant_id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER NOT NULL UNIQUE,

                restaurant_name TEXT NOT NULL,

                address TEXT NOT NULL,

                phone TEXT,

                FOREIGN KEY(user_id)
                    REFERENCES users(user_id)
                    ON DELETE RESTRICT
            )
        """)

        # =====================================
        # FOOD ITEMS TABLE
        # =====================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS food_items (

                food_id INTEGER PRIMARY KEY AUTOINCREMENT,

                restaurant_id INTEGER NOT NULL,

                food_name TEXT NOT NULL,

                description TEXT,

                category TEXT,

                original_price REAL NOT NULL,

                discounted_price REAL NOT NULL,

                available_quantity INTEGER NOT NULL,

                prepared_at TEXT,

                consume_by TEXT,

                safety_verified INTEGER DEFAULT 0,

                is_available INTEGER DEFAULT 1,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(restaurant_id)
                    REFERENCES restaurants(restaurant_id)
                    ON DELETE RESTRICT
            )
        """)

        # =====================================
        # SAFE MIGRATION FOR OLD DATABASES
        # =====================================

        cursor.execute("PRAGMA table_info(food_items)")

        existing_columns = [
            row["name"] for row in cursor.fetchall()
        ]

        if "created_at" not in existing_columns:

            cursor.execute("""
                ALTER TABLE food_items
                ADD COLUMN created_at TIMESTAMP
            """)

            cursor.execute("""
                UPDATE food_items
                SET created_at = CURRENT_TIMESTAMP
                WHERE created_at IS NULL
            """)

        # =====================================
        # ORDERS TABLE
        # =====================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (

                order_id INTEGER PRIMARY KEY AUTOINCREMENT,

                customer_id INTEGER NOT NULL,

                total_amount REAL NOT NULL,

                order_status TEXT DEFAULT 'Pending',

                delivery_type TEXT DEFAULT 'Pickup',

                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(customer_id)
                    REFERENCES users(user_id)
                    ON DELETE RESTRICT
            )
        """)

        # =====================================
        # ORDER ITEMS TABLE
        # =====================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS order_items (

                order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,

                order_id INTEGER NOT NULL,

                food_id INTEGER NOT NULL,

                quantity INTEGER NOT NULL,

                item_price REAL NOT NULL,

                FOREIGN KEY(order_id)
                    REFERENCES orders(order_id)
                    ON DELETE RESTRICT,

                FOREIGN KEY(food_id)
                    REFERENCES food_items(food_id)
                    ON DELETE RESTRICT
            )
        """)

        # =====================================
        # DATABASE INDEXES
        # =====================================

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_food_restaurant
            ON food_items(restaurant_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_order_customer
            ON orders(customer_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_order_items_food
            ON order_items(food_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_order_items_order
            ON order_items(order_id)
        """)

        connection.commit()

        print("FoodSaver database initialized successfully!")

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()
