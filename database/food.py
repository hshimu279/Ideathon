from datetime import datetime
from database.database import get_connection


def add_food(restaurant_id, food_name, description, category,
             original_price, discounted_price, quantity,
             prepared_at, consume_by, safety_verified, image_path=None):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO food_items (
                restaurant_id, food_name, description, category,
                original_price, discounted_price, available_quantity,
                prepared_at, consume_by, safety_verified, is_available,
                image_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
        """, (
            restaurant_id, food_name.strip(), description.strip(), category,
            original_price, discounted_price, quantity,
            prepared_at, consume_by, 1 if safety_verified else 0,
            image_path
        ))
        connection.commit()
        return True, "Food item added successfully!"
    except Exception as error:
        connection.rollback()
        return False, str(error)
    finally:
        connection.close()


def get_restaurant_foods(restaurant_id):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        now = datetime.now().isoformat(timespec="seconds")
        cursor.execute("""
            UPDATE food_items SET is_available = 0
            WHERE restaurant_id = ? AND consume_by <= ?
        """, (restaurant_id, now))
        connection.commit()
        cursor.execute("""
            SELECT * FROM food_items
            WHERE restaurant_id = ? ORDER BY food_id DESC
        """, (restaurant_id,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def update_food_availability(food_id, restaurant_id, available):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE food_items SET is_available = ?
            WHERE food_id = ? AND restaurant_id = ?
        """, (1 if available else 0, food_id, restaurant_id))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()


def delete_food(food_id, restaurant_id):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            DELETE FROM food_items
            WHERE food_id = ? AND restaurant_id = ?
        """, (food_id, restaurant_id))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()


def get_marketplace_foods(search="", category="All"):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        now = datetime.now().isoformat(timespec="seconds")
        query = """
            SELECT f.food_id, f.food_name, f.description, f.category,
                   f.original_price, f.discounted_price,
                   f.available_quantity, f.consume_by, f.image_path,
                   r.restaurant_name, r.address
            FROM food_items f
            JOIN restaurants r ON f.restaurant_id = r.restaurant_id
            WHERE f.is_available = 1
              AND f.safety_verified = 1
              AND f.available_quantity > 0
              AND f.consume_by > ?
        """
        parameters = [now]
        if search.strip():
            query += " AND f.food_name LIKE ?"
            parameters.append("%" + search.strip() + "%")
        if category != "All":
            query += " AND f.category = ?"
            parameters.append(category)
        query += " ORDER BY f.created_at DESC"
        cursor.execute(query, parameters)
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def place_orders(customer_id, cart):
    """Create one order per restaurant and reserve stock in one transaction."""
    if not cart:
        return False, "Your cart is empty.", []

    connection = get_connection()
    created_order_ids = []
    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")
        now = datetime.now().isoformat(timespec="seconds")
        grouped_items = {}

        for cart_key, cart_item in cart.items():
            food_id = int(cart_item.get("food_id", cart_key))
            quantity = int(cart_item.get("quantity", 0))
            if quantity <= 0:
                raise ValueError("Cart contains an invalid quantity.")

            cursor.execute("""
                SELECT food_id, restaurant_id, food_name, discounted_price,
                       available_quantity, consume_by, is_available,
                       safety_verified
                FROM food_items WHERE food_id = ?
            """, (food_id,))
            food = cursor.fetchone()

            if not food:
                raise ValueError("A food item in your cart no longer exists.")
            if food["is_available"] != 1 or food["safety_verified"] != 1:
                raise ValueError(food["food_name"] + " is no longer available.")
            if not food["consume_by"] or food["consume_by"] <= now:
                raise ValueError(food["food_name"] + " has passed its consumption deadline.")
            if food["available_quantity"] < quantity:
                raise ValueError(
                    "Only " + str(food["available_quantity"]) +
                    " quantity left for " + food["food_name"] + ". Please update your cart."
                )

            restaurant_id = food["restaurant_id"]
            grouped_items.setdefault(restaurant_id, []).append({
                "food_id": food_id,
                "food_name": food["food_name"],
                "quantity": quantity,
                "price": float(food["discounted_price"])
            })

        for restaurant_id, items in grouped_items.items():
            restaurant_total = sum(item["price"] * item["quantity"] for item in items)
            cursor.execute("""
                INSERT INTO orders (customer_id, total_amount, order_status, delivery_type)
                VALUES (?, ?, 'Pending', 'Pickup')
            """, (customer_id, restaurant_total))
            order_id = cursor.lastrowid
            created_order_ids.append(order_id)

            for item in items:
                cursor.execute("""
                    UPDATE food_items
                    SET available_quantity = available_quantity - ?,
                        is_available = CASE
                            WHEN available_quantity - ? <= 0 THEN 0
                            ELSE is_available
                        END
                    WHERE food_id = ? AND restaurant_id = ?
                      AND is_available = 1 AND safety_verified = 1
                      AND available_quantity >= ? AND consume_by > ?
                """, (
                    item["quantity"], item["quantity"], item["food_id"],
                    restaurant_id, item["quantity"], now
                ))
                if cursor.rowcount != 1:
                    raise ValueError("Stock changed for " + item["food_name"] + ". Please try again.")

                cursor.execute("""
                    INSERT INTO order_items (order_id, food_id, quantity, item_price)
                    VALUES (?, ?, ?, ?)
                """, (order_id, item["food_id"], item["quantity"], item["price"]))

        connection.commit()
        return True, "Order placed successfully!", created_order_ids
    except Exception as error:
        connection.rollback()
        return False, str(error), []
    finally:
        connection.close()


def get_customer_orders(customer_id):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT o.order_id, o.total_amount, o.order_status, o.delivery_type,
                   o.order_date, f.food_name, oi.quantity, oi.item_price,
                   r.restaurant_name
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            JOIN food_items f ON oi.food_id = f.food_id
            JOIN restaurants r ON f.restaurant_id = r.restaurant_id
            WHERE o.customer_id = ?
            ORDER BY o.order_date DESC, o.order_id DESC
        """, (customer_id,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def get_restaurant_orders(restaurant_id):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT o.order_id, o.total_amount, o.order_status, o.delivery_type,
                   o.order_date, u.name AS customer_name, u.email AS customer_email,
                   f.food_name, oi.quantity, oi.item_price
            FROM orders o
            JOIN users u ON o.customer_id = u.user_id
            JOIN order_items oi ON o.order_id = oi.order_id
            JOIN food_items f ON oi.food_id = f.food_id
            WHERE f.restaurant_id = ?
            ORDER BY o.order_date DESC, o.order_id DESC
        """, (restaurant_id,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def update_order_status(order_id, restaurant_id, new_status):
    allowed_statuses = {"Confirmed", "Preparing", "Ready for Pickup", "Completed", "Cancelled"}
    if new_status not in allowed_statuses:
        return False
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE orders
            SET order_status = ?
            WHERE order_id = ?
              AND EXISTS (
                  SELECT 1 FROM order_items oi
                  JOIN food_items f ON oi.food_id = f.food_id
                  WHERE oi.order_id = orders.order_id
                    AND f.restaurant_id = ?
              )
        """, (new_status, order_id, restaurant_id))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()
