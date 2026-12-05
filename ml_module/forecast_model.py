from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
from data_preparation import FEATURE_COLUMNS, load_sales_csv, prepare_product_features


MODEL_VERSION = 'gb_v1.0'
MODELS_DIR = Path(__file__).resolve().parent / 'saved_models'


def train_and_evaluate(df, product_id, test_days=30):
    features_df = prepare_product_features(df, product_id)
    if len(features_df) <= test_days:
        raise ValueError('Недостаточно исторических данных для обучения модели')

    train_df = features_df.iloc[:-test_days]
    test_df = features_df.iloc[-test_days:]

    x_train = train_df[FEATURE_COLUMNS]
    y_train = train_df['quantity']
    x_test = test_df[FEATURE_COLUMNS]
    y_test = test_df['quantity']

    model = GradientBoostingRegressor(
        n_estimators=150,
        learning_rate=0.05,
        max_depth=4,
        random_state=42,
    )
    model.fit(x_train, y_train)

    y_pred = np.clip(model.predict(x_test), 0, None)
    mae = float(mean_absolute_error(y_test, y_pred))
    non_zero_mask = y_test > 0
    if non_zero_mask.any():
        mape = float(mean_absolute_percentage_error(y_test[non_zero_mask], y_pred[non_zero_mask]) * 100)
    else:
        mape = 0.0

    final_model = GradientBoostingRegressor(
        n_estimators=150,
        learning_rate=0.05,
        max_depth=4,
        random_state=42,
    )
    final_model.fit(features_df[FEATURE_COLUMNS], features_df['quantity'])

    MODELS_DIR.mkdir(exist_ok=True)
    model_path = MODELS_DIR / f'product_{product_id}_{MODEL_VERSION}.joblib'
    joblib.dump(final_model, model_path)

    return final_model, {'mae': round(mae, 2), 'mape': round(mape, 2), 'model_path': str(model_path)}


def predict_demand(df, product_id, model, horizon_days=14):
    history_df = df[df['product_id'] == product_id].sort_values('sale_date').copy()
    history_series = history_df.set_index('sale_date')['quantity']
    full_dates = pd.date_range(start=history_series.index.min(), end=history_series.index.max(), freq='D')
    history_values = history_series.reindex(full_dates, fill_value=0).tolist()
    last_date = full_dates[-1]

    predictions = []
    for step in range(1, horizon_days + 1):
        target_date = last_date + pd.Timedelta(days=step)
        row = pd.DataFrame([{
            'day_of_week': target_date.dayofweek,
            'day_of_month': target_date.day,
            'month': target_date.month,
            'is_weekend': int(target_date.dayofweek in (5, 6)),
            'lag_1': history_values[-1],
            'lag_7': history_values[-7],
            'lag_14': history_values[-14],
            'rolling_mean_7': float(np.mean(history_values[-7:])),
            'rolling_mean_14': float(np.mean(history_values[-14:])),
        }])
        predicted_value = max(0, int(round(float(model.predict(row)[0]))))
        history_values.append(predicted_value)
        predictions.append({
            'product_id': product_id,
            'target_date': target_date.strftime('%Y-%m-%d'),
            'predicted_demand': predicted_value,
            'model_version': MODEL_VERSION,
        })

    return pd.DataFrame(predictions)


if __name__ == '__main__':
    sales_df = load_sales_csv()
    for pid in sorted(sales_df['product_id'].unique()):
        trained_model, metrics = train_and_evaluate(sales_df, pid)
        forecast_df = predict_demand(sales_df, pid, trained_model, horizon_days=14)
        print(f'Товар ID={pid} | MAE: {metrics["mae"]} | MAPE: {metrics["mape"]}%')
        print(forecast_df.head(5).to_string(index=False))
        print('-' * 50)