import pandas as pd


def calculate_entry(side, mother, breakout, entry_mode):

    if entry_mode == "Close":
        return breakout["breakout_close"]

    pct = float(
        entry_mode.replace("%", "")
    ) / 100

    if side == "BUY":

        pattern_low = mother["low"]
        pattern_high = breakout["breakout_high"]

        return pattern_low + (
            pattern_high - pattern_low
        ) * pct

    else:

        pattern_high = mother["high"]
        pattern_low = breakout["breakout_low"]

        return pattern_high - (
            pattern_high - pattern_low
        ) * pct


def calculate_tp(side, entry, sl, rr):

    risk = abs(entry - sl)

    if side == "BUY":
        return entry + risk * rr

    return entry - risk * rr


def get_trade_result(
    df,
    start_index,
    side,
    sl,
    tp
):

    # Entry candle ke baad wali candle se check
    for i in range(start_index + 1, len(df)):

        candle = df.iloc[i]

        high = float(candle["high"])
        low = float(candle["low"])

        if side == "BUY":

            if low <= sl:
                return "LOSS", candle["time_ist"]

            if high >= tp:
                return "WIN", candle["time_ist"]

        else:

            if high >= sl:
                return "LOSS", candle["time_ist"]

            if low <= tp:
                return "WIN", candle["time_ist"]

    return "OPEN", None


def run_backtest(
    df,
    signals,
    entry_mode="Close",
    rr=2
):

    trades = []

    for _, signal in signals.iterrows():

        side = signal["side"]
        coin = signal["coin"]

        breakout_time = signal["breakout_time"]

        breakout_idx_list = df.index[
            df["time_ist"] == breakout_time
        ].tolist()

        if len(breakout_idx_list) == 0:
            continue

        breakout_idx = breakout_idx_list[0]

        mother = {
            "high": signal["mother_high"],
            "low": signal["mother_low"]
        }

        entry = calculate_entry(
            side,
            mother,
            signal,
            entry_mode
        )

        if entry_mode == "Close":

            entry_time = breakout_time
            entry_idx = breakout_idx

        else:

            entry_found = False

            for i in range(
                breakout_idx + 1,
                min(breakout_idx + 6, len(df))
            ):

                candle = df.iloc[i]

                if (
                    candle["low"]
                    <= entry
                    <= candle["high"]
                ):

                    entry_found = True
                    entry_time = candle["time_ist"]
                    entry_idx = i
                    break

            if not entry_found:

                trades.append({

                    "Coin": coin,
                    "Side": side,
                    "Breakout Time": breakout_time,
                    "Result": "REJECTED",
                    "RR": 0

                })

                continue

        if side == "BUY":
            sl = mother["low"]
        else:
            sl = mother["high"]

        if abs(entry - sl) <= 0:
            continue

        tp = calculate_tp(
            side,
            entry,
            sl,
            rr
        )

        result, exit_time = get_trade_result(
            df,
            entry_idx,
            side,
            sl,
            tp
        )

        rr_value = 0

        if result == "WIN":
            rr_value = rr

        elif result == "LOSS":
            rr_value = -1

        trades.append({

            "Coin": coin,
            "Side": side,
            "Breakout Time": breakout_time,
            "Entry Time": entry_time,
            "Entry": round(entry, 6),
            "SL": round(sl, 6),
            "TP": round(tp, 6),
            "Exit Time": exit_time,
            "Result": result,
            "RR": rr_value

        })

    return pd.DataFrame(trades)