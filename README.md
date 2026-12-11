# Customer Data Cleaning Project

## Objective
Identify and resolve missing values, duplicate customer records, incorrect data types, and inconsistent formats in a public customer dataset.

## Dataset
- **Name:** Messy Customers – 1,000 records
- **Publisher:** DataBrighten
- **Dataset/exercise page:** https://databrighten.com/practice/data-cleaning/
- **Direct CSV:** https://databrighten.com/files/messy-customers/messy-customers-1000.csv
- The publisher describes the people and transactions in its sample datasets as fictional.

## Issues identified from the publisher's checks
- 44 rows have a blank email.
- 40 customer IDs occur more than once.
- 225 signup dates use a format other than `YYYY-MM-DD`.
- 160 `total_spent` values are not plain numeric values (currency-prefixed text or `N/A`).

## Cleaning decisions
1. Convert blank strings and common null tokens (`N/A`, `NULL`, `-`-style blanks where present) to proper missing values.
2. Remove repeated customer records by `customer_id`, keeping the first occurrence.
3. Trim whitespace and standardize name/city casing, state codes to uppercase, and email addresses to lowercase.
4. Parse mixed signup dates into ISO `YYYY-MM-DD` format.
5. Remove currency symbols and thousands separators from `total_spent`, then convert it to numeric.
6. Keep genuinely missing email/spend values null instead of inventing personal data or unsupported amounts.

## Run locally

1. Download `messy-customers-1000.csv` from the dataset page.
2. Place it at `data/raw/messy-customers-1000.csv`.
3. Install dependencies: `pip install -r requirements.txt`.
4. Run: `python scripts/clean_data.py`.

Outputs:
- `data/cleaned/cleaned_customers.csv`
- `reports/cleaning_report.md`

## Important note
The source host did not permit automated retrieval in the preparation environment. Therefore the raw CSV is not bundled and the cleaned CSV/report are generated locally after you download the source file. This keeps the work reproducible and avoids substituting fabricated records for the public dataset.

## Tools
Python 3, pandas
