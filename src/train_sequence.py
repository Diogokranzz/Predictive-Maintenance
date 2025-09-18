import argparse
import os
import sqlite3
import numpy as np
import torch
from torch import nn
from torch.utils.data import Dataset, DataLoader


def build_dataset(db_path, window=10):
    conn = sqlite3.connect(db_path)
    df = __import__('pandas').read_sql_query('SELECT * FROM sensor_readings', conn)
    df_fail = __import__('pandas').read_sql_query('SELECT * FROM failures', conn)
    conn.close()

    machines = sorted(df['machine_id'].unique())
    features = ['vibration', 'temperature', 'current', 'pressure']
    X, y = [], []
    max_cycle = df['cycle'].max()
    failure_map = df_fail.set_index('machine_id')['cycle'].to_dict() if not df_fail.empty else {}
    for m in machines:
        rows = df[df['machine_id'] == m].sort_values('cycle')
        arr = rows[features].values
        if arr.shape[0] >= window:
            seq = arr[-window:]
        else:
            pad = np.zeros((window - arr.shape[0], arr.shape[1]))
            seq = np.vstack([pad, arr])
        X.append(seq.astype(np.float32))
        y.append(float(failure_map.get(m, max_cycle)))

    X = np.stack(X)
    y = np.array(y, dtype=np.float32)
    return X, y


class SeqDataset(Dataset):
    def __init__(self, X, y):
        import torch
        self.X = torch.from_numpy(X)
        self.y = torch.from_numpy(y)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]


class LSTMModel(nn.Module):
    def __init__(self, input_size, hidden_size=32, num_layers=1):
        super().__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        out, _ = self.lstm(x)
        out = out[:, -1, :]
        return self.fc(out).squeeze(1)


class GRUModel(nn.Module):
    def __init__(self, input_size, hidden_size=32, num_layers=1):
        super().__init__()
        self.gru = nn.GRU(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        out, _ = self.gru(x)
        out = out[:, -1, :]
        return self.fc(out).squeeze(1)


class TransformerModel(nn.Module):
    def __init__(self, input_size, hidden_size=64, nhead=4, nlayers=2):
        super().__init__()
        self.input_proj = nn.Linear(input_size, hidden_size)
        encoder_layer = nn.TransformerEncoderLayer(d_model=hidden_size, nhead=nhead)
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=nlayers)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        # x: (batch, seq, feat) -> (seq, batch, hidden)
        x = self.input_proj(x)
        x = x.permute(1, 0, 2)
        out = self.transformer(x)
        out = out[-1]  # last token
        out = self.fc(out)
        return out.squeeze(1)


def train(args):
    X, y = build_dataset(args.db, window=args.window)
    ds = SeqDataset(X, y)
    dl = DataLoader(ds, batch_size=args.batch_size, shuffle=True)

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    input_size = X.shape[2]
    if args.model_type == 'lstm':
        model = LSTMModel(input_size, hidden_size=args.hidden_size).to(device)
    elif args.model_type == 'gru':
        model = GRUModel(input_size, hidden_size=args.hidden_size).to(device)
    else:
        model = TransformerModel(input_size, hidden_size=args.hidden_size).to(device)

    optim = torch.optim.Adam(model.parameters(), lr=args.lr)
    loss_fn = nn.MSELoss()

    for ep in range(args.epochs):
        model.train()
        total = 0.0
        for xb, yb in dl:
            xb = xb.to(device)
            yb = yb.to(device)
            optim.zero_grad()
            preds = model(xb)
            loss = loss_fn(preds, yb)
            loss.backward()
            optim.step()
            total += loss.item() * xb.size(0)
        print(f'Epoch {ep+1}/{args.epochs} - Loss: {total/len(ds):.4f}')

    os.makedirs(os.path.dirname(args.model), exist_ok=True)
    torch.save(model.state_dict(), args.model)
    print('Modelo salvo em', args.model)


def cli():
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='db/data.sqlite')
    parser.add_argument('--model', default='models/seq_model.pt')
    parser.add_argument('--window', type=int, default=10)
    parser.add_argument('--hidden-size', dest='hidden_size', type=int, default=32)
    parser.add_argument('--model-type', dest='model_type', choices=['lstm', 'gru', 'transformer'], default='lstm')
    parser.add_argument('--epochs', type=int, default=5)
    parser.add_argument('--batch-size', dest='batch_size', type=int, default=8)
    parser.add_argument('--lr', type=float, default=1e-3)
    args = parser.parse_args()
    train(args)


if __name__ == '__main__':
    cli()
