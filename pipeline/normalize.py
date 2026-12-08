import json
from pathlib import Path
import pandas as pd

pd.set_option('display.max_columns', None)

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

def normalize_tiktok_row(row):
    return {
        'report_date': row['dimensions']['stat_time_day'].split(' ')[0],
        'platform': 'tiktok',
        'account': row['dimensions']['advertiser_name'],
        'campaign': row['metrics']['campaign_name'],
        'ad_group': row['metrics']['adgroup_name'],
        'impressions': int(row['metrics']['impressions']),
        'clicks': int(row['metrics']['clicks']),
        'spend_usd': float(row['metrics']['spend']),
        'conversions': float(row['metrics']['complete_payment']),
        'revenue_usd': float(row['metrics']['total_complete_payment_value'])
    }


def load_rows(folder, keys):
    all_rows = []
    for file in folder.glob('*/*.json'):
        with open(file) as f:
            content = json.load(f)
        current = content
        for k in keys:
            current = current[k]
        all_rows.extend(current)
    return all_rows

all_rows_meta = load_rows(Path('data/raw/meta'), ['data'])
all_rows_google = load_rows(Path('data/raw/google'), ['results'])
all_rows_tiktok = load_rows(Path('data/raw/tiktok'), ['data', 'list'])
clean_rows_meta = [normalize_meta_row(r) for r in all_rows_meta]
clean_rows_google = [normalize_google_row(r) for r in all_rows_google]
clean_rows_tiktok = [normalize_tiktok_row(r) for r in all_rows_tiktok]
df = pd.DataFrame(clean_rows_meta + clean_rows_google + clean_rows_tiktok)
df["report_date"] = pd.to_datetime(df["report_date"])

if __name__ == "__main__":
    print(len(df), "total rows")
    print(len(all_rows_meta), "meta_rows")
    print(len(all_rows_google), "google_rows")
    print(len(all_rows_tiktok), "tiktok_rows")
    print(df.groupby('platform')[['spend_usd', 'conversions', 'revenue_usd']].sum().round(2))