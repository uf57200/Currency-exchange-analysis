import requests
from src.config import BASE_URL, BASE_CURRENCY, QUOTE_CURRENCIES, START_DATE, END_DATE

def fetch_rates(start_date=START_DATE, end_date=END_DATE):
    """Extract ECB-provider daily reference rates from Frankfurter v2."""
    params = {
        "from": start_date.isoformat(),
        "to": end_date.isoformat(),
        "base": BASE_CURRENCY,
        "quotes": ",".join(QUOTE_CURRENCIES),
    }
    response = requests.get(BASE_URL, params=params, timeout=60)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list):
        raise ValueError("Unexpected API response: expected a list of rate records")
    if not payload:
        raise ValueError("The API returned no observations for the requested period")
    print(f"Extracted {len(payload):,} raw observations from Frankfurter ECB provider.")
    return payload
