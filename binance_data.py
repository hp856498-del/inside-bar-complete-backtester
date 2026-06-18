import requests
import pandas as pd
import pytz
from datetime import datetime, timedelta

BASE_URL = "https://fapi.binance.com"

IST = pytz.timezone("Asia/Kolkata")


def get_top_symbols(top_n=50):

    try:

        exchange_info = requests.get(
            f"{BASE_URL}/fapi/v1/exchangeInfo",
            timeout=10
        ).json()

        tickers = requests.get(
            f"{BASE_URL}/fapi/v1/ticker/24hr",
            timeout=10
        ).json()

    except:
        return []

    valid_symbols = {
        s["symbol"]
        for s in exchange_info["symbols"]
        if s["contractType"] == "PERPETUAL"
        and s["quoteAsset"] == "USDT"
        and s["status"] == "TRADING"
    }

    data = []

    for t in tickers:

        symbol = t["symbol"]

        if symbol not in valid_symbols:
            continue

        try:
            volume = float(t["quoteVolume"])
        except:
            volume = 0

        data.append((symbol, volume))

    data = sorted(
        data,
        key=lambda x: x[1],
        reverse=True
    )

    return [x[0] for x in data[:top_n]]


def get_klines(
    symbol,
    interval="1h",
    limit=1500
):

    url = f"{BASE_URL}/fapi/v1/klines"

    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": min(limit, 1500)
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        data = response.json()

    except:
        return pd.DataFrame()

    if (
        not isinstance(data, list)
        or len(data) == 0
    ):
        return pd.DataFrame()

    df = pd.DataFrame(data)

    df = df.iloc[:, :6]

    df.columns = [
        "open_time",
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    for col in [
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]:
        df[col] = pd.to_numeric(df[col])

    df["open_time"] = pd.to_datetime(
        df["open_time"],
        unit="ms",
        utc=True
    )

    df["time_ist"] = (
        df["open_time"]
        .dt.tz_convert(IST)
    )

    return df


def filter_period(df, period):

    now = datetime.now(IST)

    if period == "1 Day":
        start = now - timedelta(days=1)

    elif period == "1 Week":
        start = now - timedelta(weeks=1)

    elif period == "2 Week":
        start = now - timedelta(weeks=2)

    elif period == "3 Week":
        start = now - timedelta(weeks=3)

    elif period == "1 Month":
        start = now - timedelta(days=30)

    elif period == "2 Month":
        start = now - timedelta(days=60)

    elif period == "3 Month":
        start = now - timedelta(days=90)

    else:
        return df

    return df[
        df["time_ist"] >= start
    ].copy()