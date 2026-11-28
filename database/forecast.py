from datetime import date, timedelta

import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from database.database import get_connection


def get_demand_forecast(restaurant_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Get historical food orders
        cursor.execute("""
            SELECT
                f.food_id,
                f.food_name,
                DATE(o.order_date) AS order_day,
                SUM(oi.quantity) AS quantity_sold

            FROM order_items oi

            JOIN orders o
                ON oi.order_id = o.order_id

            JOIN food_items f
                ON oi.food_id = f.food_id

            WHERE f.restaurant_id = ?
              AND o.order_status != 'Cancelled'

            GROUP BY
                f.food_id,
                f.food_name,
                DATE(o.order_date)

            ORDER BY order_day
        """, (restaurant_id,))

        rows = [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()

    if not rows:
        return {
            "forecasts": [],
            "insufficient": [],
            "message": "No order history is available yet."
        }

    sales_df = pd.DataFrame(rows)
    sales_df["order_day"] = pd.to_datetime(sales_df["order_day"])

    today = date.today()
    start_limit = pd.Timestamp(today - timedelta(days=89))

    forecasts = []
    insufficient = []

    # Process each food item separately
    for food_id in sales_df["food_id"].unique():

        food_data = sales_df[
            sales_df["food_id"] == food_id
        ].copy()

        food_name = food_data.iloc[0]["food_name"]

        food_data = food_data[
            food_data["order_day"] >= start_limit
        ]

        if food_data.empty:
            insufficient.append(food_name)
            continue

        # Create a complete daily date range.
        # Days without orders are treated as zero sales.
        first_day = food_data["order_day"].min()
        last_day = pd.Timestamp(today)

        all_dates = pd.date_range(
            start=first_day,
            end=last_day,
            freq="D"
        )

        daily_sales = (
            food_data.groupby("order_day")["quantity_sold"]
            .sum()
            .reindex(all_dates, fill_value=0)
        )

        # Require enough history for a useful prediction
        if len(daily_sales) < 14 or (daily_sales > 0).sum() < 3:
            insufficient.append(food_name)
            continue

        # Prepare machine-learning training data
        training_data = []

        sales_values = daily_sales.tolist()

        for i in range(7, len(sales_values)):

            previous_seven = sales_values[i - 7:i]

            training_data.append({
                "weekday": all_dates[i].dayofweek,
                "month_day": all_dates[i].day,
                "average_previous_7_days": sum(previous_seven) / 7,
                "target": sales_values[i]
            })

        training_df = pd.DataFrame(training_data)

        features = [
            "weekday",
            "month_day",
            "average_previous_7_days"
        ]

        X = training_df[features]
        y = training_df["target"]

        # Train Random Forest model
        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=5,
            random_state=42
        )

        model.fit(X, y)

        # Predict demand for the next 7 days
        future_sales = sales_values.copy()
        future_predictions = []

        for i in range(1, 8):

            future_date = pd.Timestamp(
                today + timedelta(days=i)
            )

            previous_seven = future_sales[-7:]

            average_demand = sum(previous_seven) / 7

            input_data = pd.DataFrame([{
                "weekday": future_date.dayofweek,
                "month_day": future_date.day,
                "average_previous_7_days": average_demand
            }])

            prediction = model.predict(input_data)[0]

            # Demand cannot be negative
            prediction = max(0, int(round(prediction)))

            future_predictions.append({
                "date": future_date.strftime("%d-%m-%Y"),
                "predicted_quantity": prediction
            })

            # Add prediction for the next forecast iteration
            future_sales.append(prediction)

        total_predicted = sum(
            item["predicted_quantity"]
            for item in future_predictions
        )

        forecasts.append({
            "food_id": int(food_id),
            "food_name": food_name,
            "predictions": future_predictions,
            "total_predicted": total_predicted,
            "average_daily_demand": round(
                total_predicted / 7, 1
            )
        })

    return {
        "forecasts": forecasts,
        "insufficient": insufficient,
        "message": ""
    }