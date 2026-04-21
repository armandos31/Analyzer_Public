import pandas as pd
import yfinance as yf
import streamlit as st
from scipy.stats import kstest
from statsmodels.tsa.seasonal import seasonal_decompose



### SEZIONE GENERALI ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def normalizzatore(data, scaler):
    if isinstance(data, pd.DataFrame):
        data = data.bfill()
        data[:] = scaler.fit_transform(data)
        return data
    else:  # Series
        data = data.bfill()
        return scaler.fit_transform(data.values.reshape(-1, 1))

def calculate_averages(data):
    """
    Prende un DataFrame (Righe: MM/DD, Colonne: Anni) o una Series e
    restituisce un DataFrame con le colonne: Current, Last 5y, ..., All Time.
    """
    if isinstance(data, pd.Series):
        data = data.to_frame()

    periods = {
        'Last 5y': 5, 'Last 10y': 10, 'Last 15y': 15,
        'Last 20y': 20, 'Last 30y': 30
    }

    summary = data.iloc[:, -1:].copy()
    summary.columns = ['Current']

    for label, years in periods.items():
        subset = data.iloc[:, -(years + 1):-1]
        if not subset.empty:
            summary[label] = subset.mean(axis=1)

    summary['All Time'] = data.iloc[:, :-1].mean(axis=1)

    return summary

def divisore_anni(data, col):
    """Pivot data by MM/DD (rows) and year (columns)."""
    anni_divisi = data.pivot_table(values=col, index=data.index.strftime('%m/%d'), columns=data.index.year)
    return anni_divisi.bfill()

def prepare_analysis_data(data, scaler, period):
    """Prepare volatility, yearly splits and normalized versions from enriched stock data."""
    data = data.copy()
    data['Volatility'] = data['Daily Returns'].rolling(window=period).std()

    metrics = ["Close", "Volatility", "Volume", "Cumulative Rreturns Y", "Daily Returns", "Low", "High", "Open"]
    div_df = {col: divisore_anni(data, col) for col in metrics}
    div_df_normalized = {col: normalizzatore(df.copy(), scaler) for col, df in div_df.items()}

    return data, div_df, div_df_normalized

def calc_annual_return(data, nameCol):
    return data.groupby(data.index.year)[nameCol].sum()

def calc_month_return(data):
    corr_Month = data.resample('ME').sum()
    mesi = ['January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December']
    mensile = corr_Month.groupby(corr_Month.index.strftime('%B')).sum()
    return mensile.reindex(mesi, axis=0)

def calc_sett_return(data):
    days = {0: 'Monday', 1: 'Tuesday', 2: 'Wednesday', 3: 'Thursday', 4: 'Friday', 5: 'Saturday', 6: 'Sunday'}
    settimanale = data.groupby(data.index.dayofweek).sum()
    settimanale.index = settimanale.index.map(days)
    return settimanale

def calc_dayMonth_return(data, nameCol):
    return data.groupby(data.index.day)[nameCol].sum()

def calc_normal_distribution(data, nameCol):
    mu = data[nameCol].mean()
    sigma = data[nameCol].std()
    return mu, sigma
### +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++



### SEZIONE STAGIONALITA' +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def decompose_time_series(data, period, nameCol):
    ts_decompose = seasonal_decompose(x=data[nameCol].dropna(), model='additive', period=period)
    return ts_decompose.trend, ts_decompose.seasonal, ts_decompose.resid

def render_seasonality(data, col, scaler, period):
    trend, seasonal, residual = decompose_time_series(data, period, col)
    newDF = seasonal.to_frame()
    anni_divisi = divisore_anni(newDF, 'seasonal')
    normalized_data = normalizzatore(anni_divisi, scaler)
    avg_normData = calculate_averages(normalized_data)
    return trend, seasonal, residual, normalized_data, avg_normData
### +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++



### SEZIONE RITORNI +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def calc_KS_test(data, nameCol, mu, sigma):
    test_stat, p_value = kstest(data[nameCol], 'norm', args=(mu, sigma))
    return test_stat, p_value
### +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++



### SEZIONE OPZIONI +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
@st.cache_data(ttl=300, show_spinner="Loading options chain...")
def options_chain2(symbol):
    """Fetch and process options chain data for a symbol."""
    try:
        ticker = yf.Ticker(symbol)
        exps = ticker.options
        if not exps:
            raise ValueError(f"No options available for {symbol}")

        opt_list = [ticker.option_chain(e) for e in exps]
        options = pd.concat([
            pd.concat([opt.calls, opt.puts], ignore_index=True).assign(expirationDate=e)
            for opt, e in zip(opt_list, exps)
        ], ignore_index=True)

        options = options.drop(columns=['contractSize', 'currency', 'change', 'percentChange',
                                        'lastTradeDate', 'lastPrice', 'bid', 'ask'])
        options = options.assign(
            expirationDate=pd.to_datetime(options['expirationDate']) + pd.DateOffset(days=1),
            dte=(pd.to_datetime(options['expirationDate']) - pd.Timestamp.today()).dt.days / 365,
            CALL=options['contractSymbol'].str[4:].str.contains('C'),
            strike=pd.to_numeric(options['strike'])
        )
        options = options.drop(columns=['contractSymbol'])
        return options
    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"Error fetching options for {symbol}: {e}")
### +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
