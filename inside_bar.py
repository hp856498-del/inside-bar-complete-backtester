import pandas as pd


def find_inside_bar_signals(
    df,
    size_percent=100,
    symbol=""
):

    signals = []

    for i in range(2, len(df)):

        mother = df.iloc[i - 2]
        inside = df.iloc[i - 1]
        breakout = df.iloc[i]

        # Inside Bar Condition
        if (
            inside["high"] <= mother["high"]
            and inside["low"] >= mother["low"]
        ):

            mother_range = (
                mother["high"]
                - mother["low"]
            )

            inside_range = (
                inside["high"]
                - inside["low"]
            )

            if mother_range <= 0:
                continue

            inside_pct = (
                inside_range
                / mother_range
            ) * 100

            # Size Filter
            if inside_pct > size_percent:
                continue

            # BUY Breakout
            if breakout["close"] > mother["high"]:

                signals.append({

                    "coin": symbol,

                    "side": "BUY",

                    "breakout_time":
                        breakout["time_ist"],

                    "mother_high":
                        mother["high"],

                    "mother_low":
                        mother["low"],

                    "breakout_high":
                        breakout["high"],

                    "breakout_low":
                        breakout["low"],

                    "breakout_close":
                        breakout["close"]
                })

            # SELL Breakout
            elif breakout["close"] < mother["low"]:

                signals.append({

                    "coin": symbol,

                    "side": "SELL",

                    "breakout_time":
                        breakout["time_ist"],

                    "mother_high":
                        mother["high"],

                    "mother_low":
                        mother["low"],

                    "breakout_high":
                        breakout["high"],

                    "breakout_low":
                        breakout["low"],

                    "breakout_close":
                        breakout["close"]
                })

    return pd.DataFrame(signals)