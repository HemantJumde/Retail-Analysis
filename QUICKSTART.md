# QUICK START GUIDE
## E-Commerce Analytics & Customer Intelligence Dashboard

---

## 📋 Prerequisites

- Python 3.8 or higher
- Git
- Jupyter Notebook (optional, for development)
- IDE: VS Code, PyCharm, or similar

---

## 🚀 Installation Steps

### Step 1: Clone/Download Project
```bash
# If using git
git clone https://github.com/yourusername/ecommerce-analytics.git
cd ecommerce-analytics

# If downloading as ZIP
unzip ecommerce-analytics.zip
cd ecommerce-analytics
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Organize Directory Structure
```
ecommerce-analytics/
├── data/
│   ├── raw/
│   │   └── ecommerce_data.csv          # Place your data here
│   └── processed/
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_preprocessing.ipynb
│   └── 03_customer_analysis.ipynb
├── src/
│   ├── data_processing.py
│   ├── customer_analytics.py
│   └── utils.py
├── dashboard/
│   ├── app.py
│   └── requirements.txt
├── models/
├── reports/
├── requirements.txt
└── README.md
```

---

## 📊 Getting Your Data

### Option 1: Download from Kaggle
```bash
# Install Kaggle CLI
pip install kaggle

# Download Brazilian E-commerce dataset
kaggle datasets download -d olistbr/brazilian-ecommerce

# Extract and place in data/raw/
unzip brazilian-ecommerce.zip -d data/raw/
```

### Option 2: Use Sample Data
Run this Python script to generate synthetic data:

```python
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)
n_records = 10000

dates = pd.date_range('2023-01-01', periods=n_records, freq='H')

data = {
    'order_id': np.arange(1, n_records+1),
    'customer_id': np.random.randint(1000, 5000, n_records),
    'order_date': dates,
    'order_amount': np.random.exponential(100, n_records) + 10,
    'product_id': np.random.randint(100, 300, n_records),
    'product_category': np.random.choice(['Electronics', 'Clothing', 'Home', 'Books', 'Sports'], n_records),
    'quantity': np.random.randint(1, 10, n_records),
    'payment_method': np.random.choice(['Credit Card', 'Debit', 'PayPal', 'UPI'], n_records),
    'shipping_days': np.random.randint(1, 15, n_records),
    'customer_rating': np.random.uniform(2, 5, n_records)
}

df = pd.DataFrame(data)
df.to_csv('data/raw/ecommerce_data.csv', index=False)
print(f"Sample data created: {len(df)} records")
```

---

## 🔧 Data Processing Workflow

### Step 1: Load and Explore Data
```python
import pandas as pd
from src.data_processing import DataProcessor

# Load data
df = pd.read_csv('data/raw/ecommerce_data.csv')

# Check quality
processor = DataProcessor(df)
print(processor.check_data_quality())
```

### Step 2: Clean and Preprocess
```python
# Process data
processor = DataProcessor(df)
processed_df = (processor
    .handle_missing_values('mean')
    .remove_duplicates()
    .handle_outliers()
    .convert_data_types()
    .create_features()
    .get_processed_data())

# Save
processed_df.to_csv('data/processed/ecommerce_data_cleaned.csv', index=False)
```

### Step 3: RFM Analysis
```python
from src.customer_analytics import RFMAnalysis

processed_df['order_date'] = pd.to_datetime(processed_df['order_date'])

rfm = RFMAnalysis(processed_df)
rfm.calculate_rfm().score_rfm().segment_customers()

print(rfm.get_segment_summary())
```

### Step 4: Customer Segmentation
```python
from src.customer_analytics import CustomerSegmentation

segmentation = CustomerSegmentation(rfm.get_rfm())

# Find optimal clusters
optimization = segmentation.find_optimal_clusters()
print(f"Optimal clusters: {optimization['optimal_k']}")

# Perform segmentation
segmentation.segment(n_clusters=4).label_clusters()
print(segmentation.get_cluster_summary())
```

---

## 📈 Running the Dashboard

### Local Development
```bash
cd dashboard
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

### Streamlit Cloud Deployment
1. Push code to GitHub
2. Go to https://streamlit.io/cloud
3. Click "New app"
4. Select your GitHub repository
5. Choose `dashboard/app.py` as main file
6. Click "Deploy"

### Heroku Deployment
```bash
# Create Procfile
echo "web: cd dashboard && streamlit run app.py --logger.level=error" > Procfile

# Create .streamlit/config.toml
mkdir -p .streamlit
cat > .streamlit/config.toml << EOF
[server]
port = $PORT
headless = true

[browser]
serverAddress = "0.0.0.0"
EOF

# Deploy
heroku login
heroku create your-app-name
git push heroku main
```

---

## 📓 Jupyter Notebook Workflow

### 1. Exploratory Data Analysis
```bash
jupyter notebook notebooks/01_eda.ipynb
```

Key analyses:
- Statistical summaries
- Distribution visualizations
- Correlation analysis
- Trend identification

### 2. Data Preprocessing
```bash
jupyter notebook notebooks/02_preprocessing.ipynb
```

### 3. Customer Analytics
```bash
jupyter notebook notebooks/03_customer_analysis.ipynb
```

---

## 🎯 Key Analysis Snippets

### RFM Segmentation
```python
from src.customer_analytics import RFMAnalysis

rfm = RFMAnalysis(processed_df)
rfm_data = (rfm.calculate_rfm()
            .score_rfm()
            .segment_customers()
            .get_rfm())

print(rfm.get_segment_summary())
```

### K-Means Clustering
```python
from src.customer_analytics import CustomerSegmentation

segmentation = CustomerSegmentation(rfm_data)
segments = (segmentation.find_optimal_clusters()
            .segment(n_clusters=4)
            .label_clusters()
            .get_segments())
```

### Sales Forecasting
```python
from sklearn.linear_model import LinearRegression
import numpy as np

# Prepare data
daily_sales = processed_df.groupby('order_date')['order_amount'].sum()

# Train model
X = np.arange(len(daily_sales)).reshape(-1, 1)
y = daily_sales.values

model = LinearRegression()
model.fit(X, y)

# Forecast
future = np.arange(len(daily_sales), len(daily_sales) + 30).reshape(-1, 1)
forecast = model.predict(future)
```

---

## 📊 Expected Output

### After Data Processing:
```
Data Quality Report:
- Total Rows: 10,000
- Total Columns: 12
- Missing Values: 0
- Duplicates: 0
```

### After RFM Analysis:
```
Segment Summary:
                Avg_Recency  Avg_Frequency  Avg_Monetary  Customer_Count
Champions            10.5              8.2       450.20            250
Loyal               45.3              5.1       280.50            400
At Risk            120.8              2.3       150.80            300
Lost               180.5              1.0        80.20            200
```

### Dashboard Features:
- ✅ Executive KPI dashboard
- ✅ Customer segmentation visualization
- ✅ Sales forecasting
- ✅ Product performance analysis
- ✅ Actionable insights & recommendations

---

## 🐛 Troubleshooting

### Issue: "ModuleNotFoundError"
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Data file not found"
```
Check that your data is in: data/raw/ecommerce_data.csv
```

### Issue: Streamlit won't start
```bash
# Try with explicit port
streamlit run dashboard/app.py --server.port=8501
```

### Issue: Slow dashboard performance
```python
# In app.py, check caching:
@st.cache_data
def load_data():
    return pd.read_csv('data/processed/ecommerce_data_cleaned.csv')
```

---

## 📚 Learning Resources

### Python & Data Science
- Pandas: https://pandas.pydata.org/docs/
- NumPy: https://numpy.org/doc/
- Scikit-learn: https://scikit-learn.org/stable/
- Matplotlib/Seaborn: https://matplotlib.org/

### Visualization
- Plotly: https://plotly.com/python/
- Streamlit: https://docs.streamlit.io/
- Dash: https://dash.plotly.com/

### Time Series & Forecasting
- Prophet: https://facebook.github.io/prophet/
- ARIMA: https://www.statsmodels.org/

### Deployment
- Streamlit Cloud: https://streamlit.io/cloud
- Heroku: https://www.heroku.com/
- AWS: https://aws.amazon.com/

---

## ✅ Project Completion Checklist

### Phase 1: Data (Week 1-2)
- [ ] Data collected and organized
- [ ] Data quality report created
- [ ] Cleaning and preprocessing completed
- [ ] Features engineered

### Phase 2: Analysis (Week 3-4)
- [ ] EDA completed with visualizations
- [ ] RFM segmentation done
- [ ] Customer clustering analysis
- [ ] Insights documented

### Phase 3: Models (Week 4-5)
- [ ] Sales forecasting model trained
- [ ] Churn prediction model (optional)
- [ ] Model evaluation metrics calculated
- [ ] Predictions validated

### Phase 4: Dashboard (Week 5-6)
- [ ] Streamlit dashboard developed
- [ ] 5+ pages created
- [ ] Filters implemented
- [ ] Charts and visualizations added

### Phase 5: Deployment (Week 6)
- [ ] Code pushed to GitHub
- [ ] Dashboard deployed to cloud
- [ ] Documentation completed
- [ ] Video demo created

### Phase 6: Presentation
- [ ] Final report written
- [ ] Presentation slides created
- [ ] Demo video recorded
- [ ] Code reviewed and cleaned

---

## 🎓 Final Tips

1. **Start Simple**: Begin with basic analysis before complex ML models
2. **Document Everything**: Add comments and docstrings to your code
3. **Use Git**: Commit regularly to track progress
4. **Test Continuously**: Validate results at each step
5. **Iterate**: Refine analysis based on findings
6. **Present Clearly**: Make visualizations easy to understand
7. **Deploy Early**: Get feedback from stakeholders ASAP

---

## 📞 Getting Help

- **GitHub Issues**: Create issues for bugs or feature requests
- **Stack Overflow**: Tag questions with `python`, `pandas`, `streamlit`
- **Community Forums**: 
  - Kaggle: https://www.kaggle.com/discussion
  - Reddit: r/datascience, r/Python
- **Documentation**: Always check official docs first

---

**Good luck with your project! 🚀**

*Last Updated: June 2024*
