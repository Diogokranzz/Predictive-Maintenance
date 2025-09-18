import argparse
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error
import joblib
import pandas as pd

from src.utils import read_sensor_data, aggregate_features


def prepare_dataset(db_path):
    readings, failures = read_sensor_data(db_path)

    if failures.empty:
        print('Nenhuma falha registrada; usando ciclo max como proxy')

    max_cycle = readings['cycle'].max()
    failure_map = failures.set_index('machine_id')['cycle'].to_dict() if not failures.empty else {}

    agg = aggregate_features(readings)
    agg['time_to_failure'] = agg['machine_id'].apply(lambda mid: failure_map.get(mid, max_cycle))

    X = agg.drop(columns=['machine_id', 'time_to_failure'])
    y = agg['time_to_failure']
    return X, y


def main(db_path, model_path):
    X, y = prepare_dataset(db_path)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mse = mean_squared_error(y_test, preds)
    rmse = mse ** 0.5
    mae = mean_absolute_error(y_test, preds)

    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(model, model_path)

    print(f'Modelo salvo em {model_path}')
    print(f'RMSE: {rmse:.4f}  MAE: {mae:.4f}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='db/data.sqlite')
    parser.add_argument('--model', default='models/rf_model.joblib')
    args = parser.parse_args()

    main(args.db, args.model)
import argparse
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error
import joblib
import pandas as pd

from src.utils import read_sensor_data, aggregate_features


def prepare_dataset(db_path):
    readings, failures = read_sensor_data(db_path)

    if failures.empty:
        print('Nenhuma falha registrada; usando ciclo max como proxy')

    max_cycle = readings['cycle'].max()
    failure_map = failures.set_index('machine_id')['cycle'].to_dict() if not failures.empty else {}

    agg = aggregate_features(readings)
    agg['time_to_failure'] = agg['machine_id'].apply(lambda mid: failure_map.get(mid, max_cycle))

    X = agg.drop(columns=['machine_id', 'time_to_failure'])
    y = agg['time_to_failure']
    return X, y


def main(db_path, model_path):
    X, y = prepare_dataset(db_path)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mse = mean_squared_error(y_test, preds)
    rmse = mse ** 0.5
    mae = mean_absolute_error(y_test, preds)

    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(model, model_path)

    print(f'Modelo salvo em {model_path}')
    print(f'RMSE: {rmse:.4f}  MAE: {mae:.4f}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='db/data.sqlite')
    parser.add_argument('--model', default='models/rf_model.joblib')
    args = parser.parse_args()

    main(args.db, args.model)
