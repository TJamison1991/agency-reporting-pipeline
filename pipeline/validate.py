import pandas as pd
from normalize import df

GRAIN = ['report_date', 'platform', 'account', 'campaign', 'ad_group']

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
