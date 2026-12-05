from pathlib import Path
import pandas as pd


FEATURE_COLUMNS = [
    'day_of_week',
    'day_of_month',
    'month',
    'is_weekend',
    'lag_1',
    'lag_7',
    'lag_14',
    'rolling_mean_7',
    'rolling_mean_14',
]


def load_sales_csv(csv_path=None):
    if csv_path is None:
        csv_path = Path(__file__).resolve().parent / 'synthetic_sales.csv'
    df = pd.read_csv(csv_path)
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(0).clip(lower=0)
    df = df.groupby(['product_id', 'sale_date'], as_index=False)['quantity'].sum()
    df = df.sort_values(['product_id', 'sale_date']).reset_index(drop=True)
    return df


def prepare_product_features(df, product_id):
    product_df = df[df['product_id'] == product_id].copy()
    if product_df.empty:
        raise ValueError(f'Нет данных для товара с product_id={product_id}')

    full_dates = pd.date_range(
        start=product_df['sale_date'].min(),
        end=product_df['sale_date'].max(),
        freq='D',
    )
    product_df = (
        product_df.set_index('sale_date')
        .reindex(full_dates)
        .rename_axis('sale_date')
        .reset_index()
    )
    product_df['product_id'] = product_id
    product_df['quantity'] = product_df['quantity'].fillna(0)

    product_df['day_of_week'] = product_df['sale_date'].dt.dayofweek
    product_df['day_of_month'] = product_df['sale_date'].dt.day
    product_df['month'] = product_df['sale_date'].dt.month
    product_df['is_weekend'] = product_df['day_of_week'].isin([5, 6]).astype(int)

    product_df['lag_1'] = product_df['quantity'].shift(1)
    product_df['lag_7'] = product_df['quantity'].shift(7)
    product_df['lag_14'] = product_df['quantity'].shift(14)
    product_df['rolling_mean_7'] = product_df['quantity'].shift(1).rolling(window=7).mean()
    product_df['rolling_mean_14'] = product_df['quantity'].shift(1).rolling(window=14).mean()

    product_df = product_df.dropna().reset_index(drop=True)
    return product_df