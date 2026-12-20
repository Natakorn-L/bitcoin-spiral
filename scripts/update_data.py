from pathlib import Path
from datetime import datetime, timezone, timedelta
import json
import math
import pandas as pd
import yfinance as yf

now = datetime.now(timezone.utc)
df = yf.download('BTC-USD', start='2012-11-28', end=now.date().isoformat(), interval='1d', auto_adjust=False, progress=False, threads=False)
if df.empty:
    raise RuntimeError('Yahoo Finance returned no data')
close = df['Close']
if isinstance(close, pd.DataFrame):
    close = close['BTC-USD']
rows = [{'date': ts.strftime('%Y-%m-%d'), 'close': float(p)} for ts,p in close.dropna().sort_index().items() if ts.date() < now.date() and math.isfinite(float(p)) and p > 0]
if len(rows) < 3000 or rows[0]['date'] > '2014-09-30' or rows[-1]['date'] < (now.date()-timedelta(days=2)).isoformat():
    raise RuntimeError('Incomplete or stale price history; previous deployment preserved')
out = Path(__file__).resolve().parents[1] / 'site/data/prices.json'
out.parent.mkdir(parents=True, exist_ok=True)
tmp = out.with_suffix('.tmp')
tmp.write_text(json.dumps({'source':'Yahoo Finance','ticker':'BTC-USD','updated_at':now.isoformat(),'data':rows}, allow_nan=False), encoding='utf-8')
tmp.replace(out)
print(f'Published {len(rows)} daily observations')
