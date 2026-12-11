"""Clean the public DataBrighten messy-customers-1000.csv dataset.

Usage: python scripts/clean_data.py --input data/raw/messy-customers-1000.csv
"""
from pathlib import Path
import argparse
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default=str(ROOT / 'data/raw/messy-customers-1000.csv'))
    args = parser.parse_args()
    source = Path(args.input)
    if not source.exists():
        raise FileNotFoundError(
            f"{source} not found. Download messy-customers-1000.csv from "
            "https://databrighten.com/practice/data-cleaning/ and save it in data/raw/."
        )

    df = pd.read_csv(source, dtype='string')
    initial_rows = len(df)
    initial_duplicate_ids = int(df['customer_id'].duplicated(keep=False).sum())
    initial_missing = df.isna().sum().to_dict()

    # Normalize common textual null markers, whitespace and casing.
    null_tokens = {'', 'n/a', 'na', 'null', 'none', 'nan'}
    for col in df.columns:
        s = df[col].astype('string').str.strip()
        df[col] = s.mask(s.str.casefold().isin(null_tokens))

    # Keep the first row for each customer ID; IDs are the entity key in this dataset.
    df = df.drop_duplicates(subset=['customer_id'], keep='first').copy()

    # Standardize names and categorical labels without changing customer identity.
    for col in ['first_name', 'last_name']:
        if col in df:
            df[col] = df[col].str.strip().str.title()
    if 'state' in df:
        df['state'] = df['state'].str.strip().str.upper()
    if 'city' in df:
        df['city'] = df['city'].str.strip().str.title()
    if 'email' in df:
        df['email'] = df['email'].str.strip().str.lower()

    # Parse mixed date strings to ISO date values.
    if 'signup_date' in df:
        df['signup_date'] = pd.to_datetime(df['signup_date'], format='mixed', errors='coerce').dt.strftime('%Y-%m-%d')

    # Remove currency symbols/commas and convert spend to a numeric column.
    if 'total_spent' in df:
        spend = (df['total_spent'].astype('string')
                 .str.replace(r'[$,]', '', regex=True)
                 .str.strip())
        df['total_spent'] = pd.to_numeric(spend, errors='coerce')

    # Do not invent email addresses or spending values. Preserve unknowns as null.
    # Export date in ISO format and numeric spend as a number.
    output = ROOT / 'data/cleaned/cleaned_customers.csv'
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)

    report = [
        '# Data Cleaning Report', '',
        f'- Input rows: {initial_rows}',
        f'- Output rows: {len(df)}',
        f'- Rows removed by customer_id de-duplication: {initial_rows - len(df)}',
        f'- Duplicate customer_id rows flagged before cleaning: {initial_duplicate_ids}',
        '', '## Missing values before cleaning',
    ]
    report += [f'- `{k}`: {v}' for k, v in initial_missing.items() if v]
    report += ['', '## Validation after cleaning',
               f'- Remaining duplicate customer IDs: {int(df["customer_id"].duplicated().sum())}',
               f'- Remaining missing values: {int(df.isna().sum().sum())}',
               '- `signup_date`: normalized to YYYY-MM-DD where parseable.',
               '- `total_spent`: converted to numeric; unparseable/missing values remain null.',
               '- Text fields: whitespace and common null markers normalized.',
               '', 'Missing email/spend values are intentionally retained as null rather than fabricated.']
    (ROOT / 'reports/cleaning_report.md').write_text('\n'.join(report) + '\n', encoding='utf-8')
    print(f'Cleaned dataset saved: {output}')
    print(f'Cleaning report saved: {ROOT / "reports/cleaning_report.md"}')

if __name__ == '__main__':
    main()
