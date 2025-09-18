import argparse
import os
import sqlite3
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader


class SequenceDataset(Dataset):
    def __init__(self, sequences, targets):
        self.sequences = sequences.astype(np.float32)
        self.targets = targets.astype(np.float32)

    def __len__(self):
        return len(self.sequences)

    def __getitem__(self, idx):
        return self.sequences[idx], self.targets[idx]


class LSTMModel(nn.Module):
    def __init__(self, n_features, hidden_size=64, num_layers=1):
        super().__init__()
        self.lstm = nn.LSTM(input_size=n_features, hidden_size=hidden_size, num_layers=num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        out, _ = self.lstm(x)
        out = out[:, -1, :]
        return self.fc(out).squeeze(1)


def read_data(db_path):
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query('SELECT * FROM sensor_readings', conn)
    failures = pd.read_sql_query('SELECT * FROM failures', conn)
    conn.close()
    return df, failures


def build_sequences(df, window=10):
    df_sorted = df.sort_values(['machine_id', 'cycle'])
    features = ['vibration', 'temperature', 'current', 'pressure']
    sequences = []
    machine_ids = df_sorted['machine_id'].unique()
    for mid in machine_ids:
        sub = df_sorted[df_sorted['machine_id'] == mid][features].values
        if len(sub) < window:
            continue
        for i in range(len(sub) - window + 1):
            sequences.append(sub[i:i+window])
    return np.array(sequences)


def prepare_dataset(db_path, window=10):
    df, failures = read_data(db_path)
    max_cycle = df['cycle'].max()
    failure_map = failures.set_index('machine_id')['cycle'].to_dict() if not failures.empty else {}

    sequences = build_sequences(df, window=window)
    
    df_sorted = df.sort_values(['machine_id', 'cycle'])
    idx = 0
    targets = []
    machine_ids = df_sorted['machine_id'].unique()
    for mid in machine_ids:
        sub = df_sorted[df_sorted['machine_id'] == mid]
        n = len(sub)
        for i in range(n - window + 1):
            end_cycle = sub['cycle'].values[i+window-1]
            ttf = failure_map.get(mid, max_cycle) - end_cycle
            targets.append(ttf)
            idx += 1

    X = sequences
    y = np.array(targets)
    return X, y


def train(db_path, model_path, epochs=10, batch_size=32, lr=1e-3, window=10):
    X, y = prepare_dataset(db_path, window=window)
    split = int(0.8 * len(X))
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]

    train_ds = SequenceDataset(X_train, y_train)
    val_ds = SequenceDataset(X_val, y_val)
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=batch_size)

    n_features = X.shape[2]
    model = LSTMModel(n_features)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model.to(device)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.MSELoss()

    for epoch in range(1, epochs+1):
        model.train()
        train_loss = 0.0
        for xb, yb in train_loader:
            xb = xb.to(device)
            yb = yb.to(device)
            opt.zero_grad()
            pred = model(xb)
            loss = loss_fn(pred, yb)
            loss.backward()
            opt.step()
            train_loss += loss.item() * xb.size(0)

        train_loss /= len(train_loader.dataset)

        model.eval()
        val_loss = 0.0
        with torch.no_grad():
            for xb, yb in val_loader:
                xb = xb.to(device)
                yb = yb.to(device)
                pred = model(xb)
                loss = loss_fn(pred, yb)
                val_loss += loss.item() * xb.size(0)
        val_loss /= len(val_loader.dataset)

        print(f'Epoch {epoch} train_loss={train_loss:.4f} val_loss={val_loss:.4f}')

    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    torch.save(model.state_dict(), model_path)
    print(f'LSTM salvo em {model_path}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='db/data.sqlite')
    parser.add_argument('--model', default='models/lstm_model.pt')
    parser.add_argument('--epochs', type=int, default=10)
    parser.add_argument('--window', type=int, default=10)
    args = parser.parse_args()
    train(args.db, args.model, epochs=args.epochs, window=args.window)
