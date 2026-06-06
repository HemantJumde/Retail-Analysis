# E-Commerce Sales Analytics & Customer Intelligence Dashboard
## Final Year CSE Project Guide

---

## 1. PROJECT OVERVIEW

**Project Title:** Real-time E-Commerce Sales Analytics & Customer Segmentation Platform

**Objective:** Build an end-to-end data analytics solution that helps e-commerce businesses understand customer behavior, forecast sales, and optimize inventory using machine learning and interactive dashboards.

**Duration:** 4-6 months | **Team Size:** 2-4 students

---

## 2. PROJECT SCOPE

### Core Components:
- ✅ **Data Pipeline:** Collect, clean, and preprocess e-commerce data
- ✅ **Exploratory Data Analysis (EDA):** Uncover patterns and trends
- ✅ **Customer Analytics:** RFM segmentation, clustering analysis
- ✅ **Predictive Models:** Sales forecasting, churn prediction
- ✅ **Interactive Dashboard:** Streamlit/Plotly Dash visualization
- ✅ **Actionable Insights:** Business recommendations

---

## 3. TECH STACK

| Layer | Technologies |
|-------|-------------|
| **Languages** | Python 3.8+ |
| **Data Processing** | Pandas, NumPy |
| **Visualization** | Matplotlib, Seaborn, Plotly |
| **Machine Learning** | Scikit-learn, TensorFlow (optional) |
| **Dashboard** | Streamlit or Plotly Dash |
| **Database** | SQLite / MySQL |
| **Version Control** | Git/GitHub |
| **Deployment** | Heroku / Streamlit Cloud |

---

## 4. PROJECT STRUCTURE

```
ecommerce-analytics/
├── data/
│   ├── raw/                    # Original datasets
│   ├── processed/              # Cleaned data
│   └── datasets_info.md        # Data documentation
├── notebooks/
│   ├── 01_eda.ipynb           # Exploratory analysis
│   ├── 02_preprocessing.ipynb  # Data cleaning
│   ├── 03_customer_analysis.ipynb
│   ├── 04_forecasting.ipynb
│   └── 05_model_evaluation.ipynb
├── src/
│   ├── data_processing.py      # Data cleaning functions
│   ├── customer_analytics.py   # RFM, clustering
│   ├── forecasting.py          # Time series models
│   ├── visualization.py        # Plotting utilities
│   └── utils.py                # Helper functions
├── models/
│   ├── rfm_segmentation.pkl
│   ├── sales_forecast_model.pkl
│   └── churn_model.pkl
├── dashboard/
│   ├── app.py                  # Main Streamlit app
│   ├── pages/
│   │   ├── overview.py
│   │   ├── customer_analytics.py
│   │   ├── sales_forecast.py
│   │   └── product_analysis.py
│   └── requirements.txt
├── reports/
│   ├── project_report.md
│   ├── findings/
│   └── visualizations/
└── README.md
```

---

## 5. DATASET SOURCES

### Option A: Public Datasets (Recommended)
1. **Kaggle E-commerce Datasets:**
   - Brazilian E-Commerce Public Dataset (100k+ orders)
   - Online Retail Dataset (UK Retail)
   - E-commerce Behavioral Data

2. **Links:**
   - https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
   - https://www.kaggle.com/datasets/nykstreet/online-retail
   - UCI ML Repository

### Option B: Generate Synthetic Data
```python
# If no real data available, create realistic synthetic data
import numpy as np
import pandas as pd

def generate_synthetic_ecommerce_data(n_records=10000):
    dates = pd.date_range('2022-01-01', periods=n_records, freq='H')
    
    data = {
        'order_id': np.arange(1, n_records+1),
        'customer_id': np.random.randint(1000, 5000, n_records),
        'order_date': dates,
        'order_amount': np.random.exponential(100, n_records),
        'product_category': np.random.choice(['Electronics', 'Clothing', 'Home', 'Books'], n_record),
        'quantity': np.random.randint(1, 10, n_records),
        'payment_method': np.random.choice(['Credit Card', 'Debit', 'PayPal'], n_records),
        'shipping_days': np.random.randint(1, 15, n_records),
        'customer_rating': np.random.uniform(1, 5, n_records)
    }
    return pd.DataFrame(data)
```

---

## 6. PROJECT PHASES

### Phase 1: Data Preparation (Week 1-2)
**Tasks:**
- Download/generate datasets
- Data cleaning (missing values, outliers, duplicates)
- Feature engineering (RFM metrics, seasonal features)
- Create data pipeline

**Deliverables:**
- Cleaned datasets
- Data quality report
- Feature documentation

### Phase 2: Exploratory Data Analysis (Week 2-3)
**Tasks:**
- Statistical analysis (descriptive statistics)
- Distribution analysis
- Correlation analysis
- Trend identification (seasonal, temporal patterns)
- Customer behavior analysis

**Deliverables:**
- 15-20 key visualizations
- Insights document
- Hypothesis list for modeling

### Phase 3: Customer Analytics (Week 3-4)
**Tasks:**
- RFM Segmentation (Recency, Frequency, Monetary)
- K-means Clustering analysis
- Customer lifetime value prediction
- Churn probability analysis

**Deliverables:**
- Customer segments with profiles
- Clustering visualization
- Segment recommendations

### Phase 4: Predictive Modeling (Week 4-5)
**Tasks:**
- Time series forecasting (ARIMA/Prophet for sales)
- Product demand prediction
- Churn prediction model
- Model evaluation and validation

**Deliverables:**
- Trained models
- Model performance metrics
- Forecast visualizations

### Phase 5: Dashboard Development (Week 5-6)
**Tasks:**
- Build interactive Streamlit dashboard
- Create 4-5 dashboard pages
- Implement filters and interactivity
- Performance optimization

**Deliverables:**
- Live dashboard
- User documentation
- Deployment setup

### Phase 6: Documentation & Deployment (Week 6)
**Tasks:**
- Write technical report
- Create video demo
- Deploy to cloud (Streamlit Cloud/Heroku)
- GitHub repository setup

---

## 7. KEY ANALYSIS MODULES

### 7.1 RFM Segmentation
```python
def rfm_analysis(df, monetary_col='order_amount', date_col='order_date', 
                 customer_col='customer_id'):
    """
    Recency: Days since last purchase
    Frequency: Number of purchases
    Monetary: Total amount spent
    """
    # Calculate RFM metrics
    rfm = df.groupby(customer_col).agg({
        date_col: lambda x: (df[date_col].max() - x.max()).days,
        customer_col: 'count',
        monetary_col: 'sum'
    })
    
    rfm.columns = ['Recency', 'Frequency', 'Monetary']
    
    # Quartile ranking (1-4, where 4 is best)
    for col in rfm.columns:
        rfm[f'{col}_Score'] = pd.qcut(rfm[col], q=4, labels=[1,2,3,4], duplicates='drop')
    
    # Create RFM Score
    rfm['RFM_Score'] = rfm['Recency_Score'] + rfm['Frequency_Score'] + rfm['Monetary_Score']
    
    return rfm
```

### 7.2 Customer Segmentation (K-Means)
```python
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

def customer_clustering(rfm_df, n_clusters=4):
    """Segment customers into groups"""
    
    # Prepare data
    X = rfm_df[['Recency', 'Frequency', 'Monetary']].copy()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Find optimal clusters (Elbow method)
    inertias = []
    for k in range(1, 11):
        kmeans = KMeans(n_clusters=k, random_state=42)
        kmeans.fit(X_scaled)
        inertias.append(kmeans.inertia_)
    
    # Train final model
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    rfm_df['Segment'] = kmeans.fit_predict(X_scaled)
    
    # Segment names
    segment_names = {0: 'Champions', 1: 'Loyal Customers', 
                     2: 'At Risk', 3: 'Lost'}
    rfm_df['Segment_Name'] = rfm_df['Segment'].map(segment_names)
    
    return rfm_df, kmeans
```

### 7.3 Sales Forecasting (Time Series)
```python
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

def sales_forecasting(df, date_col='order_date', amount_col='order_amount', 
                      forecast_days=30):
    """Predict future sales using time series"""
    
    # Aggregate daily sales
    daily_sales = df.groupby(date_col)[amount_col].sum().reset_index()
    daily_sales['day_num'] = np.arange(len(daily_sales))
    
    # Split data (80-20)
    split = int(0.8 * len(daily_sales))
    X_train = daily_sales[:split][['day_num']].values
    y_train = daily_sales[:split][amount_col].values
    
    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Forecast
    future_days = np.arange(len(daily_sales), 
                            len(daily_sales) + forecast_days).reshape(-1, 1)
    forecast = model.predict(future_days)
    
    return forecast, model
```

### 7.4 Product Analytics
```python
def product_analytics(df):
    """Analyze product performance"""
    
    product_stats = df.groupby('product_category').agg({
        'order_id': 'count',           # Total orders
        'order_amount': ['sum', 'mean'],  # Revenue & avg order value
        'customer_rating': 'mean'      # Rating
    }).round(2)
    
    product_stats.columns = ['Orders', 'Revenue', 'Avg_Order_Value', 'Avg_Rating']
    product_stats['Growth_Rate'] = product_stats['Revenue'].pct_change()
    
    return product_stats.sort_values('Revenue', ascending=False)
```

---

## 8. DASHBOARD STRUCTURE (Streamlit)

### Dashboard Pages:

**Page 1: Executive Overview**
- KPI cards (Total Revenue, Orders, Customers, Growth Rate)
- Revenue trend line chart
- Top 5 products/categories
- Geographic distribution (if available)

**Page 2: Customer Analytics**
- RFM segmentation visualization
- Customer segment distribution (pie chart)
- Segment profiles (characteristics)
- Cohort analysis

**Page 3: Sales Forecasting**
- Historical vs Predicted sales (line chart)
- Forecast confidence intervals
- Model performance metrics (RMSE, MAE)
- Filter by category/period

**Page 4: Product Performance**
- Product category ranking
- Top/Bottom performers
- Product profitability analysis
- Inventory recommendations

**Page 5: Insights & Recommendations**
- Churn risk customers
- Upsell opportunities
- Seasonal patterns
- Actionable recommendations

---

## 9. SAMPLE STREAMLIT CODE

```python
# app.py
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.customer_analytics import rfm_analysis
from src.forecasting import sales_forecasting

st.set_page_config(page_title="E-Commerce Analytics", layout="wide")

# Sidebar
st.sidebar.title("📊 E-Commerce Analytics")
page = st.sidebar.radio("Select Page", 
    ["Overview", "Customer Analytics", "Sales Forecast", 
     "Product Analysis", "Insights"])

# Load data
@st.cache_data
def load_data():
    return pd.read_csv('data/processed/ecommerce_data.csv')

df = load_data()

if page == "Overview":
    st.title("📈 Executive Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Revenue", f"${df['order_amount'].sum():,.0f}")
    with col2:
        st.metric("Total Orders", f"{len(df):,}")
    with col3:
        st.metric("Unique Customers", f"{df['customer_id'].nunique():,}")
    with col4:
        st.metric("Avg Order Value", f"${df['order_amount'].mean():,.0f}")
    
    st.subheader("Revenue Trend")
    daily_revenue = df.groupby('order_date')['order_amount'].sum()
    fig = px.line(x=daily_revenue.index, y=daily_revenue.values,
                  labels={'x': 'Date', 'y': 'Revenue ($)'})
    st.plotly_chart(fig, use_container_width=True)

elif page == "Customer Analytics":
    st.title("👥 Customer Segmentation")
    
    rfm_df = rfm_analysis(df)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Segment Distribution")
        segment_counts = rfm_df['Segment_Name'].value_counts()
        fig = px.pie(values=segment_counts.values, names=segment_counts.index)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("RFM Score Distribution")
        fig = px.histogram(rfm_df, x='RFM_Score', nbins=20)
        st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("Segment Profiles")
    segment_profiles = rfm_df.groupby('Segment_Name')[['Recency', 'Frequency', 'Monetary']].mean()
    st.dataframe(segment_profiles.round(2))

elif page == "Sales Forecast":
    st.title("🔮 Sales Forecasting")
    
    forecast_days = st.slider("Forecast Period (days)", 7, 90, 30)
    forecast, model = sales_forecasting(df, forecast_days=forecast_days)
    
    st.subheader(f"Sales Forecast (Next {forecast_days} Days)")
    st.line_chart(forecast)
    
    st.metric("Average Forecast", f"${forecast.mean():,.0f}")
    st.metric("Forecast Trend", f"${forecast[-1] - forecast[0]:+,.0f}")

elif page == "Product Analysis":
    st.title("🛍️ Product Performance")
    
    product_perf = df.groupby('product_category').agg({
        'order_id': 'count',
        'order_amount': 'sum',
        'customer_rating': 'mean'
    }).round(2)
    
    product_perf.columns = ['Orders', 'Revenue', 'Avg Rating']
    product_perf = product_perf.sort_values('Revenue', ascending=False)
    
    fig = px.bar(x=product_perf.index, y=product_perf['Revenue'],
                 title="Revenue by Category")
    st.plotly_chart(fig, use_container_width=True)
    
    st.dataframe(product_perf)
```

---

## 10. EVALUATION METRICS

### Machine Learning Models:
- **Forecasting:** RMSE, MAE, MAPE, R² Score
- **Segmentation:** Silhouette Score, Davies-Bouldin Index
- **Classification:** Accuracy, Precision, Recall, F1-Score

### Business Metrics:
- Customer Lifetime Value (CLV)
- Customer Acquisition Cost (CAC)
- Churn Rate
- Return on Investment (ROI)
- Segment ROI

---

## 11. PRESENTATION STRUCTURE

### Final Report (20-30 pages):
1. **Executive Summary** (1 page)
2. **Introduction & Problem Statement** (2 pages)
3. **Literature Review** (2 pages)
4. **Methodology** (4 pages)
5. **Data Description** (2 pages)
6. **Analysis & Results** (8 pages)
7. **Dashboard Features** (3 pages)
8. **Insights & Recommendations** (3 pages)
9. **Future Work** (1 page)
10. **Conclusion** (1 page)
11. **References** (1 page)

### Video Demo (5-10 minutes):
- Data collection and preparation
- Key findings from analysis
- Dashboard walkthrough
- Model performance explanation
- Business recommendations

---

## 12. INSTALLATION & SETUP

```bash
# Clone repository
git clone https://github.com/yourusername/ecommerce-analytics.git
cd ecommerce-analytics

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run Jupyter notebooks
jupyter notebook

# Run dashboard
streamlit run dashboard/app.py
```

### requirements.txt
```
pandas==1.5.3
numpy==1.24.3
scikit-learn==1.2.2
matplotlib==3.7.1
seaborn==0.12.2
plotly==5.14.0
streamlit==1.25.0
tensorflow==2.12.0
prophet==1.1.4
python-dateutil==2.8.2
```

---

## 13. DEPLOYMENT

### Option 1: Streamlit Cloud (Free & Easy)
```bash
# Push to GitHub
git push origin main

# Deploy on https://streamlit.io/cloud
# Connect GitHub repo → Deploy
```

### Option 2: Heroku
```bash
heroku login
heroku create your-app-name
git push heroku main
```

### Option 3: AWS/GCP
- Use EC2/App Engine instances
- Set up databases
- Implement API endpoints

---

## 14. RESOURCES & REFERENCES

### Learning Resources:
- Pandas: https://pandas.pydata.org/docs/
- Scikit-learn: https://scikit-learn.org/
- Streamlit: https://docs.streamlit.io/
- Plotly: https://plotly.com/python/

### Datasets:
- Kaggle: https://www.kaggle.com/
- UCI ML: https://archive.ics.uci.edu/
- Google Dataset Search: https://datasetsearch.research.google.com/

### Tools:
- Google Colab (free GPU)
- Jupyter Notebook
- VS Code + Python extension
- GitHub for version control

---

## 15. TIMELINE & MILESTONES

| Week | Milestone | Deliverable |
|------|-----------|-------------|
| 1 | Data Collection & Cleaning | Cleaned dataset |
| 2 | EDA & Feature Engineering | EDA report + visualizations |
| 3 | Customer Analytics | RFM & clustering analysis |
| 4 | Predictive Models | Trained models + metrics |
| 5 | Dashboard Development | Interactive dashboard |
| 6 | Testing & Deployment | Live dashboard + documentation |

---

## 16. EXPECTED OUTCOMES

✅ **Technical Skills Demonstrated:**
- Data manipulation and cleaning (Pandas)
- Statistical analysis and visualization
- Machine learning (Clustering, Forecasting)
- Dashboard development (Streamlit)
- Database design & management
- Version control (Git)

✅ **Business Value:**
- Actionable customer insights
- Sales forecasting accuracy
- Segment-based targeting strategy
- Inventory optimization
- Risk identification (churn)

✅ **Project Deliverables:**
- GitHub repository with complete code
- Jupyter notebooks with analysis
- Interactive web dashboard
- Technical documentation
- Final report & presentation
- Video demo

---

**Good Luck! Feel free to customize this project based on your interests and available time.** 🚀
