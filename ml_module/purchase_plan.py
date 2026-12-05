from datetime import date, timedelta
import math
import numpy as np


def calculate_purchase_plan(
    forecast_df,
    history_quantities,
    available_stock,
    lead_time_days=3,
    service_level_z=1.65,
):
    predicted_values = forecast_df['predicted_demand'].astype(float).tolist()
    total_forecast_demand = float(sum(predicted_values))
    avg_daily_demand = float(np.mean(predicted_values)) if predicted_values else 0.0

    if len(history_quantities) > 1:
        demand_std = float(np.std(history_quantities, ddof=1))
    else:
        demand_std = 0.0

    lead_time = max(1, int(lead_time_days))
    safety_stock = service_level_z * demand_std * math.sqrt(lead_time)
    reorder_point = avg_daily_demand * lead_time + safety_stock

    recommended_qty = max(
        0,
        int(round(total_forecast_demand + safety_stock - float(available_stock))),
    )

    today = date.today()
    if avg_daily_demand > 0:
        days_until_reorder = (float(available_stock) - reorder_point) / avg_daily_demand
        days_offset = max(0, int(math.floor(days_until_reorder)))
    else:
        days_offset = 0

    order_date = today + timedelta(days=days_offset)

    return {
        'safety_stock': round(safety_stock, 2),
        'reorder_point': round(reorder_point, 2),
        'recommended_qty': recommended_qty,
        'order_date': order_date,
    }