# Superstore Executive Dashboard

I built this interactive dashboard to show how a store is performing, using the Sample Superstore dataset from Kaggle. I made it with Python, Streamlit, Pandas and Plotly.

**Live dashboard:** https://superstore-dashboard-fvwrynqqfnif7fdesoegyk.streamlit.app

**PDF export:** [View dashboard.pdf](dashboard.pdf)

**Executive report:** [View executive_report.pdf](executive_report.pdf)

## What I included

- Four key numbers at the top: Revenue, Average Order Value, Customer Acquisition Cost (CAC) and Churn Rate
- Filters for year, region and category
- A monthly revenue trend chart
- A US map showing which states bring in the most sales
- A drill-down from category to sub-category to product
- A second drill-down from year to quarter to month

## How I calculated the KPIs

- **Revenue:** I added up all the sales.
- **Average Order Value:** I divided revenue by the number of unique orders.
- **CAC:** The dataset has no marketing costs, so I assumed a budget of $20,000 per year and divided it by the number of new customers. You can change this amount in the sidebar.
- **Churn Rate:** I counted the share of last year's customers who did not order again this year.

## How I laid it out

I put the most important numbers first, then the overall trend and map, and the detailed drill-downs at the bottom.

## How to run it

```
pip install -r requirements.txt
streamlit run app.py
```
