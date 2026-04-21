import streamlit as st
import pandas as pd
import sys
import os

parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from function.fun_dataset import get_downloaded_tickers, get_stock_data

def app():
    st.title("Dataset Management")
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Downloaded Stocks 📂")
        tickers = get_downloaded_tickers()
        if tickers:
            df_tickers = pd.DataFrame(tickers, columns=["Ticker Symbol"])
            st.dataframe(df_tickers, use_container_width=True, hide_index=True)
            st.info(f"Total downloaded stocks: **{len(tickers)}**")
        else:
            st.warning("No stocks downloaded yet. Please add a new ticker to download data.")

    with col2:
        st.subheader("Download New Stock 📥")
        new_ticker = st.text_input("Enter Ticker symbol (e.g. MSFT, GOOGL):", key="new_ticker_input").upper().strip()
        
        if st.button("Download"):
            if new_ticker:
                if new_ticker in tickers:
                    st.warning(f"**{new_ticker}** is already downloaded and present in the dataset.")
                else:
                    with st.spinner(f"Downloading historical data for {new_ticker}..."):
                        try:
                            # get_stock_data will download and save it if it doesn't exist
                            data = get_stock_data(new_ticker)
                            if not data.empty:
                                st.success(f"Successfully downloaded data for **{new_ticker}**!")
                                st.rerun() # Refresh the app to show the new ticker in col1
                            else:
                                st.error(f"Could not find data for **{new_ticker}**. Please check the ticker symbol.")
                        except Exception as e:
                            st.error(f"An error occurred: {e}")
            else:
                st.warning("Please enter a valid Ticker symbol before clicking Download.")