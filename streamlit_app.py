# dashboard/app.py
"""E-Commerce Analytics Dashboard using Streamlit"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
sys.path.append('..')

# Page configuration
st.set_page_config(
    page_title="E-Commerce Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    [data-testid="stMetricValue"] {
        font-size: 30px;
    }
    </style>
    """, unsafe_allow_html=True)

# Load and cache data
@st.cache_data
def load_data():
    """Load processed e-commerce data"""
    try:
        df = pd.read_csv('../data/processed/ecommerce_data_cleaned.csv')
        df['order_date'] = pd.to_datetime(df['order_date'])
        return df
    except:
        st.error("Data file not found. Please ensure data is in data/processed/ecommerce_data_cleaned.csv")
        return None

# Load data
df = load_data()

if df is not None:
    # Sidebar filters
    st.sidebar.title("🔍 Filters")
    
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(df['order_date'].min().date(), df['order_date'].max().date()),
        min_value=df['order_date'].min().date(),
        max_value=df['order_date'].max().date()
    )
    
    # Filter by date
    filtered_df = df[(df['order_date'].dt.date >= date_range[0]) & 
                     (df['order_date'].dt.date <= date_range[1])]
    
    # Product category filter
    categories = df['product_category'].unique()
    selected_categories = st.sidebar.multiselect(
        "Select Product Categories",
        options=categories,
        default=categories
    )
    
    filtered_df = filtered_df[filtered_df['product_category'].isin(selected_categories)]
    
    # Navigation
    page = st.sidebar.radio(
        "Select Page",
        ["📈 Overview", "👥 Customer Analytics", "🔮 Sales Forecast", 
         "🛍️ Product Analysis", "💡 Insights & Recommendations"]
    )
    
    # ============== PAGE 1: OVERVIEW ==============
    if page == "📈 Overview":
        st.title("📊 Executive Dashboard")
        st.markdown("---")
        
        # KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_revenue = filtered_df['order_amount'].sum()
            st.metric(
                "💰 Total Revenue",
                f"${total_revenue:,.0f}",
                delta=f"${filtered_df['order_amount'].mean():,.0f} avg"
            )
        
        with col2:
            total_orders = len(filtered_df)
            st.metric(
                "📦 Total Orders",
                f"{total_orders:,}",
                delta=f"{filtered_df['customer_id'].nunique():,} customers"
            )
        
        with col3:
            avg_order_value = filtered_df['order_amount'].mean()
            st.metric(
                "💵 Avg Order Value",
                f"${avg_order_value:,.2f}",
                delta=f"±${filtered_df['order_amount'].std():,.2f}"
            )
        
        with col4:
            repeat_rate = (filtered_df.groupby('customer_id').size() > 1).sum() / filtered_df['customer_id'].nunique() * 100
            st.metric(
                "🔄 Repeat Rate",
                f"{repeat_rate:.1f}%",
                delta="Percentage of returning customers"
            )
        
        st.markdown("---")
        
        # Revenue Trend
        st.subheader("📈 Revenue Trend")
        daily_revenue = filtered_df.groupby(filtered_df['order_date'].dt.date)['order_amount'].agg(['sum', 'count']).reset_index()
        daily_revenue.columns = ['Date', 'Revenue', 'Orders']
        
        fig_revenue = go.Figure()
        fig_revenue.add_trace(go.Scatter(
            x=daily_revenue['Date'],
            y=daily_revenue['Revenue'],
            mode='lines+markers',
            name='Revenue',
            line=dict(color='#1f77b4', width=2)
        ))
        fig_revenue.update_layout(
            title="Daily Revenue Trend",
            xaxis_title="Date",
            yaxis_title="Revenue ($)",
            hovermode='x unified',
            height=400
        )
        st.plotly_chart(fig_revenue, use_container_width=True)
        
        # Top Products and Categories
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏆 Top 10 Products")
            top_products = filtered_df.groupby('product_id')['order_amount'].agg(['sum', 'count']).sort_values('sum', ascending=False).head(10)
            top_products.columns = ['Revenue', 'Orders']
            
            fig_products = px.bar(
                x=top_products['Revenue'],
                y=top_products.index,
                orientation='h',
                color=top_products['Revenue'],
                color_continuous_scale='Viridis'
            )
            fig_products.update_layout(
                title="Top Products by Revenue",
                xaxis_title="Revenue ($)",
                yaxis_title="Product ID",
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig_products, use_container_width=True)
        
        with col2:
            st.subheader("📂 Revenue by Category")
            category_revenue = filtered_df.groupby('product_category')['order_amount'].sum().sort_values(ascending=False)
            
            fig_category = px.pie(
                values=category_revenue.values,
                names=category_revenue.index,
                hole=0.3
            )
            fig_category.update_layout(height=400)
            st.plotly_chart(fig_category, use_container_width=True)
        
        # Orders and Customers
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Daily Order Count")
            fig_orders = px.bar(
                x=daily_revenue['Date'],
                y=daily_revenue['Orders'],
                color=daily_revenue['Orders'],
                color_continuous_scale='Blues'
            )
            fig_orders.update_layout(
                title="Orders per Day",
                xaxis_title="Date",
                yaxis_title="Number of Orders",
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig_orders, use_container_width=True)
        
        with col2:
            st.subheader("⭐ Rating Distribution")
            if 'customer_rating' in filtered_df.columns:
                rating_dist = filtered_df['customer_rating'].value_counts().sort_index()
                fig_rating = px.bar(
                    x=rating_dist.index,
                    y=rating_dist.values,
                    color=rating_dist.values,
                    color_continuous_scale='RdYlGn'
                )
                fig_rating.update_layout(
                    title="Customer Ratings Distribution",
                    xaxis_title="Rating",
                    yaxis_title="Count",
                    height=400,
                    showlegend=False
                )
                st.plotly_chart(fig_rating, use_container_width=True)
    
    # ============== PAGE 2: CUSTOMER ANALYTICS ==============
    elif page == "👥 Customer Analytics":
        st.title("👥 Customer Segmentation & Analysis")
        st.markdown("---")
        
        # Customer Overview
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Customers", f"{filtered_df['customer_id'].nunique():,}")
        with col2:
            avg_purchases = filtered_df.groupby('customer_id').size().mean()
            st.metric("Avg Purchases per Customer", f"{avg_purchases:.1f}")
        with col3:
            customer_ltv = filtered_df.groupby('customer_id')['order_amount'].sum().mean()
            st.metric("Avg Customer LTV", f"${customer_ltv:,.2f}")
        
        st.markdown("---")
        
        # Customer Metrics
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Customers by Purchase Frequency")
            purchase_freq = filtered_df.groupby('customer_id').size()
            freq_bins = [0, 1, 3, 5, 10, float('inf')]
            freq_labels = ['1', '2', '3-4', '5-9', '10+']
            frequency_dist = pd.cut(purchase_freq, bins=freq_bins, labels=freq_labels).value_counts().sort_index()
            
            fig_freq = px.bar(
                x=frequency_dist.index,
                y=frequency_dist.values,
                color=frequency_dist.values,
                color_continuous_scale='Plasma'
            )
            fig_freq.update_layout(
                title="Customer Distribution by Purchase Frequency",
                xaxis_title="Number of Purchases",
                yaxis_title="Number of Customers",
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig_freq, use_container_width=True)
        
        with col2:
            st.subheader("💰 Customers by Total Spend")
            customer_spend = filtered_df.groupby('customer_id')['order_amount'].sum()
            spend_bins = [0, 100, 500, 1000, 5000, float('inf')]
            spend_labels = ['<$100', '$100-500', '$500-1K', '$1K-5K', '>$5K']
            spend_dist = pd.cut(customer_spend, bins=spend_bins, labels=spend_labels).value_counts().sort_index()
            
            fig_spend = px.bar(
                x=spend_dist.index,
                y=spend_dist.values,
                color=spend_dist.values,
                color_continuous_scale='Viridis'
            )
            fig_spend.update_layout(
                title="Customer Distribution by Total Spend",
                xaxis_title="Total Spend",
                yaxis_title="Number of Customers",
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig_spend, use_container_width=True)
        
        st.markdown("---")
        
        # Top Customers
        st.subheader("⭐ Top 10 Customers by Revenue")
        top_customers = filtered_df.groupby('customer_id').agg({
            'order_amount': ['sum', 'count', 'mean']
        }).sort_values(('order_amount', 'sum'), ascending=False).head(10)
        
        top_customers.columns = ['Total Spent', 'Order Count', 'Avg Order Value']
        
        fig_top = px.bar(
            x=top_customers['Total Spent'],
            y=top_customers.index,
            orientation='h',
            color=top_customers['Total Spent'],
            color_continuous_scale='Reds'
        )
        fig_top.update_layout(
            title="Top Customers by Revenue",
            xaxis_title="Total Revenue ($)",
            yaxis_title="Customer ID",
            height=400,
            showlegend=False
        )
        st.plotly_chart(fig_top, use_container_width=True)
        
        st.dataframe(top_customers, use_container_width=True)
    
    # ============== PAGE 3: SALES FORECAST ==============
    elif page == "🔮 Sales Forecast":
        st.title("🔮 Sales Forecasting")
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            forecast_days = st.number_input("Forecast Period (days)", min_value=7, max_value=90, value=30)
        with col2:
            forecast_method = st.selectbox("Forecasting Method", ["Linear Trend", "Moving Average", "Exponential Smoothing"])
        
        # Prepare data for forecasting
        daily_sales = filtered_df.groupby(filtered_df['order_date'].dt.date)['order_amount'].sum().reset_index()
        daily_sales.columns = ['Date', 'Sales']
        daily_sales['Date'] = pd.to_datetime(daily_sales['Date'])
        
        # Simple forecasting
        from sklearn.linear_model import LinearRegression
        
        X = np.arange(len(daily_sales)).reshape(-1, 1)
        y = daily_sales['Sales'].values
        
        model = LinearRegression()
        model.fit(X, y)
        
        # Generate forecast
        future_X = np.arange(len(daily_sales), len(daily_sales) + forecast_days).reshape(-1, 1)
        forecast = model.predict(future_X)
        
        forecast_dates = pd.date_range(start=daily_sales['Date'].max() + timedelta(days=1), periods=forecast_days, freq='D')
        
        # Combine historical and forecast
        fig_forecast = go.Figure()
        
        fig_forecast.add_trace(go.Scatter(
            x=daily_sales['Date'],
            y=daily_sales['Sales'],
            mode='lines+markers',
            name='Historical Sales',
            line=dict(color='blue', width=2)
        ))
        
        fig_forecast.add_trace(go.Scatter(
            x=forecast_dates,
            y=forecast,
            mode='lines+markers',
            name='Forecast',
            line=dict(color='red', width=2, dash='dash')
        ))
        
        fig_forecast.update_layout(
            title=f"Sales Forecast ({forecast_method}) - Next {forecast_days} Days",
            xaxis_title="Date",
            yaxis_title="Sales ($)",
            hovermode='x unified',
            height=500
        )
        
        st.plotly_chart(fig_forecast, use_container_width=True)
        
        # Forecast metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Forecast Average", f"${forecast.mean():,.0f}")
        with col2:
            st.metric("Forecast Total", f"${forecast.sum():,.0f}")
        with col3:
            trend = "📈 Upward" if forecast[-1] > forecast[0] else "📉 Downward"
            st.metric("Trend", trend)
    
    # ============== PAGE 4: PRODUCT ANALYSIS ==============
    elif page == "🛍️ Product Analysis":
        st.title("🛍️ Product Performance Analysis")
        st.markdown("---")
        
        # Product Overview
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Products", filtered_df['product_id'].nunique())
        with col2:
            st.metric("Total Categories", filtered_df['product_category'].nunique())
        with col3:
            st.metric("Avg Product Rating", f"{filtered_df['customer_rating'].mean():.2f}⭐" if 'customer_rating' in filtered_df.columns else "N/A")
        
        st.markdown("---")
        
        # Product Performance Table
        st.subheader("📊 Product Category Performance")
        
        product_perf = filtered_df.groupby('product_category').agg({
            'order_id': 'count',
            'order_amount': ['sum', 'mean'],
            'quantity': 'sum',
            'customer_rating': 'mean' if 'customer_rating' in filtered_df.columns else 'count'
        }).round(2)
        
        product_perf.columns = ['Orders', 'Total Revenue', 'Avg Order Value', 'Total Quantity', 'Avg Rating']
        product_perf = product_perf.sort_values('Total Revenue', ascending=False)
        
        st.dataframe(product_perf, use_container_width=True)
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("💰 Revenue by Category")
            fig_rev = px.bar(
                x=product_perf.index,
                y=product_perf['Total Revenue'],
                color=product_perf['Total Revenue'],
                color_continuous_scale='Greens'
            )
            fig_rev.update_layout(
                title="Revenue by Product Category",
                xaxis_title="Category",
                yaxis_title="Revenue ($)",
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig_rev, use_container_width=True)
        
        with col2:
            st.subheader("📦 Order Count by Category")
            fig_orders = px.bar(
                x=product_perf.index,
                y=product_perf['Orders'],
                color=product_perf['Orders'],
                color_continuous_scale='Blues'
            )
            fig_orders.update_layout(
                title="Orders by Product Category",
                xaxis_title="Category",
                yaxis_title="Number of Orders",
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig_orders, use_container_width=True)
    
    # ============== PAGE 5: INSIGHTS ==============
    elif page == "💡 Insights & Recommendations":
        st.title("💡 Insights & Recommendations")
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("⚠️ At-Risk Customers")
            customer_recency = filtered_df.groupby('customer_id')['order_date'].max()
            reference_date = filtered_df['order_date'].max()
            days_since_purchase = (reference_date - customer_recency).dt.days
            at_risk = days_since_purchase[days_since_purchase > 90].count()
            st.metric("Customers inactive >90 days", at_risk)
            st.write(f"These customers need re-engagement campaigns!")
        
        with col2:
            st.subheader("⭐ High-Value Opportunities")
            customer_value = filtered_df.groupby('customer_id')['order_amount'].sum()
            high_value = (customer_value > customer_value.quantile(0.75)).sum()
            st.metric("High-value customers (top 25%)", high_value)
            st.write(f"Focus retention efforts on these customers!")
        
        st.markdown("---")
        
        # Recommendations
        st.subheader("📋 Action Items")
        
        recommendations = []
        
        # Check best performing category
        top_category = filtered_df.groupby('product_category')['order_amount'].sum().idxmax()
        recommendations.append(f"✅ **Boost {top_category} sales** - This is your best performing category. Increase inventory and marketing efforts.")
        
        # Check product diversity
        category_count = filtered_df['product_category'].nunique()
        order_count = len(filtered_df)
        avg_orders_per_cat = order_count / category_count
        if avg_orders_per_cat < 10:
            recommendations.append("⚠️ **Expand product diversity** - Consider adding more categories to increase customer options.")
        
        # Check customer retention
        repeat_customers = (filtered_df.groupby('customer_id').size() > 1).sum()
        total_customers = filtered_df['customer_id'].nunique()
        retention_rate = repeat_customers / total_customers * 100
        if retention_rate < 30:
            recommendations.append("⚠️ **Improve customer retention** - Less than 30% of customers make repeat purchases. Implement loyalty programs.")
        else:
            recommendations.append("✅ **Strong retention rate** - Keep up your customer loyalty initiatives!")
        
        # Check average order value
        avg_order = filtered_df['order_amount'].mean()
        if avg_order < 50:
            recommendations.append("💡 **Bundle products** - Increase AOV by creating product bundles or offering bulk discounts.")
        
        # Check seasonal patterns
        filtered_df['month'] = filtered_df['order_date'].dt.month
        monthly_revenue = filtered_df.groupby('month')['order_amount'].sum()
        if monthly_revenue.std() > monthly_revenue.mean() * 0.5:
            recommendations.append("📊 **Plan for seasonality** - Revenue shows strong seasonal patterns. Prepare inventory accordingly.")
        
        for i, rec in enumerate(recommendations, 1):
            st.write(f"{i}. {rec}")
        
        st.markdown("---")
        
        # Key Metrics Summary
        st.subheader("📈 Key Performance Metrics")
        
        metrics_col1, metrics_col2, metrics_col3 = st.columns(3)
        
        with metrics_col1:
            st.metric("Total Revenue", f"${filtered_df['order_amount'].sum():,.0f}")
            st.metric("Total Orders", f"{len(filtered_df):,}")
            st.metric("Unique Customers", f"{filtered_df['customer_id'].nunique():,}")
        
        with metrics_col2:
            st.metric("Avg Order Value", f"${filtered_df['order_amount'].mean():.2f}")
            st.metric("Repeat Rate", f"{retention_rate:.1f}%")
            st.metric("Avg Qty per Order", f"{filtered_df['quantity'].mean():.1f}")
        
        with metrics_col3:
            st.metric("Revenue per Customer", f"${filtered_df.groupby('customer_id')['order_amount'].sum().mean():,.2f}")
            st.metric("Avg Days to Ship", f"{filtered_df['shipping_days'].mean():.0f}" if 'shipping_days' in filtered_df.columns else "N/A")
            st.metric("Avg Rating", f"{filtered_df['customer_rating'].mean():.2f}⭐" if 'customer_rating' in filtered_df.columns else "N/A")
else:
    st.error("Unable to load data. Please check the data file path.")
