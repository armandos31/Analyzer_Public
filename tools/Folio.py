import streamlit as st
import pandas as pd
import numpy as np
import sys
import os


parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from function.fun_dataset import get_downloaded_tickers, get_stock_data
from function.fun_graphs import *

def app():
    if 'isExpandedSP_folio' not in st.session_state:
        st.session_state['isExpandedSP_folio'] = True

    downloaded_tickers = get_downloaded_tickers()

    with st.expander("Stock Selection", expanded=st.session_state['isExpandedSP_folio']):

        symbols = st.multiselect('Select tickers', downloaded_tickers)

        current_year = pd.Timestamp.now().year
        years = list(range(2000, current_year + 1))
        col1, col2 = st.columns(2)
        with col1:
            start_year = st.select_slider('From', options=years, value=2015)
        with col2:
            end_year = st.select_slider('To', options=years, value=current_year)

        if st.button("Analyze", use_container_width=True, disabled=len(symbols) < 2):
            st.session_state['selected_symbols'] = symbols
            st.session_state['selected_years'] = (start_year, end_year)
            st.session_state['isExpandedSP_folio'] = False
            st.rerun()

        if len(symbols) < 2:
            st.caption("Select at least 2 tickers to analyze.")

    if 'selected_symbols' in st.session_state:
        symbols = st.session_state['selected_symbols']
        if isinstance(symbols, str):
            symbols = [symbols]

        start_year, end_year = st.session_state.get('selected_years', (2015, pd.Timestamp.now().year))

        returns_df = pd.concat(
            [get_stock_data(s)['Daily Returns'].rename(s) for s in symbols],
            axis=1
        )
        returns_df.index = pd.to_datetime(returns_df.index, utc=True)
        returns_df = returns_df[
            (returns_df.index.year >= start_year) &
            (returns_df.index.year <= end_year)
        ]
        returns_df['Cumulative Returns'] = (np.exp(returns_df[symbols].sum(axis=1).cumsum()) - 1)

        tab1, tab2 = st.tabs(["All years", "Portfolio + ticker"])

        with tab1: all_years(returns_df, 'Cumulative Returns')
        with tab2: plot_portfolio_vs_stocks(returns_df, symbols)