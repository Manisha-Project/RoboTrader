
# =========================================================
# ROBOTRADER - GLOBAL STOCK SEARCH & HISTORICAL DATA
# =========================================================

import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

from datetime import date


# =========================================================
# PAGE TITLE
# =========================================================

st.title("Global Stock Explorer")

st.write(
    "Search international stocks and explore their "
    "maximum available historical market data."
)

st.markdown("---")


# =========================================================
# STOCK SEARCH FUNCTION
# =========================================================

@st.cache_data(ttl=300, show_spinner=False)
def search_stocks(query):

    search = yf.Search(
        query,
        max_results=15,
        news_count=0,
        lists_count=0
    )

    return search.quotes


# =========================================================
# HISTORICAL DATA FUNCTION
# =========================================================

@st.cache_data(ttl=600, show_spinner=False)
def fetch_history(symbol):

    stock = yf.Ticker(symbol)

    history = stock.history(
        period="max",
        interval="1d",
        auto_adjust=False,
        actions=True
    )

    return history


# =========================================================
# COMPANY INFORMATION FUNCTION
# =========================================================

@st.cache_data(ttl=600, show_spinner=False)
def fetch_company_info(symbol):

    stock = yf.Ticker(symbol)

    try:
        return stock.info or {}
    except Exception:
        return {}


# =========================================================
# SEARCH SECTION
# =========================================================

st.header("Search Global Stocks")

with st.form("global_stock_search"):

    search_query = st.text_input(
        "Company Name or Stock Ticker",
        placeholder="Example: Apple, Tesla, Reliance, TCS, NVIDIA"
    )

    search_button = st.form_submit_button(
        "Search Stocks",
        type="primary"
    )


# =========================================================
# SEARCH RESULTS
# =========================================================

if search_button:

    if not search_query.strip():

        st.warning("Please enter a company name or ticker.")

    else:

        try:

            with st.spinner("Searching global markets..."):

                results = search_stocks(search_query.strip())

            if not results:

                st.warning("No matching stocks found.")

            else:

                stock_options = {}

                for item in results:

                    symbol = item.get("symbol")

                    if not symbol:
                        continue

                    name = item.get(
                        "longname",
                        item.get("shortname", symbol)
                    )

                    exchange = item.get(
                        "exchDisp",
                        item.get("exchange", "Exchange unavailable")
                    )

                    quote_type = item.get("quoteType", "")

                    # Keep equities only in this stock search
                    if quote_type and quote_type.upper() not in [
                        "EQUITY",
                        "ETF"
                    ]:
                        continue

                    label = f"{name} | {symbol} | {exchange}"

                    stock_options[label] = symbol

                if stock_options:

                    selected_label = st.selectbox(
                        "Select the correct company",
                        list(stock_options.keys())
                    )

                    selected_symbol = stock_options[selected_label]

                    st.session_state["selected_global_stock"] = (
                        selected_symbol
                    )

                    st.success(
                        f"Selected stock: {selected_symbol}"
                    )

                else:

                    st.warning(
                        "No stock results found. Try another search."
                    )

        except Exception as e:

            st.error(f"Stock search failed: {e}")


# =========================================================
# MANUAL TICKER OPTION
# =========================================================

st.markdown("---")

st.subheader("Or Enter a Ticker Directly")

manual_ticker = st.text_input(
    "Yahoo Finance Ticker",
    placeholder="Example: AAPL, TCS.NS, VOD.L, SAP.DE"
)

if st.button("Use This Ticker"):

    if manual_ticker.strip():

        st.session_state["selected_global_stock"] = (
            manual_ticker.strip().upper()
        )

    else:

        st.warning("Enter a ticker first.")


# =========================================================
# SELECTED STOCK
# =========================================================

selected_symbol = st.session_state.get(
    "selected_global_stock"
)

if selected_symbol:

    st.markdown("---")

    st.header(f"Historical Data: {selected_symbol}")

    # =====================================================
    # FETCH MAXIMUM AVAILABLE HISTORY
    # =====================================================

    try:

        with st.spinner(
            f"Fetching maximum available history for {selected_symbol}..."
        ):

            full_history = fetch_history(selected_symbol)

            info = fetch_company_info(selected_symbol)

        if full_history.empty:

            st.error(
                "No historical data available for this ticker."
            )

            st.stop()

        # Handle multi-level columns
        if isinstance(full_history.columns, pd.MultiIndex):

            full_history.columns = (
                full_history.columns.get_level_values(0)
            )

        # =================================================
        # AVAILABLE DATE INFORMATION
        # =================================================

        first_available_date = full_history.index.min().date()

        last_available_date = full_history.index.max().date()

        st.subheader("Available Historical Period")

        a, b = st.columns(2)

        a.metric(
            "Earliest Available Data",
            str(first_available_date)
        )

        b.metric(
            "Latest Available Data",
            str(last_available_date)
        )

        st.caption(
            "The dates above reflect the data returned by Yahoo Finance."
        )

        # =================================================
        # CUSTOM DATE FILTER
        # =================================================

        st.markdown("---")

        st.subheader("Choose Your Historical Date Range")

        col1, col2, col3 = st.columns([1, 1, 1])

        with col1:

            start_date = st.date_input(
                "Start Date",
                value=first_available_date,
                min_value=first_available_date,
                max_value=last_available_date,
                key="global_start_date"
            )

        with col2:

            end_date = st.date_input(
                "End Date",
                value=last_available_date,
                min_value=first_available_date,
                max_value=last_available_date,
                key="global_end_date"
            )

        with col3:

            interval = st.selectbox(
                "Data Interval",
                ["Daily", "Weekly", "Monthly"]
            )

        if start_date > end_date:

            st.error("Start date must be before end date.")

            st.stop()

        # =================================================
        # FILTER HISTORICAL DATA
        # =================================================

        filtered_history = full_history.loc[
            (full_history.index.date >= start_date) &
            (full_history.index.date <= end_date)
        ].copy()

        if interval == "Weekly":

            filtered_history = filtered_history.resample("W").agg({
                "Open": "first",
                "High": "max",
                "Low": "min",
                "Close": "last",
                "Volume": "sum",
                "Dividends": "sum",
                "Stock Splits": "sum"
            })

            filtered_history = filtered_history.dropna(
                subset=["Close"]
            )

        elif interval == "Monthly":

            filtered_history = filtered_history.resample("ME").agg({
                "Open": "first",
                "High": "max",
                "Low": "min",
                "Close": "last",
                "Volume": "sum",
                "Dividends": "sum",
                "Stock Splits": "sum"
            })

            filtered_history = filtered_history.dropna(
                subset=["Close"]
            )

        if filtered_history.empty:

            st.warning(
                "No trading data is available in the selected date range."
            )

            st.stop()

        # =================================================
        # COMPANY INFORMATION
        # =================================================

        st.markdown("---")

        st.header("Company Information")

        st.subheader(
            info.get("longName", selected_symbol)
        )

        st.write(
            info.get(
                "longBusinessSummary",
                "Company description unavailable."
            )
        )

        c1, c2, c3 = st.columns(3)

        c1.write(
            "**Sector:** " + str(info.get("sector", "N/A"))
        )

        c2.write(
            "**Industry:** " + str(info.get("industry", "N/A"))
        )

        c3.write(
            "**Currency:** " + str(info.get("currency", "N/A"))
        )

        # =================================================
        # FINANCIAL METRICS
        # =================================================

        st.markdown("---")

        st.header("Financial Metrics")

        def format_value(value):

            try:

                if value is None or pd.isna(value):
                    return "N/A"

                return f"{value:,.2f}"

            except (TypeError, ValueError):

                return "N/A"

        m1, m2, m3, m4 = st.columns(4)

        m1.metric(
            "Market Cap",
            format_value(info.get("marketCap"))
        )

        m2.metric(
            "Beta",
            format_value(info.get("beta"))
        )

        m3.metric(
            "EPS",
            format_value(info.get("trailingEps"))
        )

        m4.metric(
            "P/E Ratio",
            format_value(info.get("trailingPE"))
        )

        # =================================================
        # STOCK PRICE CHART
        # =================================================

        st.markdown("---")

        st.header("Historical Stock Price")

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=filtered_history.index,
                y=filtered_history["Close"],
                mode="lines",
                name="Closing Price",
                line=dict(
                    color="#00D4AA",
                    width=2
                )
            )
        )

        fig.update_layout(
            title=f"{selected_symbol} Closing Price",
            xaxis_title="Date",
            yaxis_title=f"Price ({info.get('currency', '')})",
            template="plotly_dark",
            height=500,
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # =================================================
        # TRADING VOLUME
        # =================================================

        st.markdown("---")

        st.header("Trading Volume")

        volume_fig = go.Figure()

        volume_fig.add_trace(
            go.Bar(
                x=filtered_history.index,
                y=filtered_history["Volume"],
                name="Volume"
            )
        )

        volume_fig.update_layout(
            title=f"{selected_symbol} Trading Volume",
            xaxis_title="Date",
            yaxis_title="Volume",
            template="plotly_dark",
            height=400
        )

        st.plotly_chart(
            volume_fig,
            use_container_width=True
        )

        # =================================================
        # STOCK SUMMARY
        # =================================================

        st.markdown("---")

        st.header("Stock Price Summary")

        s1, s2, s3 = st.columns(3)

        s1.metric(
            "Latest Closing Price",
            format_value(filtered_history["Close"].iloc[-1])
        )

        s2.metric(
            "Highest Price",
            format_value(filtered_history["High"].max())
        )

        s3.metric(
            "Lowest Price",
            format_value(filtered_history["Low"].min())
        )

        # =================================================
        # HISTORICAL DATA TABLE
        # =================================================

        st.markdown("---")

        st.header("Historical Market Data")

        st.write(
            f"Total records: {len(filtered_history):,}"
        )

        st.dataframe(
            filtered_history,
            use_container_width=True
        )

        # =================================================
        # DOWNLOAD CSV
        # =================================================

        csv_data = filtered_history.to_csv().encode("utf-8")

        st.download_button(
            "Download Historical Data CSV",
            data=csv_data,
            file_name=f"{selected_symbol}_historical_data.csv",
            mime="text/csv"
        )

        st.success(
            f"Historical analysis completed for {selected_symbol}."
        )

    except Exception as e:

        st.error(
            f"Unable to load stock data: {e}"
        )


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.caption(
    "RoboTrader | Global Stock Market Explorer"
)
