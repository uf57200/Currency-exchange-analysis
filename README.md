# Major Currency Exchange Rate Analysis — ETL + EDA

A Python ETL pipeline and interactive Streamlit dashboard analyzing two years of ECB reference exchange rates retrieved through the Frankfurter API.

## Project description

We analyze how USD, EUR, GBP, JPY, CHF, AUD and CAD move over time, which are most volatile, and how they correlate. EUR is the base currency; USD, GBP, JPY, CHF, AUD and CAD are quote currencies.

**Dataset:** Frankfurter API v2, pinned to the ECB provider. The API is free to access and requires no API key. Daily observations are returned when available; weekends and ECB holidays can create calendar gaps. We report these gaps and do not fabricate rates by filling them with zero or forward-filling.

**Loading destination:** SQLite database `data/currency_rates.db`, with `currencies` and `rates` tables. SQLite is lightweight, requires no separate server, and supports SQL queries.

**EDA:** Historical trends, highest and lowest rates, volatility based on daily percentage returns, correlation matrix of daily percentage returns, outlier screening with the IQR rule, and monthly/quarterly comparisons. Visualizations include line charts, histograms/boxplots and a heatmap.

## Architecture

1. **Extract:** `requests` calls the Frankfurter v2 ECB provider endpoint.
2. **Validate:** Pydantic validates each row's date, currency codes and positive numeric rate.
3. **Transform:** Pandas parses types, removes invalid rows and duplicates, sorts observations and reports calendar gaps.
4. **Load:** SQLite stores currencies and rates with primary/foreign keys and a unique constraint.
5. **Explore:** `notebooks/eda.ipynb` and `app.py` provide EDA and an interactive dashboard.

## Run locally (Windows PowerShell)

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

The ETL script downloads approximately the last two years of available ECB-provider observations and creates `data/currency_rates.db`.

Launch the dashboard:

```powershell
streamlit run app.py
```

Launch the EDA notebook:

```powershell
jupyter notebook
```

Open `notebooks/eda.ipynb`.

## Database schema

- `currencies(code PRIMARY KEY, name)`
- `rates(id PRIMARY KEY, date, base, quote, rate, UNIQUE(date, base, quote))`

## Deploy on Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. Sign in to Streamlit Community Cloud using GitHub.
3. Create an app, select the repository and branch, and set the main file path to `app.py`.
4. Deploy. If the database is not present, use the dashboard's **Run ETL pipeline now** button to fetch and create it.

The deployed app needs outbound access to `api.frankfurter.dev` for the initial ETL run.


## Important interpretation notes

- ECB reference rates are reference values, not live executable Forex bid/ask prices.
- Weekend/holiday gaps reflect the provider's publication calendar and are not automatically data errors.
- Currency volatility is compared using standard deviation of daily percentage changes, not raw exchange-rate levels.
- Correlation is calculated between daily percentage changes. Correlation does not imply causation.


## Data source

Frankfurter API v2: https://api.frankfurter.dev/v2/providers/ECB/rates

Documentation: https://frankfurter.dev/
