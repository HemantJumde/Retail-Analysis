# src/customer_analytics.py
"""Customer segmentation and RFM analysis"""

import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score
import matplotlib.pyplot as plt
import seaborn as sns

class RFMAnalysis:
    """Recency, Frequency, Monetary analysis"""
    
    def __init__(self, df, customer_col='customer_id', 
                 date_col='order_date', amount_col='order_amount'):
        self.df = df.copy()
        self.customer_col = customer_col
        self.date_col = date_col
        self.amount_col = amount_col
        self.reference_date = pd.to_datetime(df[date_col]).max()
        self.rfm = None
        
    def calculate_rfm(self):
        """Calculate RFM metrics for each customer"""
        
        # Recency: Days since last purchase
        recency = self.df.groupby(self.customer_col)[self.date_col].max()
        recency = (self.reference_date - recency).dt.days
        
        # Frequency: Number of transactions
        frequency = self.df.groupby(self.customer_col).size()
        
        # Monetary: Total amount spent
        monetary = self.df.groupby(self.customer_col)[self.amount_col].sum()
        
        # Combine into RFM dataframe
        self.rfm = pd.DataFrame({
            'Recency': recency,
            'Frequency': frequency,
            'Monetary': monetary
        })
        
        # Handle any missing values
        self.rfm = self.rfm.fillna(0)
        
        return self
    
    def score_rfm(self, r_quantiles=5, f_quantiles=5, m_quantiles=5):
        """Score each RFM metric (lower recency is better, higher frequency/monetary is better)"""
        
        # Quartile ranking (1-5, where 5 is best)
        self.rfm['R_Score'] = pd.qcut(self.rfm['Recency'], q=r_quantiles, 
                                       labels=range(r_quantiles, 0, -1), duplicates='drop')
        self.rfm['F_Score'] = pd.qcut(self.rfm['Frequency'], q=f_quantiles, 
                                       labels=range(1, f_quantiles+1), duplicates='drop')
        self.rfm['M_Score'] = pd.qcut(self.rfm['Monetary'], q=m_quantiles, 
                                       labels=range(1, m_quantiles+1), duplicates='drop')
        
        # Convert to numeric
        self.rfm['R_Score'] = pd.to_numeric(self.rfm['R_Score'])
        self.rfm['F_Score'] = pd.to_numeric(self.rfm['F_Score'])
        self.rfm['M_Score'] = pd.to_numeric(self.rfm['M_Score'])
        
        # Combined RFM Score
        self.rfm['RFM_Score'] = self.rfm['R_Score'] + self.rfm['F_Score'] + self.rfm['M_Score']
        
        return self
    
    def segment_customers(self):
        """Segment customers based on RFM scores"""
        
        def get_segment(r, f, m):
            """Determine segment based on RFM scores"""
            if r >= 4 and f >= 4:
                return 'Champions'
            elif r >= 3 and f >= 3:
                return 'Loyal'
            elif r >= 2 and f >= 3:
                return 'Potential Loyal'
            elif r >= 4 and f >= 2:
                return 'Recent High-Value'
            elif r >= 2:
                return 'At Risk'
            elif f >= 3:
                return 'Hibernating'
            else:
                return 'Lost'
        
        self.rfm['Segment'] = self.rfm.apply(
            lambda row: get_segment(row['R_Score'], row['F_Score'], row['M_Score']),
            axis=1
        )
        
        return self
    
    def get_segment_summary(self):
        """Get summary statistics for each segment"""
        summary = self.rfm.groupby('Segment').agg({
            'Recency': 'mean',
            'Frequency': ['mean', 'count'],
            'Monetary': 'mean',
            'RFM_Score': 'mean'
        }).round(2)
        
        summary.columns = ['Avg_Recency', 'Avg_Frequency', 'Customer_Count', 
                          'Avg_Monetary', 'Avg_RFM_Score']
        
        return summary.sort_values('Avg_Monetary', ascending=False)
    
    def get_rfm(self):
        """Return RFM dataframe"""
        return self.rfm


class CustomerSegmentation:
    """K-Means clustering for customer segmentation"""
    
    def __init__(self, df, rfm_features=['Recency', 'Frequency', 'Monetary']):
        self.df = df.copy()
        self.rfm_features = rfm_features
        self.scaler = StandardScaler()
        self.kmeans = None
        self.optimal_k = None
        
    def find_optimal_clusters(self, k_range=range(2, 11)):
        """Find optimal number of clusters using elbow method and silhouette score"""
        
        X_scaled = self.scaler.fit_transform(self.df[self.rfm_features])
        
        inertias = []
        silhouette_scores = []
        davies_bouldin_scores = []
        
        for k in k_range:
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            kmeans.fit(X_scaled)
            
            inertias.append(kmeans.inertia_)
            silhouette_scores.append(silhouette_score(X_scaled, kmeans.labels_))
            davies_bouldin_scores.append(davies_bouldin_score(X_scaled, kmeans.labels_))
        
        # Find elbow point (max silhouette score)
        self.optimal_k = k_range[np.argmax(silhouette_scores)]
        
        return {
            'k_range': list(k_range),
            'inertias': inertias,
            'silhouette_scores': silhouette_scores,
            'davies_bouldin_scores': davies_bouldin_scores,
            'optimal_k': self.optimal_k
        }
    
    def segment(self, n_clusters=4):
        """Perform K-Means clustering"""
        
        X_scaled = self.scaler.fit_transform(self.df[self.rfm_features])
        
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        self.df['Cluster'] = self.kmeans.fit_predict(X_scaled)
        
        return self
    
    def label_clusters(self, labels=None):
        """Label clusters with meaningful names"""
        
        if labels is None:
            # Auto label based on cluster characteristics
            cluster_stats = self.df.groupby('Cluster')[self.rfm_features].mean()
            
            # Label based on monetary value
            labels = {}
            sorted_clusters = cluster_stats['Monetary'].sort_values(ascending=False).index
            names = ['High-Value', 'Medium-Value', 'Low-Value', 'At-Risk']
            for i, cluster_id in enumerate(sorted_clusters):
                labels[cluster_id] = names[i]
        
        self.df['Cluster_Label'] = self.df['Cluster'].map(labels)
        return self
    
    def get_cluster_summary(self):
        """Get summary statistics for each cluster"""
        summary = self.df.groupby('Cluster_Label').agg({
            'Recency': 'mean',
            'Frequency': ['mean', 'count'],
            'Monetary': 'mean'
        }).round(2)
        
        summary.columns = ['Avg_Recency', 'Avg_Frequency', 'Customer_Count', 'Avg_Monetary']
        
        return summary
    
    def get_segments(self):
        """Return segmented dataframe"""
        return self.df


# Visualization functions
def plot_rfm_distribution(rfm_df):
    """Plot RFM score distributions"""
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    
    axes[0, 0].hist(rfm_df['Recency'], bins=30, edgecolor='black')
    axes[0, 0].set_title('Recency Distribution')
    axes[0, 0].set_xlabel('Days Since Purchase')
    
    axes[0, 1].hist(rfm_df['Frequency'], bins=30, edgecolor='black')
    axes[0, 1].set_title('Frequency Distribution')
    axes[0, 1].set_xlabel('Number of Purchases')
    
    axes[1, 0].hist(rfm_df['Monetary'], bins=30, edgecolor='black')
    axes[1, 0].set_title('Monetary Distribution')
    axes[1, 0].set_xlabel('Total Spent ($)')
    
    axes[1, 1].hist(rfm_df['RFM_Score'], bins=30, edgecolor='black', color='green')
    axes[1, 1].set_title('Combined RFM Score Distribution')
    axes[1, 1].set_xlabel('RFM Score')
    
    plt.tight_layout()
    return fig


def plot_cluster_comparison(segmented_df, features=['Recency', 'Frequency', 'Monetary']):
    """Compare cluster characteristics"""
    cluster_means = segmented_df.groupby('Cluster_Label')[features].mean()
    
    fig, ax = plt.subplots(figsize=(10, 6))
    cluster_means.plot(kind='bar', ax=ax)
    ax.set_title('Cluster Characteristics Comparison')
    ax.set_ylabel('Mean Value')
    ax.set_xlabel('Cluster')
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    return fig


def plot_elbow_curve(optimization_results):
    """Plot elbow curve for optimal cluster selection"""
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    
    k_range = optimization_results['k_range']
    
    # Inertia
    axes[0].plot(k_range, optimization_results['inertias'], 'bo-')
    axes[0].axvline(optimization_results['optimal_k'], color='r', linestyle='--')
    axes[0].set_title('Elbow Method')
    axes[0].set_xlabel('Number of Clusters')
    axes[0].set_ylabel('Inertia')
    
    # Silhouette Score
    axes[1].plot(k_range, optimization_results['silhouette_scores'], 'go-')
    axes[1].axvline(optimization_results['optimal_k'], color='r', linestyle='--')
    axes[1].set_title('Silhouette Score')
    axes[1].set_xlabel('Number of Clusters')
    axes[1].set_ylabel('Silhouette Score')
    
    # Davies-Bouldin Index
    axes[2].plot(k_range, optimization_results['davies_bouldin_scores'], 'ro-')
    axes[2].axvline(optimization_results['optimal_k'], color='r', linestyle='--')
    axes[2].set_title('Davies-Bouldin Index (Lower is Better)')
    axes[2].set_xlabel('Number of Clusters')
    axes[2].set_ylabel('Davies-Bouldin Index')
    
    plt.tight_layout()
    return fig


# Example usage
if __name__ == "__main__":
    # Load data
    df = pd.read_csv('data/processed/ecommerce_data_cleaned.csv')
    df['order_date'] = pd.to_datetime(df['order_date'])
    
    # RFM Analysis
    print("=" * 50)
    print("RFM ANALYSIS")
    print("=" * 50)
    
    rfm = RFMAnalysis(df)
    rfm.calculate_rfm().score_rfm().segment_customers()
    
    print("\nRFM Summary:")
    print(rfm.get_segment_summary())
    
    # Customer Segmentation
    print("\n" + "=" * 50)
    print("CUSTOMER SEGMENTATION (K-MEANS)")
    print("=" * 50)
    
    segmentation = CustomerSegmentation(rfm.get_rfm())
    optimization = segmentation.find_optimal_clusters()
    
    print(f"\nOptimal number of clusters: {optimization['optimal_k']}")
    
    segmentation.segment(n_clusters=4).label_clusters()
    
    print("\nCluster Summary:")
    print(segmentation.get_cluster_summary())
