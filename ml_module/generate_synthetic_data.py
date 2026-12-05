from pathlib import Path
import numpy as np
import pandas as pd


def generate_sales_data(days=365, output_filename='synthetic_sales.csv'):
    rng = np.random.default_rng(42)
    end_date = pd.Timestamp.today().normalize()
    dates = pd.date_range(end=end_date, periods=days, freq='D')

    products = [
        {'product_id': 1, 'base_demand': 220, 'trend': 0.08, 'season_amp': 45},
        {'product_id': 2, 'base_demand': 95, 'trend': 0.03, 'season_amp': 20},
        {'product_id': 3, 'base_demand': 160, 'trend': 0.05, 'season_amp': 35},
    ]

    records = []
    for product in products:
        for i, current_date in enumerate(dates):
            day_of_year = current_date.dayofyear
            day_of_week = current_date.dayofweek

            seasonal = product['season_amp'] * np.sin(2 * np.pi * day_of_year / 365.25)
            weekend_factor = 1.2 if day_of_week in (4, 5) else (0.85 if day_of_week == 6 else 1.0)
            noise = rng.normal(0, product['base_demand'] * 0.08)

            quantity = (product['base_demand'] + product['trend'] * i + seasonal) * weekend_factor + noise
            quantity = max(1, int(round(quantity)))

            records.append({
                'product_id': product['product_id'],
                'sale_date': current_date.strftime('%Y-%m-%d'),
                'quantity': quantity,
            })

    df = pd.DataFrame(records)
    output_path = Path(__file__).resolve().parent / output_filename
    df.to_csv(output_path, index=False)
    return output_path, len(df)


if __name__ == '__main__':
    path, count = generate_sales_data()
    print(f'Файл создан: {path} (записей: {count})')