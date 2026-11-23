from datetime import date
from dateutil.relativedelta import relativedelta

BASE_URL = "https://api.frankfurter.dev/v2/providers/ECB/rates"
BASE_CURRENCY = "EUR"
QUOTE_CURRENCIES = ["USD", "GBP", "JPY", "CHF", "AUD", "CAD"]
ALL_CURRENCIES = [BASE_CURRENCY, *QUOTE_CURRENCIES]
END_DATE = date.today()
START_DATE = END_DATE - relativedelta(years=2)
DB_PATH = "data/currency_rates.db"
