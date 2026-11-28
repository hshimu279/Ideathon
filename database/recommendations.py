
from database.database import get_connection


def get_food_recommendations():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            food_id,
            food_name,
            description,
            category,
            original_price,
            discounted_price,
            available_quantity,
            consume_by
        FROM food_items
        WHERE is_available = 1
          AND safety_verified = 1
          AND available_quantity > 0
          AND consume_by > datetime('now')
        ORDER BY
            ((original_price - discounted_price) * 100.0
            / original_price) DESC
    """)

    recommendations = cursor.fetchall()
    conn.close()

    return recommendations
