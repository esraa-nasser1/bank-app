# Bank Marketing Campaign BI Dashboard

Interactive Streamlit dashboard for the direct phone marketing campaigns of a Portuguese bank (May 2008 to November 2010).
BIDM Section 5, Assignment 3.

**Live URL:** [ https://bank-app-mbw4waskjf6frywa3wqvsm.streamlit.app/ ]

**Repo:** [ https://github.com/esraa-nasser1/bank-app ]

## Data
- **Source:** UCI Machine Learning Repository, *Bank Marketing* dataset (Moro, Cortez and Rita, 2011), real direct-marketing phone calls of a Portuguese banking institution. https://archive.ics.uci.edu/dataset/222/bank+marketing
- **License:** CC BY 4.0 (attribution required, included here).
- **File:** `data/bank_marketing.csv`, 45,211 calls x 17 columns (the `bank-full.csv` file from the archive, semicolon-separated).
- **Cleaning:** no rows removed. A derived column `Subscribed` (yes/no) is built from the original target `y`, and `month` is ordered as a calendar category for correct charting.
- **Goal:** each campaign call tried to sell a term-deposit subscription (column `y`).

## Features
- 4 sidebar filters: job, contact channel, campaign month, age range (with empty-state warning)
- 4 KPI cards with deltas against the full dataset
- 5 Plotly charts: subscription rate by job, contacts + rate by month, age distribution by outcome, education x job heatmap, call duration vs balance scatter
- Automated insight callout that changes with the filters
- Filtered CSV download
- Relative paths, `@st.cache_data`, custom theme in `.streamlit/config.toml`

## Run locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1   # Windows; use source .venv/bin/activate on Mac/Linux
pip install -r requirements.txt
streamlit run app.py
```

## Business recommendations
1. **Prioritize students and retirees.** They convert at 28.7% and 22.8% against an 11.7% average, while blue-collar clients convert at only 7.3%. Shift call time toward high-rate segments and keep management and admin contacts for volume.
2. **Concentrate campaigns in March, September, October and December.** These months reach 44-52% subscription rates versus about 6.7% in May, so timing matters more than call volume.
3. **Cap repeat calls and coach for longer conversations.** The first call converts at 14.6%, dropping to 7.4% from the fourth attempt on, and successful calls last a median of 426 seconds versus 164 for unsuccessful ones. Conversation quality beats call quantity.
