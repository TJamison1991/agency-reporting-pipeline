import json
from pathlib import Path
import pandas as pd

def get_action_value(action_list, action_type):
    for item in action_list:
        if item['action_type'] == action_type:
            return float(item['value'])
    return 0.0

def normalize_meta_row(row):
    return {
        'report_date': row['date_start'],
        'platform': 'meta',
        'account': row['account_name'],
        'campaign': row['campaign_name'],
        'ad_group': row['adset_name'],
        'impressions': int(row['impressions']),
        'clicks': int(row['inline_link_clicks']),
        'spend_usd': float(row['spend']),
        'conversions': get_action_value(row['actions'], 'purchase'),
        'revenue_usd': get_action_value(row['action_values'], 'purchase')
    }

folder = Path('data/raw/meta')
files = list(folder.glob('*/*.json'))

all_rows = []

for file in files:
    with open(file) as f:
        content = json.load(f)
    rows = content['data']
    all_rows.extend(rows)

print(len(files), "files")
print(len(all_rows), "rows")

clean_rows = [normalize_meta_row(r) for r in all_rows]
df = pd.DataFrame(clean_rows)
df["report_date"] = pd.to_datetime(df["report_date"])

print(df.shape)
print(df.head())
print(df['spend_usd'].sum().round(2))
print(df['conversions'].sum())
print(df['revenue_usd'].sum().round(2))