# 📈 Stock Analyzer

A powerful, interactive web application built with **Streamlit** for in-depth financial analysis of stocks. Download historical data, explore price patterns, study return distributions, analyze seasonality, inspect options chains, and compare multi-stock portfolios — all in one place.

---

## 🚀 Features

### 🔍 Analyzer
Deep single-stock analysis with seven analytical sections:

- **C/O/H/L** — Visualize Close, Open, High, and Low prices across the full history, year-by-year, or averaged over time periods (Last 5y, 10y, 15y, 20y, 30y, All Time).
- **Return** — Explore cumulative and daily returns with bar charts broken down by year, month, day of week, and day of month. Includes normal distribution fit, Q-Q plot, box plot, and a Kolmogorov–Smirnov normality test.
- **Seasonality** — Decompose price/volume series into Trend, Cyclic, and Residual components using additive STL decomposition. View seasonal patterns normalized and averaged across years.
- **Volatility** — Rolling volatility computed over a user-defined window, with year-by-year breakdown, averages, and a normal distribution analysis.
- **Volume** — Full volume analysis: historical chart, year-by-year split, averages, bar charts by period, and distribution.
- **Correlations** — Correlation matrix between Close, Volume, Daily Returns, and Volatility, resampled at daily, weekly, monthly, or yearly frequency.
- **Options** — Live options chain data (via yfinance) with views for Volume, Open Interest, and Implied Volatility per strike/expiry. Includes a full interactive **3D Volatility Surface**.

### 📂 Dataset
- Browse all locally downloaded tickers.
- Download any new ticker directly from Yahoo Finance with a single click.

### 💼 Folio (Portfolio)
- Select 2 or more tickers to compare as a combined portfolio.
- View combined cumulative returns vs. individual stock performance on a single interactive chart.

---

## 🛠️ Tech Stack

| Library | Purpose |
|---|---|
| [Streamlit](https://streamlit.io/) | Web UI framework |
| [yfinance](https://github.com/ranaroussi/yfinance) | Stock & options data download |
| [Plotly](https://plotly.com/python/) | Interactive charts |
| [pandas](https://pandas.pydata.org/) | Data manipulation |
| [NumPy](https://numpy.org/) | Numerical computing |
| [scikit-learn](https://scikit-learn.org/) | Data normalization (StandardScaler / MinMaxScaler) |
| [statsmodels](https://www.statsmodels.org/) | Time series decomposition |
| [SciPy](https://scipy.org/) | Statistical tests (KS test, Q-Q plot) |

---

## 📦 Installation

**1. Clone the repository**
```bash
git clone https://github.com/armandos31/Analyzer.git
cd Analyzer
```

**2. Create and activate a virtual environment (recommended)**
```bash
python -m venv venv
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate         # Windows
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

> If you don't have a `requirements.txt` yet, install manually:
> ```bash
> pip install streamlit streamlit-option-menu yfinance pandas numpy plotly scikit-learn statsmodels scipy
> ```

---

## ▶️ Usage

```bash
streamlit run main.py
```

Then open your browser at `http://localhost:8501`.

---

## 📁 Project Structure

```
Analyzer/
├── main.py                  # App entry point — navigation bar
├── tools/
│   ├── Analyzer.py          # Single stock analysis UI
│   ├── Dataset.py           # Dataset management UI
│   └── Folio.py             # Portfolio comparison UI
├── function/
│   ├── fun_analyzer.py      # Analysis logic (seasonality, returns, KS test, options)
│   ├── fun_dataset.py       # Data loading & yfinance download
│   └── fun_graphs.py        # All Plotly chart rendering functions
└── data/                    # Local CSV cache for downloaded tickers
    ├── AAPL.csv
    ├── MSFT.csv
    └── ...
```

---

## ⚙️ Configuration Options

When running an analysis in the **Analyzer** tab, you can configure:

| Parameter | Description | Default |
|---|---|---|
| Ticker | Stock symbol to analyze (e.g. `AAPL`) | First available |
| Date range | From / To year | 2015 → current year |
| Normalization | `StandardScaler` or `MinMaxScaler` | StandardScaler |
| Rolling period | Window size for volatility calculation (days) | 84 |

---

## 📊 Screenshots

### Analyzer — Stock Selection
![Analyzer Home](assets/01_home.png)

### Analyzer — C/O/H/L All Years (AAPL Close Price)
![Price Chart](assets/02_price_chart.png)

### Analyzer — C/O/H/L Separate Years + Normalized View
![Separate Years](assets/04_separate_years.png)

### Analyzer — Options: Put/Call Combined Volume by Strike
![Options Volume](assets/05_options_volume.png)

---

## 📝 Notes

- Stock data is downloaded once from Yahoo Finance and cached locally as CSV files inside the `data/` folder. Re-running the app will use the cached version without re-downloading.
- Options data is fetched live from Yahoo Finance and cached for 5 minutes per session.
- The `data/` folder is included in the repo with a few sample tickers (`AAPL`, `MSFT`, `NVDA`, `CAT`) to get started immediately.

---

## 📄 License

This project is open source. Feel free to fork, use, and contribute.

---

## 🙋 Author

Made by **[Armando Loconte](https://github.com/armandos31)** — [@armandos31](https://github.com/armandos31)
