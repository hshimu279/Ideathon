from database.database import get_connection


def get_restaurant_analytics(restaurant_id):
    """Return sales and order analytics for one restaurant."""
    connection = get_connection()
    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(DISTINCT CASE WHEN o.order_status != 'Cancelled' THEN o.order_id END) AS total_orders,
                COALESCE(SUM(CASE WHEN o.order_status != 'Cancelled'
                    THEN oi.quantity * oi.item_price ELSE 0 END), 0) AS total_revenue,
                COALESCE(SUM(CASE WHEN o.order_status != 'Cancelled'
                    THEN oi.quantity ELSE 0 END), 0) AS items_sold,
                COUNT(DISTINCT CASE WHEN o.order_status = 'Completed' THEN o.order_id END) AS completed_orders,
                COUNT(DISTINCT CASE WHEN o.order_status = 'Pending' THEN o.order_id END) AS pending_orders
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            JOIN food_items f ON oi.food_id = f.food_id
            WHERE f.restaurant_id = ?
        """, (restaurant_id,))
        summary = dict(cursor.fetchone())

        cursor.execute("""
            SELECT f.food_name, SUM(oi.quantity) AS quantity_sold,
                   SUM(oi.quantity * oi.item_price) AS revenue
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.order_id
            JOIN food_items f ON oi.food_id = f.food_id
            WHERE f.restaurant_id = ? AND o.order_status != 'Cancelled'
            GROUP BY f.food_id, f.food_name
            ORDER BY quantity_sold DESC, revenue DESC
            LIMIT 10
        """, (restaurant_id,))
        best_sellers = [dict(row) for row in cursor.fetchall()]

        cursor.execute("""
            SELECT f.category, SUM(oi.quantity) AS quantity_sold
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.order_id
            JOIN food_items f ON oi.food_id = f.food_id
            WHERE f.restaurant_id = ? AND o.order_status != 'Cancelled'
            GROUP BY f.category
            ORDER BY quantity_sold DESC
        """, (restaurant_id,))
        category_sales = [dict(row) for row in cursor.fetchall()]

        cursor.execute("""
            SELECT substr(o.order_date, 1, 10) AS order_day,
                   SUM(oi.quantity) AS quantity_sold,
                   SUM(oi.quantity * oi.item_price) AS revenue
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.order_id
            JOIN food_items f ON oi.food_id = f.food_id
            WHERE f.restaurant_id = ? AND o.order_status != 'Cancelled'
            GROUP BY substr(o.order_date, 1, 10)
            ORDER BY order_day DESC
            LIMIT 30
        """, (restaurant_id,))
        daily_sales = [dict(row) for row in cursor.fetchall()][::-1]

        return {
            "summary": summary,
            "best_sellers": best_sellers,
            "category_sales": category_sales,
            "daily_sales": daily_sales
        }
    finally:
        connection.close()
