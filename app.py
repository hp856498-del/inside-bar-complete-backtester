import streamlit as st
import pandas as pd

from binance_data import (
    get_top_symbols,
    get_klines,
    filter_period
)

from inside_bar import (
    find_inside_bar_signals
)

from trade_engine import (
    run_backtest
)

st.set_page_config(
    page_title="Inside Bar Backtester",
    layout="wide"
)

st.title("📈 Crypto Inside Bar Backtester")

col1, col2, col3 = st.columns(3)

with col1:

    top_n = st.selectbox(
        "Select Coins",
        [50, 100, 200, 300, 400]
    )

    timeframe = st.selectbox(
        "Timeframe",
        [
            "5m",
            "15m",
            "30m",
            "1h",
            "2h",
            "3h",
            "4h",
            "1d"
        ]
    )

with col2:

    period = st.selectbox(
        "Backtest Period",
        [
            "1 Day",
            "1 Week",
            "2 Week",
            "3 Week",
            "1 Month",
            "2 Month",
            "3 Month"
        ],
        index=4
    )

    size_percent = st.selectbox(
        "Inside Candle Size %",
        [10,20,30,40,50,60,70,80,90,100],
        index=4
    )

with col3:

    entry_mode = st.selectbox(
        "Entry Mode",
        [
            "Close",
            "10%",
            "20%",
            "30%",
            "40%",
            "50%",
            "60%",
            "70%",
            "80%",
            "90%",
            "100%"
        ]
    )

    rr = st.selectbox(
        "Risk Reward",
        [1, 1.5, 2, 2.5, 3, 4, 5, 6, 7],
        index=2
    )

if st.button("Run Backtest"):

    symbols = get_top_symbols(top_n)

    progress = st.progress(0)

    status = st.empty()

    all_trades = []

    total = len(symbols)

    for idx, symbol in enumerate(symbols):

        status.info(
            f"Processing: {symbol}"
        )

        progress.progress(
            int(
                (idx + 1)
                / total
                * 100
            )
        )

        try:

            full_df = get_klines(
                symbol,
                timeframe
            )

            if full_df.empty:
                continue

            signal_df = filter_period(
                full_df.copy(),
                period
            )

            if len(signal_df) < 10:
                continue

            signals = find_inside_bar_signals(
                signal_df,
                size_percent,
                symbol
            )

            if len(signals) == 0:
                continue

            trades = run_backtest(
                df=full_df,
                signals=signals,
                entry_mode=entry_mode,
                rr=rr
            )
            if not trades.empty:
                all_trades.append(
                trades
            )

        except Exception as e:

            st.warning(
                f"{symbol}: {e}"
                )
    progress.empty()
    status.empty()

    if len(all_trades) == 0:

        st.error(
            "No trades found."
        )

    else:

        trades_df = pd.concat(
            all_trades,
            ignore_index=True
        )
        st.write(
            trades_df["Result"].value_counts()
        )

        total_trades = len(
            trades_df[
                trades_df["Result"]
                != "REJECTED"
            ]
        )

        wins = len(
            trades_df[
                trades_df["Result"]
                == "WIN"
            ]
        )

        losses = len(
            trades_df[
                trades_df["Result"]
                == "LOSS"
            ]
        )

        rejected = len(
            trades_df[
                trades_df["Result"]
                == "REJECTED"
            ]
        )

        if total_trades > 0:

            win_rate = round(
                wins
                / total_trades
                * 100,
                2
            )

        else:

            win_rate = 0

        gross_profit = trades_df[
            trades_df["RR"] > 0
        ]["RR"].sum()

        gross_loss = abs(
            trades_df[
                trades_df["RR"] < 0
            ]["RR"].sum()
        )

        if gross_loss > 0:

            profit_factor = round(
                gross_profit
                / gross_loss,
                2
            )

        else:

            profit_factor = 0

        net_rr = round(
            trades_df["RR"].sum(),
            2
        )

        avg_rr = round(
            trades_df["RR"].mean(),
            2
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Trades",
            total_trades
        )

        c2.metric(
            "Wins",
            wins
        )

        c3.metric(
            "Losses",
            losses
        )

        c4.metric(
            "Rejected",
            rejected
        )

        c5, c6, c7, c8 = st.columns(4)

        c5.metric(
            "Win Rate %",
            f"{win_rate}%"
        )

        c6.metric(
            "Profit Factor",
            profit_factor
        )

        c7.metric(
            "Net RR",
            net_rr
        )

        c8.metric(
            "Average RR",
            avg_rr
        )
        open_trades = len(
            trades_df[
                trades_df["Result"] == "OPEN"
            ]
        )

        st.metric(
            "Open Trades",
            open_trades
        )

        st.subheader(
            "Trade Log"
        )

        trades_df = trades_df.sort_values(
            "Breakout Time",
            ascending=False
        )

        st.dataframe(
            trades_df,
            use_container_width=True
        )