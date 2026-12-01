from normalize import df

GRAIN = ['report_date', 'platform', 'account', 'campaign', 'ad_group']

def check_duplicates(df):
    duplicates = df[df.duplicated(subset=GRAIN, keep=False)]
    return duplicates

dupes = check_duplicates(df)
if dupes.empty:
    print("No duplicate rows found")
else:
    print(len(dupes), "duplicate rows found")
    print(dupes)

extras = df[df.duplicated(subset=GRAIN, keep='first')]
print(extras['spend_usd'].sum(), "extra spend from duplicates")
print(extras['revenue_usd'].sum(), "extra revenue from duplicates")