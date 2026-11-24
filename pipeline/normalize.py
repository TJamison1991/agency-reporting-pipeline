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

def normalize_google_row(row):
    return {
        'report_date': row['segments']['date'],
        'platform': 'google',
        'account': row['customer']['descriptiveName'],
        'campaign': row['campaign']['name'],
        'ad_group': row['adGroup']['name'],
        'impressions': int(row['metrics']['impressions']),
        'clicks': int(row['metrics']['clicks']),
        'spend_usd': float(row['metrics']['costMicros']) / 1_000_000,
        'conversions': row['metrics']['conversions'],
        'revenue_usd': row['metrics']['conversionsValue']
    }

def load_rows(folder, key):
    all_rows = []
    for file in folder.glob('*/*.json'):
        with open(file) as f:
            content = json.load(f)
        all_rows.extend(content[key])
    return all_rows

all_rows_meta = load_rows(Path('data/raw/meta'), 'data')
all_rows_google = load_rows(Path('data/raw/google'), 'results')


print(len(all_rows_meta), "meta_rows")
print(len(all_rows_google), "google_rows")

clean_rows_meta = [normalize_meta_row(r) for r in all_rows_meta]
clean_rows_google = [normalize_google_row(r) for r in all_rows_google]
df = pd.DataFrame(clean_rows_meta + clean_rows_google)
df["report_date"] = pd.to_datetime(df["report_date"])

print(df.groupby('platform')[['spend_usd', 'conversions', 'revenue_usd']].sum().round(2))