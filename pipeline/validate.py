import pandas as pd
from normalize import df

GRAIN = ['report_date', 'platform', 'account', 'campaign', 'ad_group']
NUMERIC_COLUMNS = ['impressions', 'clicks', 'spend_usd', 'conversions', 'revenue_usd']

def check_duplicates(df):
    duplicates = df[df.duplicated(subset=GRAIN, keep=False)]
    return duplicates

def check_missing_days(df):
    platforms = df['platform'].unique()
    accounts = df['account'].unique()
    dates = pd.date_range(df['report_date'].min(), df['report_date'].max())
    expected = pd.MultiIndex.from_product([dates, platforms, accounts], names=['report_date', 'platform', 'account']).to_frame(index=False)
    actual = df[['report_date', 'platform', 'account']].drop_duplicates()
    merged_df = pd.merge(
    expected,
    actual,
    on=['report_date', 'platform', 'account'],
    how='left',
    indicator=True)
    merged_df = merged_df[merged_df['_merge'] == 'left_only']
    return merged_df

def daily_totals(df):
    deduped = df.drop_duplicates(subset=GRAIN, keep='first')
    daily_totals_df = deduped.groupby(['report_date', 'platform', 'account'])[NUMERIC_COLUMNS].sum().reset_index()
    return daily_totals_df

def check_silent_spend(df):
    daily_totals_df = daily_totals(df)
    silent_spend_df = daily_totals_df[(daily_totals_df['spend_usd'] > 0) & (daily_totals_df['conversions'] == 0) & (daily_totals_df['revenue_usd'] == 0)]
    return silent_spend_df

def check_negative_values(df):
    negative_values = df[(df[NUMERIC_COLUMNS] < 0).any(axis=1)]
    return negative_values

def check_clicks_exceed_impressions(df):
    clicks_exceed_impressions = df[df['clicks'] > df['impressions']]
    return clicks_exceed_impressions

def check_spend_spike(df):
    daily_totals_df = daily_totals(df).sort_values('report_date')
    daily_totals_df['baseline'] = daily_totals_df.groupby(['platform', 'account'])['spend_usd'].transform(lambda x: x.shift(1).rolling(14).mean())
    spikes = daily_totals_df[daily_totals_df['spend_usd'] > 1.5 * daily_totals_df['baseline']]
    return spikes 

if __name__ == "__main__":
    dupes = check_duplicates(df)
    if dupes.empty:
        print("No duplicate rows found")
    else:
        print(len(dupes), "duplicate rows found")
        print(dupes)

    extras = df[df.duplicated(subset=GRAIN, keep='first')]
    print(extras['spend_usd'].sum(), "extra spend from duplicates")
    print(extras['revenue_usd'].sum(), "extra revenue from duplicates")

    missing = check_missing_days(df)
    if missing.empty:
        print("No missing days found")
    else:
        print(len(missing), "missing days found")
        print(missing)

    negatives = check_negative_values(df)
    if negatives.empty:
        print("No negative values found")
    else:
        print(len(negatives), "rows with negative values found")
        print(negatives)

    clicks_exceed = check_clicks_exceed_impressions(df)
    if clicks_exceed.empty:
        print("No rows where clicks exceed impressions found")
    else:
        print(len(clicks_exceed), "rows where clicks exceed impressions found")
        print(clicks_exceed)

    daily_totals_df = daily_totals(df)
    silent_spend = check_silent_spend(df)

    if silent_spend.empty:
        print("No silent spend found")
    else:
        print(len(silent_spend), "rows with silent spend found")
        print(silent_spend)

    expected_spend = df['spend_usd'].sum() - extras['spend_usd'].sum()
    difference = abs(daily_totals_df['spend_usd'].sum() - expected_spend)
    if difference < 0.01:
        print("Daily totals reconcile")
    else:
        print("MISMATCH:", difference)

    spikes = check_spend_spike(df)
    if spikes.empty:
        print("No spend spikes found")
    else:
        print(len(spikes), "spend spikes found")
        print(spikes)

