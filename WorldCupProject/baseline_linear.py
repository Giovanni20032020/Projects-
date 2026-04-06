"""
Baseline Linear Regression pipeline for WorldCupProject.
Creates: plots/linear_real_vs_pred.png, plots/linear_residuals.png,
plots/linear_model_metrics.csv and saves model to plots/linear_model.pkl

Usage:
    python baseline_linear.py --data data/WorldCupMatches.csv --out plots/

Functions are exposed so they can be unit-tested.
"""
from typing import Tuple
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
import pickle


def extraer_gol_regular(valor):
    try:
        return int(str(valor).split()[0].split(',')[0])
    except Exception:
        return 0


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    # ensure required columns exist
    # normalize column names
    df = df.copy()
    # clean goals
    if 'goles_equipo_a' in df.columns:
        df['goles_equipo_a'] = df['goles_equipo_a'].apply(extraer_gol_regular)
    else:
        df['goles_equipo_a'] = 0
    if 'goles_equipo_b' in df.columns:
        df['goles_equipo_b'] = df['goles_equipo_b'].apply(extraer_gol_regular)
    else:
        df['goles_equipo_b'] = 0

    # convert date
    if 'fecha_partido' in df.columns:
        df['fecha_partido'] = pd.to_datetime(df['fecha_partido'], format='%d-%m-%Y', errors='coerce')

    # map fase
    fase_mapping = {
        'Fecha 1': 1, 'Fecha 2': 2, 'Fecha 3': 3,
        'Octavos de final': 4, 'Cuartos de final': 5,
        'Semifinales': 6, 'Tercer puesto': 7, 'Final': 8
    }
    if 'fase' in df.columns:
        df['fase_num'] = df['fase'].map(fase_mapping).fillna(0).astype(int)
    else:
        df['fase_num'] = 0

    # average goals historical
    if 'equipo_a' in df.columns:
        df['avg_goles_a'] = df.groupby('equipo_a')['goles_equipo_a'].transform('mean')
    else:
        df['avg_goles_a'] = 0
    if 'equipo_b' in df.columns:
        df['avg_goles_b'] = df.groupby('equipo_b')['goles_equipo_b'].transform('mean')
    else:
        df['avg_goles_b'] = 0

    # final
    return df


def train_linear(X: pd.DataFrame, y: pd.Series, test_size=0.2, random_state=42) -> Tuple[LinearRegression, pd.DataFrame]:
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=random_state)
    model = LinearRegression()
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    metrics = {'MSE': mse, 'R2': r2}
    results = {
        'model': model,
        'X_test': X_test,
        'y_test': y_test,
        'y_pred': y_pred,
        'metrics': metrics
    }
    return model, results


def save_artifacts(results: dict, outdir: str = 'plots') -> None:
    os.makedirs(outdir, exist_ok=True)
    model = results['model']
    X_test = results['X_test']
    y_test = results['y_test']
    y_pred = results['y_pred']
    metrics = results['metrics']

    # save metrics csv
    metrics_df = pd.DataFrame([metrics], index=['LinearRegression'])
    metrics_csv = os.path.join(outdir, 'linear_model_metrics.csv')
    metrics_df.to_csv(metrics_csv)

    # save model
    model_path = os.path.join(outdir, 'linear_model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)

    # plot real vs pred
    plt.figure(figsize=(8,5))
    plt.scatter(y_test, y_pred, alpha=0.7)
    mn = min(y_test.min(), y_pred.min())
    mx = max(y_test.max(), y_pred.max())
    plt.plot([mn, mx], [mn, mx], 'r--')
    plt.xlabel('Goles reales equipo B')
    plt.ylabel('Goles predichos equipo B')
    plt.title('Linear Regression - Real vs Pred')
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, 'linear_real_vs_pred.png'), dpi=150)
    plt.close()

    # residuals
    residuals = y_test - y_pred
    plt.figure(figsize=(8,4))
    plt.hist(residuals, bins=10, alpha=0.7)
    plt.xlabel('Residual (real - pred)')
    plt.title('Linear Regression - Residuals')
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, 'linear_residuals.png'), dpi=150)
    plt.close()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Baseline linear regression for WorldCupProject')
    parser.add_argument('--data', type=str, default='data/WorldCupMatches.csv')
    parser.add_argument('--out', type=str, default='plots')
    args = parser.parse_args()

    df = load_data(args.data)
    df = preprocess(df)
    features = ['goles_equipo_a', 'fase_num', 'avg_goles_a', 'avg_goles_b']
    X = df[features].fillna(0)
    y = df['goles_equipo_b']

    model, results = train_linear(X, y)
    save_artifacts({'model': model, **results}, args.out)
    print('Baseline linear regression completed. Artifacts in', args.out)
