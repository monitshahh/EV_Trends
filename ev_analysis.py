"""Reproducible analysis of the bundled EV registration snapshot."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'Smaller_Electric_Vehicle_Population_Data (1).csv'
FIELDS = ['DOL Vehicle ID', 'State', 'County', 'Model Year', 'Make', 'Model',
          'Electric Vehicle Type', 'Electric Range']


def load_data(path=DATA):
    raw = pd.read_csv(path, dtype={'DOL Vehicle ID': 'string'}, usecols=FIELDS)
    df = raw.copy()
    for name in ['DOL Vehicle ID', 'State', 'County', 'Make', 'Model', 'Electric Vehicle Type']:
        df[name] = df[name].astype('string').str.strip().replace('', pd.NA)
    if df['DOL Vehicle ID'].isna().any():
        raise ValueError('Missing DOL Vehicle ID; cannot establish vehicle identity.')
    # Do not collapse distinct vehicles with the same make/model/year.
    df = df.drop_duplicates()
    if df['DOL Vehicle ID'].duplicated().any():
        raise ValueError('Conflicting records for the same vehicle ID; resolve before analysis.')
    year = pd.to_numeric(df['Model Year'], errors='coerce')
    if year.isna().any() or (year < 1886).any() or (year % 1 != 0).any():
        raise ValueError('Invalid model year.')
    df['Model Year'] = year.astype(int)
    df['Make'] = df['Make'].str.upper()
    df['Model'] = df['Model'].str.upper()
    df['State'] = df['State'].str.upper()
    distance = pd.to_numeric(df['Electric Range'], errors='coerce')
    df['Electric Range'] = distance.where(np.isfinite(distance) & (distance > 0))
    audit = {'input_rows': len(raw), 'unique_vehicles': len(df),
             'duplicate_rows_removed': len(raw) - len(df),
             'unknown_range': int(df['Electric Range'].isna().sum()),
             'known_range': int(df['Electric Range'].notna().sum()),
             'missing_county': int(df['County'].isna().sum())}
    return df, audit


def summarize(df):
    """Keep missing geography out of county rankings, not other analyses."""
    counties = (df.dropna(subset=['County', 'State']).groupby(['State', 'County'])
                .size().sort_values(ascending=False).rename('vehicles'))
    makes = df['Make'].value_counts().rename('vehicles')
    types = df['Electric Vehicle Type'].value_counts().rename('vehicles')
    models = df.groupby(['Make', 'Model']).size().sort_values(ascending=False).rename('vehicles')
    years = df['Model Year'].value_counts().sort_index().rename('vehicles')
    ranges = (df.groupby(['Electric Vehicle Type', 'Make'])['Electric Range']
              .agg(known_count='count', mean_miles='mean'))
    ranges = ranges[ranges.known_count >= 5].sort_values('mean_miles', ascending=False)
    return {'counties': counties, 'makes': makes, 'types': types, 'models': models,
            'years': years, 'known_range_by_type_make': ranges}


def evaluate_model_year(years):
    """Chronological holdout of snapshot cohort counts, NOT adoption forecasting."""
    if len(years) < 6:
        raise ValueError('At least six distinct model years are required.')
    years = years.sort_index()
    x = years.index.to_numpy().reshape(-1, 1)
    y = years.to_numpy()
    split = len(y) - max(2, int(np.ceil(len(y) * .2)))
    model = LinearRegression().fit(x[:split], y[:split])
    pred = np.maximum(0, model.predict(x[split:]))
    naive = np.repeat(float(y[split-1]), len(pred))
    table = pd.DataFrame({'model_year': x[split:, 0], 'observed': y[split:],
                          'linear_baseline': pred, 'last_cohort_baseline': naive})
    metrics = {'train_years': [int(x[0,0]), int(x[split-1,0])],
               'holdout_years': [int(x[split,0]), int(x[-1,0])],
               'linear_mae': float(mean_absolute_error(y[split:], pred)),
               'last_cohort_mae': float(mean_absolute_error(y[split:], naive))}
    return table, metrics


def run(path=DATA, out=ROOT / 'reports'):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    df, audit = load_data(path)
    tables = summarize(df)
    holdout, metrics = evaluate_model_year(tables['years'])
    for name, table in tables.items():
        table.to_csv(out / f'{name}.csv')
    holdout.to_csv(out / 'holdout.csv', index=False)
    (out / 'summary.json').write_text(json.dumps({'audit': audit, 'model': metrics}, indent=2)+'\n', encoding='utf-8')
    fig, ax = plt.subplots(figsize=(9, 4.5), layout='constrained')
    tables['years'].plot.bar(ax=ax, color='#287D8E')
    ax.set(title='Registered vehicles in sample by model year', xlabel='Model year', ylabel='Vehicle records')
    ax.grid(axis='y', alpha=.2)
    fig.savefig(out / 'model_year.png', dpi=150)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 4.5), layout='constrained')
    tables['makes'].head(10).sort_values().plot.barh(ax=ax, color='#287D8E')
    ax.set(title='Top manufacturers in the sample', xlabel='Vehicle records', ylabel='Manufacturer')
    fig.savefig(out / 'manufacturers.png', dpi=150)
    plt.close(fig)
    print(json.dumps({'audit': audit, 'model': metrics}, indent=2))
    return tables, holdout, metrics


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA)
    parser.add_argument('--out', type=Path, default=ROOT / 'reports')
    args = parser.parse_args()
    run(args.data, args.out)
