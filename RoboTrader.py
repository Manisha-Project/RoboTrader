
# =========================================================
# ROBOTRADER - GLOBAL STOCK SEARCH & HISTORICAL DATA
# =========================================================

import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

from datetime import date


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="RoboTrader",
    page_icon="📈",
    layout="wide"
)


# =========================================================
# HERO SECTION STYLING
# =========================================================

st.markdown("""
<style>
.stApp {
    background-color: #080D16;
    color: #FFFFFF;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.hero {
    background: linear-gradient(120deg, #111C2D, #0B1421, #102B2A);
    padding: 75px 55px;
    border-radius: 22px;
    border: 1px solid #263849;
    margin-top: 20px;
    margin-bottom: 30px;
}

.hero-tag {
    color: #00D4AA;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 3px;
}

.hero h1 {
    color: #FFFFFF;
    font-size: 55px;
    font-weight: 800;
    line-height: 1.15;
    margin-top: 22px;
    margin-bottom: 18px;
}

.hero p {
    color: #AAB8C8;
    font-size: 17px;
    line-height: 1.8;
    max-width: 650px;
}

.hero-line {
    width: 75px;
    height: 4px;
    background: #00D4AA;
    border-radius: 10px;
    margin-top: 25px;
}

.feature {
    background: #111B29;
    border: 1px solid #243448;
    border-radius: 13px;
    padding: 22px;
    min-height: 115px;
}

.feature h4 {
    color: #00D4AA;
    font-size: 15px;
    margin-bottom: 9px;
}

.feature p {
    color: #AAB8C8;
    font-size: 13px;
    margin: 0;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# HERO SECTION
# =========================================================

st.markdown("""
<div class="hero">
    <div class="hero-tag">INTELLIGENCE FOR GLOBAL MARKETS</div>
    <h1>Global Markets.<br>One Intelligence.</h1>
    <p>
        Explore international stock markets, analyse historical
        price movements, track financial performance and
        understand market trends with RoboTrader.
    </p>
    <div class="hero-line"></div>
</div>
""", unsafe_allow_html=True)


# =========================================================
# HERO FEATURE CARDS
# =========================================================

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="feature">
        <h4>GLOBAL MARKETS</h4>
        <p>Explore stocks across India, USA, UK and other supported markets.</p>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="feature">
        <h4>HISTORICAL ANALYSIS</h4>
        <p>Explore maximum available stock history and price movements.</p>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="feature">
        <h4>FINANCIAL INTELLIGENCE</h4>
        <p>Study company information, financial metrics and market trends.</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")




# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.caption(
    "RoboTrader | Global Stock Market Explorer"
)
