import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats
import streamlit as st


PAGES_STYLE = """
    <style>
	header {visibility: hidden}
	div[data-testid='stImage'] {margin: auto}
	ul[class='css-uc76bn e1fqkh3o9'] {display: none}
        ul[class='css-wjbhl0 e1fqkh3o9'] {display: none}
    </style>
"""

def set_page_style():
    try:
        st.set_page_config(layout="wide")
    except:
        pass
    st.markdown(PAGES_STYLE, unsafe_allow_html=True)


### SEZIONE GENERALI ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def all_years(data, column_name):
    fig = px.line(data, x=data.index, y=data[column_name])
    fig.update_layout(height=800, template='plotly_white')
    fig.update_xaxes(title_text='')
    fig.update_yaxes(title_text='')
    st.plotly_chart(fig, use_container_width=True)

def years_divided(data, titleText):
    fig = go.Figure()
    for col in data.columns:
        fig.add_trace(go.Scatter(
            x=data.index,
            y=data[col],
            name=str(col),
            hoverinfo='text',
            text=data[col].apply(lambda x: f"{col} Price: {x:.2f}")
        ))
    fig.update_layout(height=800, title=titleText, template='plotly_white')
    st.plotly_chart(fig, use_container_width=True)

def average_plot(summary_df, titleText, highlight='Current'):
    fig = go.Figure()

    for col in summary_df.columns:
        width = 4 if col == highlight else 2
        fig.add_trace(go.Scatter(
            x=summary_df.index,
            y=summary_df[col],
            mode='lines',
            name=col,
            line=dict(width=width),
            hoverinfo='x+y+name'
        ))

    fig.update_layout(
        title=titleText,
        height=600,
        hovermode="x unified",
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig, use_container_width=True)

def plot_bar_chart(data, col, title):
    """Bar chart with green/red coloring by sign. Accepts a Series or a DataFrame."""
    values = data[col] if isinstance(data, pd.DataFrame) else data
    colors = ['green' if v >= 0 else 'red' for v in values]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=values.index, y=values, name=col, marker_color=colors, hoverinfo='x'))
    fig.update_layout(title=title, template='plotly_white')
    st.plotly_chart(fig, use_container_width=True)

def plot_normal_distribution(mu, sigma, data, nameCol):
    x = np.linspace(mu - 3 * sigma, mu + 3 * sigma, 100)
    normal_curve = 1 / (sigma * np.sqrt(2 * np.pi)) * np.exp(-(x - mu) ** 2 / (2 * sigma ** 2))

    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=data[nameCol], nbinsx=50, histnorm='probability density',
        name='Data', marker_color='royalblue', opacity=0.6
    ))
    fig.add_trace(go.Scatter(
        x=x, y=normal_curve, mode='lines', name='Normal Fit',
        line=dict(color='red', dash='dash', width=2)
    ))
    fig.update_layout(
        title='Normal Distribution', template='plotly_white',
        xaxis_title=nameCol, yaxis_title='Density'
    )
    st.plotly_chart(fig, use_container_width=True)

def plot_qqPlot(data, nameCol):
    values = data[nameCol].dropna().values
    (osm, osr), (slope, intercept, _) = stats.probplot(values, dist="norm")
    line_x = np.array([osm.min(), osm.max()])

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=osm, y=osr, mode='markers', name='Data',
        marker=dict(size=3, color='royalblue')
    ))
    fig.add_trace(go.Scatter(
        x=line_x, y=slope * line_x + intercept, mode='lines',
        name='Fit', line=dict(color='red', dash='dash')
    ))
    fig.update_layout(
        title='Q-Q Plot', template='plotly_white',
        xaxis_title='Theoretical Quantiles', yaxis_title='Sample Quantiles'
    )
    st.plotly_chart(fig, use_container_width=True)

def plot_figBox(data, nameCol):
    fig = go.Figure()
    fig.add_trace(go.Box(y=data[nameCol], name=nameCol, marker_color='royalblue'))
    fig.update_layout(title='Box Plot', template='plotly_white')
    st.plotly_chart(fig, use_container_width=True)
### +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++


### SEZIONE FOLIO ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def plot_portfolio_vs_stocks(returns_df, symbols):
    cum_returns = pd.DataFrame(index=returns_df.index)
    cum_returns['Portfolio'] = returns_df['Cumulative Returns']
    for s in symbols:
        cum_returns[s] = np.exp(returns_df[s].cumsum()) - 1

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=cum_returns.index, y=cum_returns['Portfolio'],
        name='Portfolio', line=dict(width=3, color='yellow'), hoverinfo='x+y+name'
    ))
    for s in symbols:
        fig.add_trace(go.Scatter(
            x=cum_returns.index, y=cum_returns[s],
            name=s, line=dict(width=1.5, dash='dot'), hoverinfo='x+y+name'
        ))
    fig.update_layout(
        height=800, template='plotly_white',
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        yaxis=dict(tickformat='.0%'),
        xaxis_title='', yaxis_title='Cumulative Return'
    )
    st.plotly_chart(fig, use_container_width=True)
### +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++



### SEZIONE ANALYZER - RITORNI +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def plot_KS_results(p_value, nome_Simbolo, test_stat):
    st.subheader("KS Test:")
    if p_value > 0.05:
        st.write(f'{nome_Simbolo} daily returns :blue[are normally] distributed (fail to reject H0)')
    else:
        st.write(f'{nome_Simbolo} daily returns :red[are not normally] distributed (reject H0)')
    st.write(f"KS test statistic: :green[{test_stat:.6f}], p-value: :green[{p_value:.6f}]")
### +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++



### SEZIONE ANALYZER - STAGIONALITA' +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def seasonality(data, nameCol, trend, seasonal, residual):
    fig = make_subplots(
        rows=4, cols=1, shared_xaxes=True,
        subplot_titles=('Original', 'Trend', 'Cyclic', 'Residuals')
    )
    fig.add_trace(go.Scatter(x=data.index, y=data[nameCol], name='Original'), row=1, col=1)
    fig.add_trace(go.Scatter(x=trend.index, y=trend, name='Trend'), row=2, col=1)
    fig.add_trace(go.Scatter(x=seasonal.index, y=seasonal, name='Cyclic'), row=3, col=1)
    fig.add_trace(go.Scatter(x=residual.index, y=residual, name='Residuals'), row=4, col=1)
    fig.update_layout(height=800, template='plotly_white', showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
### +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++



### SEZIONE ANALYZER - CORRELAZIONE ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def display_correlations(corr_Dayli, corr_Week, corr_Month, corr_Years):
    st.subheader("Correlations")
    categories = ["Day", "Week", "Month", "Year"]
    selected_file = st.selectbox("Correlation By:", categories)

    if selected_file == categories[0]:
        data_corr = corr_Dayli.iloc[:, :-1]
    elif selected_file == categories[1]:
        data_corr = corr_Week.iloc[:, :-1]
    elif selected_file == categories[2]:
        data_corr = corr_Month.iloc[:, :-1]
    elif selected_file == categories[3]:
        data_corr = corr_Years.iloc[:, :-1]

    corr_matrix = data_corr.corr()
    correlations_styler = corr_matrix.style.background_gradient(cmap='coolwarm', vmin=-1, vmax=1).format(precision=2)
    st.write(correlations_styler)
### +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++



### SEZIONE ANALYZER - OPZIONI +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def display_Option(data, text):
    fig = px.line(
        data.reset_index(), x='strike', y='impliedVolatility',
        color='expirationDate', title=text, height=600,
        labels={'strike': 'Strike Price', 'impliedVolatility': 'Implied Volatility'},
        template='plotly_white'
    )
    fig.update_traces(mode='markers+lines', connectgaps=True)
    fig.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True)

def display_combined(data, Ydata, title):
    fig = px.bar(
        data, x='strike', y=Ydata, color=data.index,
        title=title, template='plotly_white',
        labels={'strike': 'Strike Price', 'color': 'Expiry'},
        height=500
    )
    fig.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        bargap=0.1
    )
    st.plotly_chart(fig, use_container_width=True)

def display_volatility_surface(data, symbol):
    filtered = data[data['impliedVolatility'] > 0.01]
    fig = go.Figure(data=[go.Mesh3d(
        x=filtered['strike'],
        y=filtered['dte'],
        z=filtered['impliedVolatility'],
        intensity=filtered['impliedVolatility'],
        colorscale='Jet',
        opacity=0.85,
        colorbar=dict(title='IV')
    )])
    fig.update_layout(
        title=f'Volatility Surface — {symbol}',
        height=650,
        template='plotly_white',
        scene=dict(
            xaxis_title='Strike',
            yaxis_title='DTE (years)',
            zaxis_title='Implied Volatility'
        )
    )
    st.plotly_chart(fig, use_container_width=True)
### +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
