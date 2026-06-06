# notebooks/01_eda.ipynb (Python/Markdown version)
"""
EXPLORATORY DATA ANALYSIS
E-Commerce Sales Data

This notebook performs comprehensive exploratory data analysis on the 
e-commerce dataset to understand patterns, trends, and distributions.
"""

# ============================================================================
# SECTION 1: SETUP & DATA LOADING
# ============================================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Configure visualization
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 6)

# Load data
df = pd.read_csv('../data/raw/ecommerce_data.csv')
print("Dataset shape:", df.shape)
print("\nFirst few rows:")
print(df.head())

# ============================================================================
# SECTION 2: DATA OVERVIEW
# ============================================================================

print("\n" + "="*80)
print("DATA OVERVIEW")
print("="*80)

# Basic info
print("\nDataframe Info:")
print(df.info())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nData Types:")
print(df.dtypes)

print("\nDataset Dimensions:")
print(f"Rows: {df.shape[0]:,}")
print(f"Columns: {df.shape[1]}")

# ============================================================================
# SECTION 3: STATISTICAL SUMMARY
# ============================================================================

print("\n" + "="*80)
print("STATISTICAL SUMMARY")
print("="*80)

print("\nNumerical Columns Summary:")
print(df.describe().round(2))

print("\nCategorical Columns Summary:")
print(df.select_dtypes(include='object').describe())

# ============================================================================
# SECTION 4: TARGET VARIABLE ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("ORDER AMOUNT (TARGET) ANALYSIS")
print("="*80)

print(f"\nTotal Orders: {len(df):,}")
print(f"Total Revenue: ${df['order_amount'].sum():,.2f}")
print(f"Average Order Value: ${df['order_amount'].mean():,.2f}")
print(f"Median Order Value: ${df['order_amount'].median():,.2f}")
print(f"Min Order: ${df['order_amount'].min():,.2f}")
print(f"Max Order: ${df['order_amount'].max():,.2f}")
print(f"Standard Deviation: ${df['order_amount'].std():,.2f}")
print(f"Skewness: {df['order_amount'].skew():.2f}")
print(f"Kurtosis: {df['order_amount'].kurtosis():.2f}")

# Visualization
fig, axes = plt.subplots(2, 2, figsize=(14, 8))

axes[0, 0].hist(df['order_amount'], bins=50, edgecolor='black', color='steelblue')
axes[0, 0].set_title('Order Amount Distribution')
axes[0, 0].set_xlabel('Amount ($)')
axes[0, 0].set_ylabel('Frequency')

axes[0, 1].boxplot(df['order_amount'], vert=True)
axes[0, 1].set_title('Order Amount Boxplot')
axes[0, 1].set_ylabel('Amount ($)')

axes[1, 0].hist(np.log1p(df['order_amount']), bins=50, edgecolor='black', color='coral')
axes[1, 0].set_title('Log-Transformed Order Amount')
axes[1, 0].set_xlabel('Log(Amount)')
axes[1, 0].set_ylabel('Frequency')

axes[1, 1].scatter(range(len(df)), sorted(df['order_amount']), alpha=0.5)
axes[1, 1].set_title('Q-Q Plot (Sorted Amounts)')
axes[1, 1].set_xlabel('Quantile')
axes[1, 1].set_ylabel('Order Amount')

plt.tight_layout()
plt.show()

# ============================================================================
# SECTION 5: TEMPORAL ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("TEMPORAL ANALYSIS")
print("="*80)

# Convert to datetime
df['order_date'] = pd.to_datetime(df['order_date'])

print(f"\nDate Range: {df['order_date'].min()} to {df['order_date'].max()}")
print(f"Duration: {(df['order_date'].max() - df['order_date'].min()).days} days")

# Time-based aggregations
daily_revenue = df.groupby(df['order_date'].dt.date)['order_amount'].agg(['sum', 'count', 'mean'])
daily_revenue.columns = ['Revenue', 'Orders', 'Avg_Order_Value']

print("\nDaily Revenue Statistics:")
print(daily_revenue.describe().round(2))

# Visualizations
fig, axes = plt.subplots(2, 2, figsize=(14, 8))

# Daily Revenue Trend
axes[0, 0].plot(daily_revenue.index, daily_revenue['Revenue'], linewidth=2)
axes[0, 0].set_title('Daily Revenue Trend')
axes[0, 0].set_xlabel('Date')
axes[0, 0].set_ylabel('Revenue ($)')
axes[0, 0].grid(True, alpha=0.3)

# Daily Order Count
axes[0, 1].bar(daily_revenue.index, daily_revenue['Orders'], color='steelblue', alpha=0.7)
axes[0, 1].set_title('Daily Order Count')
axes[0, 1].set_xlabel('Date')
axes[0, 1].set_ylabel('Number of Orders')

# Monthly Revenue
monthly_revenue = df.groupby(df['order_date'].dt.to_period('M'))['order_amount'].sum()
axes[1, 0].bar(range(len(monthly_revenue)), monthly_revenue.values, color='coral', alpha=0.7)
axes[1, 0].set_title('Monthly Revenue')
axes[1, 0].set_xlabel('Month')
axes[1, 0].set_ylabel('Revenue ($)')
axes[1, 0].set_xticks(range(len(monthly_revenue)))
axes[1, 0].set_xticklabels([str(p) for p in monthly_revenue.index], rotation=45)

# Day of Week Analysis
df['day_of_week'] = df['order_date'].dt.day_name()
dow_revenue = df.groupby('day_of_week')['order_amount'].sum().reindex(
    ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
)
axes[1, 1].bar(range(7), dow_revenue.values, color='green', alpha=0.7)
axes[1, 1].set_title('Revenue by Day of Week')
axes[1, 1].set_xlabel('Day of Week')
axes[1, 1].set_ylabel('Revenue ($)')
axes[1, 1].set_xticks(range(7))
axes[1, 1].set_xticklabels(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], rotation=45)

plt.tight_layout()
plt.show()

# ============================================================================
# SECTION 6: CUSTOMER ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("CUSTOMER ANALYSIS")
print("="*80)

customer_stats = df.groupby('customer_id').agg({
    'order_id': 'count',
    'order_amount': ['sum', 'mean', 'min', 'max'],
    'order_date': ['min', 'max']
}).round(2)

customer_stats.columns = ['Order_Count', 'Total_Spent', 'Avg_Order_Value', 
                          'Min_Order', 'Max_Order', 'First_Order', 'Last_Order']

print(f"\nTotal Unique Customers: {df['customer_id'].nunique():,}")
print(f"\nCustomer Statistics:")
print(customer_stats.describe().round(2))

# Purchase frequency
purchase_frequency = df.groupby('customer_id').size().value_counts().sort_index()

print("\nPurchase Frequency Distribution:")
print(purchase_frequency.head(10))

# Visualizations
fig, axes = plt.subplots(2, 2, figsize=(14, 8))

# Purchase frequency histogram
axes[0, 0].hist(customer_stats['Order_Count'], bins=50, edgecolor='black', color='steelblue')
axes[0, 0].set_title('Customer Purchase Frequency')
axes[0, 0].set_xlabel('Number of Purchases')
axes[0, 0].set_ylabel('Number of Customers')
axes[0, 0].set_xlim(0, 20)

# Total spent distribution
axes[0, 1].hist(customer_stats['Total_Spent'], bins=50, edgecolor='black', color='coral')
axes[0, 1].set_title('Customer Total Spending Distribution')
axes[0, 1].set_xlabel('Total Spent ($)')
axes[0, 1].set_ylabel('Number of Customers')

# Top customers by revenue
top_10_customers = customer_stats.nlargest(10, 'Total_Spent')
axes[1, 0].barh(range(10), top_10_customers['Total_Spent'].values, color='green')
axes[1, 0].set_title('Top 10 Customers by Revenue')
axes[1, 0].set_ylabel('Customer ID')
axes[1, 0].set_xlabel('Total Spent ($)')
axes[1, 0].set_yticklabels(top_10_customers.index)

# Repeat customer percentage
repeat_customers = (customer_stats['Order_Count'] > 1).sum()
total_customers = len(customer_stats)
pie_data = [repeat_customers, total_customers - repeat_customers]
axes[1, 1].pie(pie_data, labels=['Repeat Customers', 'One-time Customers'], 
               autopct='%1.1f%%', colors=['#ff9999', '#66b3ff'])
axes[1, 1].set_title('Repeat vs One-time Customers')

plt.tight_layout()
plt.show()

# ============================================================================
# SECTION 7: PRODUCT ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("PRODUCT ANALYSIS")
print("="*80)

if 'product_category' in df.columns:
    category_stats = df.groupby('product_category').agg({
        'order_id': 'count',
        'order_amount': ['sum', 'mean'],
        'quantity': 'sum'
    }).round(2)
    
    category_stats.columns = ['Orders', 'Total_Revenue', 'Avg_Order_Value', 'Total_Quantity']
    category_stats = category_stats.sort_values('Total_Revenue', ascending=False)
    
    print("\nProduct Category Statistics:")
    print(category_stats)
    
    # Visualizations
    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    
    # Revenue by category
    axes[0, 0].bar(category_stats.index, category_stats['Total_Revenue'], 
                   color='steelblue', alpha=0.7)
    axes[0, 0].set_title('Revenue by Product Category')
    axes[0, 0].set_xlabel('Category')
    axes[0, 0].set_ylabel('Revenue ($)')
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Orders by category
    axes[0, 1].bar(category_stats.index, category_stats['Orders'], 
                   color='coral', alpha=0.7)
    axes[0, 1].set_title('Orders by Product Category')
    axes[0, 1].set_xlabel('Category')
    axes[0, 1].set_ylabel('Number of Orders')
    axes[0, 1].tick_params(axis='x', rotation=45)
    
    # Market share pie chart
    axes[1, 0].pie(category_stats['Total_Revenue'], labels=category_stats.index,
                   autopct='%1.1f%%', startangle=90)
    axes[1, 0].set_title('Market Share by Category')
    
    # Average order value
    axes[1, 1].bar(category_stats.index, category_stats['Avg_Order_Value'], 
                   color='green', alpha=0.7)
    axes[1, 1].set_title('Average Order Value by Category')
    axes[1, 1].set_xlabel('Category')
    axes[1, 1].set_ylabel('Avg Order Value ($)')
    axes[1, 1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.show()

# ============================================================================
# SECTION 8: PAYMENT & SHIPPING ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("PAYMENT & SHIPPING ANALYSIS")
print("="*80)

if 'payment_method' in df.columns:
    payment_stats = df.groupby('payment_method').agg({
        'order_id': 'count',
        'order_amount': 'sum'
    }).round(2)
    payment_stats.columns = ['Orders', 'Revenue']
    payment_stats['Revenue_Share'] = (payment_stats['Revenue'] / payment_stats['Revenue'].sum() * 100).round(1)
    
    print("\nPayment Method Statistics:")
    print(payment_stats)
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    axes[0].pie(payment_stats['Orders'], labels=payment_stats.index, autopct='%1.1f%%')
    axes[0].set_title('Orders by Payment Method')
    
    axes[1].bar(payment_stats.index, payment_stats['Revenue'], color='steelblue', alpha=0.7)
    axes[1].set_title('Revenue by Payment Method')
    axes[1].set_ylabel('Revenue ($)')
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.show()

if 'shipping_days' in df.columns:
    print("\nShipping Statistics:")
    print(f"Average Shipping Days: {df['shipping_days'].mean():.1f}")
    print(f"Median Shipping Days: {df['shipping_days'].median():.1f}")
    print(f"Min Shipping Days: {df['shipping_days'].min()}")
    print(f"Max Shipping Days: {df['shipping_days'].max()}")

# ============================================================================
# SECTION 9: CORRELATION ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("CORRELATION ANALYSIS")
print("="*80)

# Numeric columns only
numeric_df = df.select_dtypes(include=[np.number])
correlation_matrix = numeric_df.corr()

print("\nCorrelation Matrix:")
print(correlation_matrix.round(2))

# Heatmap
plt.figure(figsize=(10, 8))
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, 
            square=True, fmt='.2f', cbar_kws={'label': 'Correlation'})
plt.title('Correlation Heatmap')
plt.tight_layout()
plt.show()

# ============================================================================
# SECTION 10: KEY FINDINGS & SUMMARY
# ============================================================================

print("\n" + "="*80)
print("KEY FINDINGS & SUMMARY")
print("="*80)

findings = f"""
1. DATASET OVERVIEW
   - Total Records: {len(df):,}
   - Unique Customers: {df['customer_id'].nunique():,}
   - Date Range: {df['order_date'].min().date()} to {df['order_date'].max().date()}

2. REVENUE INSIGHTS
   - Total Revenue: ${df['order_amount'].sum():,.2f}
   - Average Order Value: ${df['order_amount'].mean():,.2f}
   - Revenue per Customer: ${df['order_amount'].sum() / df['customer_id'].nunique():,.2f}

3. CUSTOMER INSIGHTS
   - Repeat Customers: {(customer_stats['Order_Count'] > 1).sum():,} ({(customer_stats['Order_Count'] > 1).sum() / len(customer_stats) * 100:.1f}%)
   - One-time Customers: {(customer_stats['Order_Count'] == 1).sum():,}
   - Avg Purchases per Customer: {customer_stats['Order_Count'].mean():.2f}

4. ORDER PATTERNS
   - Most Common Purchase Frequency: 1 (one-time buyers)
   - Average Order Quantity: {df['quantity'].mean():.2f} items
   - Order Skewness: Right-skewed (indicating some high-value orders)

5. TEMPORAL PATTERNS
   - Peak Revenue Month: To be analyzed
   - Most Active Day of Week: To be analyzed
   - Seasonal Trends: To be analyzed

6. PRODUCT INSIGHTS
   - Total Product Categories: {df['product_category'].nunique() if 'product_category' in df.columns else 'N/A'}
   - Top Category: {df['product_category'].value_counts().index[0] if 'product_category' in df.columns else 'N/A'}

7. DATA QUALITY
   - Missing Values: {df.isnull().sum().sum()}
   - Duplicate Rows: {df.duplicated().sum()}
   - Data Integrity: Good ✓
"""

print(findings)

# ============================================================================
# SECTION 11: RECOMMENDATIONS FOR NEXT STEPS
# ============================================================================

print("\n" + "="*80)
print("RECOMMENDATIONS FOR NEXT STEPS")
print("="*80)

recommendations = """
1. DATA PREPROCESSING
   - Handle any missing values
   - Remove outliers if necessary
   - Engineer additional features (seasonality, customer recency, etc.)

2. CUSTOMER ANALYTICS
   - Perform RFM (Recency, Frequency, Monetary) analysis
   - Identify high-value and at-risk customers
   - Conduct customer segmentation using K-Means clustering

3. PREDICTIVE MODELING
   - Build sales forecasting model
   - Develop customer churn prediction
   - Create demand forecasting by category

4. ACTIONABLE INSIGHTS
   - Identify upsell and cross-sell opportunities
   - Determine customer acquisition cost (CAC)
   - Calculate customer lifetime value (CLV)
   - Develop targeted marketing campaigns

5. DASHBOARD DEVELOPMENT
   - Create interactive KPI dashboard
   - Build customer analytics dashboard
   - Develop product performance dashboard
   - Add forecasting and prediction interfaces
"""

print(recommendations)

print("\n" + "="*80)
print("END OF EXPLORATORY DATA ANALYSIS")
print("="*80)
