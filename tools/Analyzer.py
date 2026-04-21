import pandas as pd
import streamlit as st
from streamlit_option_menu import option_menu
import sys
import os
from sklearn.preprocessing import StandardScaler, MinMaxScaler

# Add parent directory to sys.path so we can import from the 'function' folder
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from function.fun_analyzer import *
from function.fun_graphs import *
from function.fun_dataset import *

def app():
    if 'isExpandedSP' not in st.session_state:
        st.session_state['isExpandedSP'] = True

    downloaded_tickers = get_downloaded_tickers()

    with st.expander("Stock Selection", expanded=st.session_state['isExpandedSP']):

        symbol = st.selectbox('Select ticker', downloaded_tickers)

        current_year = pd.Timestamp.now().year
        years = list(range(2000, current_year + 1))
        col1, col2 = st.columns(2)
        with col1: start_year = st.select_slider('From', options=years, value=2015)
        with col2: end_year = st.select_slider('To', options=years, value=current_year)
        col3, col4 = st.columns(2)
        with col3: genere = st.radio("Select normalization function:", ('StandardScaler', 'MinMaxScaler'))
        with col4: period = st.slider('Select the rolling period value:', 2, 365, 84)
        scaler = StandardScaler() if genere == 'StandardScaler' else MinMaxScaler()
        st.session_state['scaler'] = scaler
        st.session_state['period'] = period

        if st.button("Analyze", use_container_width=True):
            st.session_state['selected_symbol'] = symbol
            st.session_state['selected_years_analyzer'] = (start_year, end_year)
            st.session_state['isExpandedSP'] = False
            st.rerun()

    if 'selected_symbol' in st.session_state:
        symbol = st.session_state['selected_symbol']
        start_year, end_year = st.session_state.get('selected_years_analyzer', (2015, pd.Timestamp.now().year))

        raw_data = get_stock_data(symbol)
        raw_data.index = pd.to_datetime(raw_data.index, utc=True)
        raw_data = raw_data[(raw_data.index.year >= start_year) & (raw_data.index.year <= end_year)]

        data, div_df, div_df_normalized = prepare_analysis_data(
            raw_data, scaler, period
        )

        menu = option_menu(
            menu_title=None,
            options=["C/O/H/L", "Return", "Seasonality", "Volatility", "Volume", "Correlations", "Option"],
            icons=[" ", " ", " ", " ", " ", " ", " "],
            menu_icon="cast",
            default_index=0,
            orientation="horizontal",
            key="main_menu"
        )


        ## C/O/H/L SECTION ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        if menu == 'C/O/H/L':

            tab1, tab2, tab3 = st.tabs(["All years", "Separate years", "Average years"])

            # FULL HISTORY
            with tab1:
                option = st.selectbox("Select metric for the entire historical range",
                    ("Close", "Open", "High", "Low"),)
                all_years(data, option)

            # DIVIDED YEARS + NORM
            with tab2:
                option2 = st.selectbox("Select metric for separate years",
                    ("Close", "Open", "High", "Low"))
                col1, col2 = st.columns(2, gap="small")
                with col1:
                    years_divided(div_df[option2], " ")
                with col2:
                    years_divided(div_df_normalized[option2], "Normalized")

            # LAST YEARS AVERAGES COMPARISON + NORM
            with tab3:
                option3 = st.selectbox("Select metric for analysis",
                        ("Close", "Open", "High", "Low"))
                col3, col4 = st.columns(2, gap="small")
                with col3:
                    summary_medie = calculate_averages(div_df[option3])
                    average_plot(summary_medie, " ")
                with col4:
                    summary_medie = calculate_averages(div_df_normalized[option3])
                    average_plot(summary_medie, "Normalized")



        ## RETURN SECTION ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        if menu == 'Return':

            tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["All years", "Separate years", "Average years", "BarChart", "Distribution", "KS Test"])

            # FULL HISTORY
            with tab1:
                option = st.selectbox("Select metric for the entire historical range",
                    ("Cumulative Returns", "Daily Returns",))
                all_years(data, option)

            # DIVIDED YEARS + NORM
            with tab2:
                option2 = st.selectbox("Select metric for separate years",
                    ("Cumulative Rreturns Y", "Daily Returns"))
                col1, col2 = st.columns(2, gap="small")
                with col1:
                    years_divided(div_df[option2], " ")
                with col2:
                    years_divided(div_df_normalized[option2], "Normalized")

            # LAST YEARS AVERAGES COMPARISON + NORM
            with tab3:
                option3 = st.selectbox("Select metric for analysis",
                        ("Cumulative Rreturns Y", "Daily Returns"))
                col3, col4 = st.columns(2, gap="small")
                with col3:
                    summary_medie = calculate_averages(div_df[option3])
                    average_plot(summary_medie, " ")
                with col4:
                    summary_medie = calculate_averages(div_df_normalized[option3])
                    average_plot(summary_medie, "Normalized")

            # RETURNS BARCHART
            with tab4:
                ret_Annual = calc_annual_return(data, 'Daily Returns')
                ret_Month = calc_month_return(data)
                ret_Sett = calc_sett_return(data)
                ret_ggMonth = calc_dayMonth_return(data, 'Daily Returns')
                col1, col2 = st.columns(2, gap="small")
                with col1: plot_bar_chart(ret_Annual, 'Daily Returns', 'Annual Returns')
                with col2: plot_bar_chart(ret_Month, 'Daily Returns', 'Monthly Returns')
                col3, col4 = st.columns(2, gap="small")
                with col3: plot_bar_chart(ret_Sett, 'Daily Returns', 'Returns by day of the week')
                with col4: plot_bar_chart(ret_ggMonth, 'Daily Returns', 'Returns for each day of the month')

            # NORMAL DISTRIBUTION
            with tab5:
                mu, sigma = calc_normal_distribution(data, 'Daily Returns')
                col1, col2, col3 = st.columns(3, gap="small")
                with col1: plot_normal_distribution(mu, sigma, data, 'Daily Returns')
                with col2: plot_qqPlot(data, 'Daily Returns')
                with col3: plot_figBox(data, 'Daily Returns')

            # KS TEST
            with tab6:
                test_stat, p_value = calc_KS_test(data, 'Daily Returns', mu, sigma)
                plot_KS_results(p_value, symbol, test_stat)



        ### SEASONALITY SECTION +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        if menu == 'Seasonality':
            option = st.selectbox("Select metric for the entire historical range",
                ("Close", "Volatility", "Volume", "Open", "High", "Low"),)

            trend, seasonal, residual, normalized_data, avg_normData = render_seasonality(data, option, scaler, period)

            tab1, tab2, tab3 = st.tabs(["Separate years", "Average years", "Distribution"])

            # DIVIDED YEARS + NORM
            with tab1: years_divided(normalized_data, " ")
            # FULL HISTORY
            with tab2: average_plot(avg_normData, "")

            with tab3: seasonality(data, option, trend, seasonal, residual)

        ### VOLATILITY SECTION +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        if menu == 'Volatility':
            tab1, tab2, tab3, tab4 = st.tabs(["All years", "Separate years", "Average years", "Distribution"])

            # FULL HISTORY
            with tab1:
                all_years(data, "Volatility")

            # DIVIDED YEARS + NORM
            with tab2:
                col1, col2 = st.columns(2, gap="small")
                with col1:
                    years_divided(div_df["Volatility"], " ")
                with col2:
                    years_divided(div_df_normalized["Volatility"], "Normalized")

            # LAST YEARS AVERAGES COMPARISON + NORM
            with tab3:
                col3, col4 = st.columns(2, gap="small")
                with col3:
                    summary_medie = calculate_averages(div_df["Volatility"])
                    average_plot(summary_medie, " ")
                with col4:
                    summary_medie = calculate_averages(div_df_normalized["Volatility"])
                    average_plot(summary_medie, "Normalized")

            # NORMAL DISTRIBUTION
            with tab4:
                mu, sigma = calc_normal_distribution(data, 'Volatility')
                col1, col2 = st.columns(2, gap="small")
                with col1: plot_normal_distribution(mu, sigma, data, 'Volatility')
                with col2: plot_qqPlot(data, 'Volatility')



        ### VOLUME SECTION +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        if menu == 'Volume':

            tab1, tab2, tab3, tab4, tab5 = st.tabs(["All years", "Separate years", "Average years", "BarChart", "Distribution"])

            # FULL HISTORY
            with tab1:
                all_years(data, "Volume")

            # DIVIDED YEARS + NORM
            with tab2:
                col1, col2 = st.columns(2, gap="small")
                with col1:
                    years_divided(div_df["Volume"], " ")
                with col2:
                    years_divided(div_df_normalized["Volume"], "Normalized")

            # LAST YEARS AVERAGES COMPARISON + NORM
            with tab3:
                col3, col4 = st.columns(2, gap="small")
                with col3:
                    summary_medie = calculate_averages(div_df["Volume"])
                    average_plot(summary_medie, " ")
                with col4:
                    summary_medie = calculate_averages(div_df_normalized["Volume"])
                    average_plot(summary_medie, "Normalized")

            # VOLUME BARCHART
            with tab4:
                ret_Annual = calc_annual_return(data, 'Volume')
                ret_Month = calc_month_return(data)
                ret_Sett = calc_sett_return(data)
                ret_ggMonth = calc_dayMonth_return(data, 'Volume')
                col1, col2 = st.columns(2, gap="small")
                with col1: plot_bar_chart(ret_Annual, 'Volume', 'Annual Volume')
                with col2: plot_bar_chart(ret_Month, 'Volume', 'Monthly Volume')
                col3, col4 = st.columns(2, gap="small")
                with col3: plot_bar_chart(ret_Sett, 'Volume', 'Volume by day of the week')
                with col4: plot_bar_chart(ret_ggMonth, 'Volume', 'Volume for each day of the month')

            # DISTRIBUTION
            with tab5:
                mu, sigma = calc_normal_distribution(data, 'Volume')
                col1, col2 = st.columns(2, gap="small")
                with col1: plot_normal_distribution(mu, sigma, data, 'Volume')
                with col2: plot_qqPlot(data, 'Volume')



        ### CORRELATION SECTION +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        if menu == 'Correlations':
            corr_data = data[['Close', 'Volume', 'Daily Returns', 'Volatility']].copy()
            for col in corr_data.columns:
                corr_data[col] = normalizzatore(corr_data[col], scaler)
            # RESAMPLING
            corr_Dayli = corr_data.resample('D').sum()
            corr_Week = corr_data.resample('7D').sum()
            corr_Month = corr_data.resample('ME').sum()
            corr_Years = corr_data.resample('YE').sum()

            col1, col2 = st.columns(2)
            with col1: display_correlations(corr_Dayli, corr_Week, corr_Month, corr_Years)

        ### OPTIONS SECTION +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        if menu == 'Option':
            try:
                df_Option = options_chain2(symbol)
                df_Option['expirationDate'] = pd.to_datetime(df_Option['expirationDate']).dt.date
                df_Option.set_index('expirationDate', inplace=True)

                # Expiry slider
                min_date, max_date = df_Option.index.min(), df_Option.index.max()
                start_date, end_date = st.slider(
                    "Expiry Range", min_value=min_date, max_value=max_date, value=(min_date, max_date)
                )
                df_Option = df_Option.loc[start_date:end_date].fillna(0)

                # Aggregated data for volume and open interest
                daily_Volume = (
                    df_Option.groupby([df_Option.index, 'strike'])[['volume', 'openInterest', 'CALL']]
                    .sum().reset_index().set_index('expirationDate')
                )
                df_calls = daily_Volume[daily_Volume['CALL'] == True]
                df_puts = daily_Volume[daily_Volume['CALL'] == False]

                # Filtered IV
                iv_mask = df_Option['impliedVolatility'] > 0.01
                df_iv = df_Option.loc[iv_mask, ['impliedVolatility', 'strike', 'CALL']].sort_values('strike')

                tab_vol, tab_oi, tab_iv, tab_surf = st.tabs(["Volume", "Open Interest", "Implied Volatility", "Volatility Surface"])

                with tab_vol:
                    selected_vol = st.selectbox('View', ['Combined', 'Call', 'Put'], key='sel_vol', label_visibility='collapsed')
                    if selected_vol == 'Combined':
                        display_combined(daily_Volume, 'volume', 'Put/Call Combined Volume')
                    elif selected_vol == 'Call':
                        display_combined(df_calls, 'volume', 'Call Volume')
                    else:
                        display_combined(df_puts, 'volume', 'Put Volume')

                with tab_oi:
                    selected_oi = st.selectbox('View', ['Combined', 'Call', 'Put'], key='sel_oi', label_visibility='collapsed')
                    if selected_oi == 'Combined':
                        display_combined(daily_Volume, 'openInterest', 'Put/Call Combined Open Interest')
                    elif selected_oi == 'Call':
                        display_combined(df_calls, 'openInterest', 'Call Open Interest')
                    else:
                        display_combined(df_puts, 'openInterest', 'Put Open Interest')

                with tab_iv:
                    selected_iv = st.selectbox('View', ['Combined', 'Call', 'Put'], key='sel_iv', label_visibility='collapsed')
                    if selected_iv == 'Combined':
                        display_Option(df_iv, 'Implied Volatility / Strike Price')
                    elif selected_iv == 'Call':
                        display_Option(df_iv[df_iv['CALL'] == True], 'Call Implied Volatility / Strike Price')
                    else:
                        display_Option(df_iv[df_iv['CALL'] == False], 'Put Implied Volatility / Strike Price')

                with tab_surf:
                    display_volatility_surface(df_Option, symbol)

            except ValueError as e:
                st.error(f"⚠️ {e}")
