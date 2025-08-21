import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import os


def create_sample_data(num_customers=1000, avg_stocks_per_customer=5):
    """
    Create sample customer and stock assets data for demonstration purposes
    """
    np.random.seed(42)  # For reproducible results

    # Create sample customer data with Vietnamese provinces
    provinces = ['Hà Nội', 'Hồ Chí Minh', 'Đà Nẵng', 'Hải Phòng', 'Cần Thơ', 'Nha Trang']
    genders = ['Nam', 'Nữ']

    data = {
        'username': [f'user{i}' for i in range(num_customers)],
        'fullname': [f'Customer {i}' for i in range(num_customers)],
        'date_of_birth': pd.date_range(start='1960-01-01', end='2000-01-01', periods=num_customers),
        'province_name': np.random.choice(provinces, num_customers),
        'sex': np.random.choice(genders, num_customers),
        'acctno': [f'A{i:06d}' for i in range(num_customers)],
        'type': np.random.choice(['Normal', 'Premium', 'VIP'], num_customers),
        'custid': [f'C{i:06d}' for i in range(num_customers)],
        'user_id': [f'U{i:06d}' for i in range(num_customers)],
        'contract_status': np.random.choice(['completed', 'contractive', 'undefined'], num_customers,
                                            p=[0.8, 0.15, 0.05]),
        'open_date_custid': pd.date_range(start='2015-01-01', end='2023-01-01', periods=num_customers),
        'pro_investor_flag': np.random.choice([0, 1], num_customers, p=[0.9, 0.1]),
        'active_flag': np.random.choice([0, 1], num_customers, p=[0.05, 0.95]),
        'fee_rate': np.random.uniform(0.1, 0.5, num_customers),
        'nav': np.random.exponential(scale=500000000, size=num_customers),  # Net Asset Value
        'nav_dstock': np.random.exponential(scale=300000000, size=num_customers),  # Stock Value
        'avg_90days_dstock': np.random.exponential(scale=250000000, size=num_customers),  # 90-day average stock value
        'avg_90days_nav': np.random.exponential(scale=400000000, size=num_customers),  # 90-day average NAV
        'avg_90days_match_value': np.random.exponential(scale=100000000, size=num_customers),  # Trading activity
        'roi': np.random.normal(0.08, 0.2, num_customers),  # Return on Investment
        'avg_90days_roi': np.random.normal(0.05, 0.15, num_customers),  # 90-day average ROI
        'debt_margin': np.random.exponential(scale=200000000, size=num_customers) * np.random.choice([0, 1],
                                                                                                     num_customers,
                                                                                                     p=[0.6, 0.4]),
        # Margin debt
        'avg_90days_debt_amt': np.random.exponential(scale=150000000, size=num_customers) * np.random.choice([0, 1],
                                                                                                             num_customers,
                                                                                                             p=[0.6,
                                                                                                                0.4]),
        # 90-day average debt
        'debt_rate': np.random.uniform(0.08, 0.15, num_customers),  # Debt interest rate
        'pct_nav_change': np.random.normal(0.001, 0.02, num_customers),  # NAV percentage change
        'in_amt': np.random.exponential(scale=100000000, size=num_customers),  # Money deposited
        'out_amt': np.random.exponential(scale=80000000, size=num_customers),  # Money withdrawn
        'total_cash_amt': np.random.exponential(scale=50000000, size=num_customers)  # Total cash
    }

    cust_info = pd.DataFrame(data)
    cust_info['net_amt'] = cust_info['in_amt'] - cust_info['out_amt']  # Net money flow

    # Create sample stock assets data
    sectors = ['Ngân hàng', 'Bất động sản', 'Xây dựng', 'Công nghệ', 'Tiêu dùng', 'Năng lượng', 'Y tế', 'Viễn thông']
    symbols = []

    for sector in sectors:
        prefix = ''.join([c[0] for c in sector.split()])
        for i in range(10):
            symbols.append((f"{prefix}{i:02d}", sector))

    num_records = len(cust_info) * avg_stocks_per_customer

    sampled_indices = np.random.choice(len(cust_info), num_records, replace=True)
    sampled_symbols = np.random.choice(len(symbols), num_records, replace=True)

    data = {
        'acct_no': cust_info.iloc[sampled_indices]['acctno'].values,
        'type': cust_info.iloc[sampled_indices]['type'].values,
        'cust_id': cust_info.iloc[sampled_indices]['custid'].values,
        'user_id': cust_info.iloc[sampled_indices]['user_id'].values,
        'full_name': cust_info.iloc[sampled_indices]['fullname'].values,
        'symbol': [symbols[i][0] for i in sampled_symbols],
        'sector': [symbols[i][1] for i in sampled_symbols],
    }

    data['total_quantity'] = np.random.lognormal(8, 1, num_records).astype(int)
    data['trade_quantity'] = (data['total_quantity'] * np.random.uniform(0.7, 1.0, num_records)).astype(int)
    data['cost_price'] = np.random.lognormal(3, 0.5, num_records) * 1000

    change_ratio = np.random.normal(1.05, 0.2, num_records)
    data['market_price'] = data['cost_price'] * change_ratio

    data['cost_value'] = data['total_quantity'] * data['cost_price']
    data['market_value'] = data['total_quantity'] * data['market_price']
    data['pnl'] = data['market_value'] - data['cost_value']
    data['pnl_ratio'] = data['pnl'] / data['cost_value'] * 100

    data['deposit_quantity'] = (data['total_quantity'] * np.random.uniform(0, 0.1, num_records)).astype(int)
    data['pending_quantity'] = (data['total_quantity'] * np.random.uniform(0, 0.05, num_records)).astype(int)
    data['mortage_quantity'] = (data['total_quantity'] * np.random.uniform(0, 0.2, num_records) *
                                np.random.choice([0, 1], num_records, p=[0.8, 0.2])).astype(int)
    data['total_blocked_quantity'] = data['deposit_quantity'] + data['pending_quantity'] + data['mortage_quantity']

    stock_assets = pd.DataFrame(data)

    return cust_info, stock_assets


def prepare_customer_data(cust_info, stock_assets):
    """
    Prepare customer data with portfolio metrics and create meaningful segments

    This function:
    1. Summarizes each customer's portfolio (total value, profit/loss, number of stocks)
    2. Groups customers into segments based on investment size, trading activity, and performance
    """
    # Create portfolio summary for each customer
    customer_portfolio_summary = stock_assets.groupby('cust_id').agg({
        'market_value': 'sum',  # Total current value of portfolio
        'cost_value': 'sum',  # Total purchase value of portfolio
        'pnl': 'sum',  # Total profit/loss
        'symbol': pd.Series.nunique,  # Number of unique stocks owned
        'total_quantity': 'sum',  # Total shares owned
        'sector': lambda x: list(x)  # List of sectors invested in
    }).rename(columns={
        'symbol': 'num_symbols',
        'sector': 'sectors'
    })

    # Calculate overall portfolio performance
    customer_portfolio_summary['portfolio_pnl_ratio'] = (
            customer_portfolio_summary['pnl'] / customer_portfolio_summary['cost_value'] * 100
    )

    # Calculate sector allocation (which sectors the customer prefers)
    def calculate_sector_allocation(sectors):
        sector_counts = {}
        for s in sectors:
            if s in sector_counts:
                sector_counts[s] += 1
            else:
                sector_counts[s] = 1
        return sector_counts

    customer_portfolio_summary['sector_allocation'] = customer_portfolio_summary['sectors'].apply(
        calculate_sector_allocation)

    # Merge with customer info to get complete customer profile
    customer_portfolio_summary = customer_portfolio_summary.merge(
        cust_info[['custid', 'nav', 'avg_90days_nav', 'avg_90days_match_value',
                   'roi', 'debt_margin', 'province_name', 'sex', 'date_of_birth', 'type']],
        left_index=True, right_on='custid'
    )

    # Calculate age from date of birth
    customer_portfolio_summary['age'] = (pd.Timestamp.now().year - customer_portfolio_summary['date_of_birth'].dt.year)

    # ------ CREATE CUSTOMER SEGMENTS (KEY FOCUS FOR CUSTOMER ASSISTANTS) ------

    # Segment 1: By Investment Size (NAV)
    def nav_segment(nav):
        """Group customers by their total investment amount"""
        if nav > 1_000_000_000:  # Over 1 billion VND (PLATINUM)
            return 'Platinum'
        elif nav > 500_000_000:  # 500 million to 1 billion VND (GOLD)
            return 'Gold'
        elif nav > 100_000_000:  # 100 million to 500 million VND (SILVER)
            return 'Silver'
        else:  # Under 100 million VND (BRONZE)
            return 'Bronze'

    customer_portfolio_summary['nav_segment'] = customer_portfolio_summary['nav'].apply(nav_segment)

    # Segment 2: By Trading Activity
    def trading_segment(match_value):
        """Group customers by how actively they trade"""
        if match_value > 200_000_000:  # Over 200 million VND in 90 days (ACTIVE)
            return 'Active Trader'
        elif match_value > 50_000_000:  # 50-200 million VND in 90 days (REGULAR)
            return 'Regular Trader'
        else:  # Under 50 million VND in 90 days (PASSIVE)
            return 'Passive Trader'

    customer_portfolio_summary['trading_segment'] = customer_portfolio_summary['avg_90days_match_value'].apply(
        trading_segment)

    # Segment 3: By Margin Usage (do they borrow money to invest?)
    customer_portfolio_summary['margin_segment'] = np.where(
        customer_portfolio_summary['debt_margin'] > 0, 'Margin User', 'Non-margin User'
    )

    # Segment 4: By Performance (ROI)
    def roi_segment(roi):
        """Group customers by their portfolio performance"""
        if roi > 15:  # Above 15% return (HIGH)
            return 'High Performer'
        elif roi > 0:  # 0-15% return (MODERATE)
            return 'Moderate Performer'
        else:  # Negative return (UNDER)
            return 'Underperformer'

    customer_portfolio_summary['roi_segment'] = customer_portfolio_summary['portfolio_pnl_ratio'].apply(roi_segment)

    return customer_portfolio_summary


def perform_clustering(customer_portfolio_summary, n_clusters=4):
    """
    Perform automatic grouping (clustering) of customers based on multiple factors

    This finds natural groups in your customer base that might not be obvious
    by looking at individual factors.
    """
    # Select important features for clustering
    clustering_features = [
        'nav',  # Total investment amount
        'avg_90days_match_value',  # Trading activity
        'portfolio_pnl_ratio',  # Performance
        'debt_margin',  # Margin usage
        'num_symbols',  # Portfolio diversification
        'market_value'  # Current portfolio value
    ]

    # Remove rows with missing values
    clustering_data = customer_portfolio_summary[clustering_features].dropna()

    # Standardize data (make all features comparable)
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(clustering_data)

    # Perform K-means clustering to find natural customer groups
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    kmeans.fit(scaled_data)

    # Calculate how well different numbers of clusters would work
    inertia = []
    k_range = range(1, 11)
    for k in k_range:
        kmeans_temp = KMeans(n_clusters=k, random_state=42)
        kmeans_temp.fit(scaled_data)
        inertia.append(kmeans_temp.inertia_)

    # Save cluster results
    result_df = customer_portfolio_summary.copy()
    result_df.loc[clustering_data.index, 'cluster'] = kmeans.labels_

    # Apply PCA for visualization (simplify to 2D for plotting)
    pca = PCA(n_components=2)
    pca_result = pca.fit_transform(scaled_data)

    pca_df = pd.DataFrame(data=pca_result, columns=['PC1', 'PC2'])
    pca_df['cluster'] = kmeans.labels_
    pca_df['nav_segment'] = result_df.loc[clustering_data.index, 'nav_segment'].values
    pca_df['roi_segment'] = result_df.loc[clustering_data.index, 'roi_segment'].values
    pca_df['trading_segment'] = result_df.loc[clustering_data.index, 'trading_segment'].values

    return result_df, pca_df, k_range, inertia


def create_output_dir():
    """Create output directory for saving visualizations"""
    output_dir = '../customer_segmentation_output'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    return output_dir


def plot_elbow_method(k_range, inertia, output_dir=None):
    """
    Generate elbow method plot to determine optimal number of clusters
    (Technical chart - helps determine the best number of customer groups)
    """
    plt.figure(figsize=(10, 6))
    plt.plot(k_range, inertia, 'bo-')
    plt.xlabel('Number of clusters (k)')
    plt.ylabel('Inertia')
    plt.title('Elbow Method for Optimal k')
    plt.grid(True)

    if output_dir:
        path = f"{output_dir}/elbow_method.png"
        plt.savefig(path)
        plt.close()
        return path
    else:
        return plt.gcf()


def plot_cluster_scatter(pca_df, output_dir=None):
    """
    Generate scatter plot showing how customers group together
    This helps visualize the natural customer segments
    """
    plt.figure(figsize=(10, 8))
    scatter = sns.scatterplot(
        x='PC1', y='PC2',
        hue='cluster',
        data=pca_df,
        palette='viridis',
        s=50,
        alpha=0.7
    )
    plt.title('Customer Segmentation Clusters')
    plt.xlabel('Principal Component 1')
    plt.ylabel('Principal Component 2')
    plt.legend(title='Cluster')

    if output_dir:
        path = f"{output_dir}/cluster_scatter.png"
        plt.savefig(path)
        plt.close()
        return path
    else:
        return plt.gcf()


def plot_segment_distribution(customer_data, segment_col, title, output_dir=None):
    """
    Generate bar plot showing number of customers in each segment
    This helps understand the distribution of your customer base
    """
    plt.figure(figsize=(10, 6))
    ax = sns.countplot(x=segment_col, data=customer_data, palette='Blues_r')
    plt.title(title)
    plt.xlabel('Segment')
    plt.ylabel('Number of Customers')
    plt.xticks(rotation=45)

    # Add count labels on top of bars
    for p in ax.patches:
        ax.annotate(f'{int(p.get_height())}',
                    (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='bottom',
                    xytext=(0, 5), textcoords='offset points')

    plt.tight_layout()

    if output_dir:
        path = f"{output_dir}/{segment_col}_distribution.png"
        plt.savefig(path)
        plt.close()
        return path
    else:
        return plt.gcf()


def plot_segment_profiles(customer_data, segment_col, features, output_dir=None):
    """
    Generate heatmap showing the characteristics of each customer segment
    This helps understand what makes each segment unique
    """
    # Calculate average values for each segment
    segment_profiles = customer_data.groupby(segment_col)[features].mean()

    # Normalize for better visualization
    normalized_profiles = segment_profiles.copy()
    for col in normalized_profiles.columns:
        normalized_profiles[col] = (normalized_profiles[col] - normalized_profiles[col].min()) / \
                                   (normalized_profiles[col].max() - normalized_profiles[col].min())

    plt.figure(figsize=(12, len(segment_profiles) * 0.8))
    sns.heatmap(normalized_profiles, annot=segment_profiles.round(2),
                cmap='YlGnBu', fmt='.2f', cbar_kws={'label': 'Normalized Value'})
    plt.title(f'{segment_col} Profiles - Key Characteristics')
    plt.ylabel(segment_col)
    plt.tight_layout()

    if output_dir:
        path = f"{output_dir}/{segment_col}_profiles.png"
        plt.savefig(path)
        plt.close()
        return path
    else:
        return plt.gcf()


def plot_sector_distribution(customer_data, sector_col='sectors', segment_col='nav_segment', output_dir=None):
    """
    Generate heatmap showing which market sectors different customer segments prefer
    This helps understand investment preferences of each segment
    """

    def get_sector_distribution(group):
        all_sectors = []
        for sectors_list in group[sector_col]:
            all_sectors.extend(sectors_list)

        sector_counts = pd.Series(all_sectors).value_counts()
        return sector_counts / sector_counts.sum()

    # Calculate sector distribution by segment
    segment_sector_distribution = customer_data.groupby(segment_col).apply(
        get_sector_distribution, include_groups=False).unstack().fillna(0)

    plt.figure(figsize=(12, 8))
    sns.heatmap(segment_sector_distribution, annot=True, cmap='YlGnBu', fmt='.2f')
    plt.title(f'Sector Preferences by {segment_col}')
    plt.ylabel(segment_col)
    plt.xlabel('Sector')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    if output_dir:
        path = f"{output_dir}/sector_distribution.png"
        plt.savefig(path)
        plt.close()
        return path
    else:
        return plt.gcf()


def plot_age_distribution(customer_data, segment_col='nav_segment', output_dir=None):
    """
    Plot the age distribution across different customer segments
    This helps understand the age demographics of each segment
    """
    plt.figure(figsize=(12, 6))
    sns.boxplot(x=segment_col, y='age', data=customer_data, palette='Blues')
    plt.title(f'Age Distribution by {segment_col}')
    plt.xlabel(segment_col)
    plt.ylabel('Age')
    plt.grid(True, linestyle='--', alpha=0.7)

    if output_dir:
        path = f"{output_dir}/age_distribution.png"
        plt.savefig(path)
        plt.close()
        return path
    else:
        return plt.gcf()


def generate_segment_recommendations(clustered_data):
    """
    Generate actionable recommendations for each customer segment
    This helps customer assistants know how to approach different customers
    """
    # Create recommendations dictionary
    recommendations = {
        'nav_segment': {
            'Platinum': [
                "Provide dedicated relationship manager",
                "Offer exclusive investment opportunities",
                "Send personalized market insights",
                "Invite to premium events",
                "Provide complimentary portfolio reviews quarterly"
            ],
            'Gold': [
                "Assign priority service representative",
                "Share premium market reports",
                "Offer preferential fee structure",
                "Invite to semi-annual investment webinars",
                "Provide complimentary portfolio reviews bi-annually"
            ],
            'Silver': [
                "Offer regular check-ins from service team",
                "Provide growth-oriented investment ideas",
                "Share monthly market updates",
                "Suggest portfolio enhancement strategies",
                "Offer education on premium services"
            ],
            'Bronze': [
                "Provide automated investment guidance",
                "Offer educational resources",
                "Share basic market updates",
                "Suggest starter portfolio options",
                "Focus on account growth strategies"
            ]
        },
        'trading_segment': {
            'Active Trader': [
                "Provide real-time market alerts",
                "Offer volume-based fee discounts",
                "Share technical analysis tools",
                "Suggest short-term trading opportunities",
                "Provide faster trade execution services"
            ],
            'Regular Trader': [
                "Send weekly market updates",
                "Offer moderate fee discounts",
                "Provide balanced investment strategies",
                "Suggest portfolio rebalancing options",
                "Share intermediate trading education"
            ],
            'Passive Trader': [
                "Focus on long-term investment opportunities",
                "Provide quarterly portfolio reviews",
                "Share long-term market trends",
                "Suggest automated investment options",
                "Offer education on benefits of regular trading"
            ]
        },
        'roi_segment': {
            'High Performer': [
                "Request testimonials and success stories",
                "Learn their strategies for other clients",
                "Offer exclusive investment opportunities",
                "Maintain relationship without excessive interference",
                "Ask for referrals to similar investors"
            ],
            'Moderate Performer': [
                "Suggest strategies to improve returns",
                "Offer targeted sector opportunities",
                "Provide comparative portfolio analysis",
                "Share performance enhancement tips",
                "Recommend diversification options"
            ],
            'Underperformer': [
                "Offer complimentary portfolio review",
                "Provide risk assessment",
                "Suggest portfolio restructuring",
                "Share educational resources on investment strategies",
                "Schedule regular check-ins to monitor improvements"
            ]
        },
        'margin_segment': {
            'Margin User': [
                "Monitor risk levels regularly",
                "Offer competitive margin rates",
                "Provide margin maintenance alerts",
                "Suggest optimal leverage strategies",
                "Share opportunities suitable for margin"
            ],
            'Non-margin User': [
                "Educate on responsible margin benefits",
                "Offer introductory margin rates",
                "Provide risk-controlled margin scenarios",
                "Start with small margin allocation suggestions",
                "Share success stories from similar clients"
            ]
        }
    }

    # Calculate segment statistics
    segment_stats = {
        'nav_segment': clustered_data['nav_segment'].value_counts().to_dict(),
        'trading_segment': clustered_data['trading_segment'].value_counts().to_dict(),
        'roi_segment': clustered_data['roi_segment'].value_counts().to_dict(),
        'margin_segment': clustered_data['margin_segment'].value_counts().to_dict()
    }

    return recommendations, segment_stats


def run_customer_segmentation(num_customers=1000, n_clusters=4):
    """
    Run the complete customer segmentation analysis and generate all visualizations

    This is the main function that puts everything together
    """
    # Create output directory
    output_dir = create_output_dir()
    print("Starting customer segmentation analysis...")

    # Generate sample data (or replace with your actual data)
    print("Generating sample customer data...")
    cust_info, stock_assets = create_sample_data(num_customers)

    # Prepare customer data and create segments
    print("Creating customer segments...")
    customer_portfolio_summary = prepare_customer_data(cust_info, stock_assets)

    # Perform clustering to find natural customer groups
    print("Performing advanced clustering analysis...")
    clustered_data, pca_df, k_range, inertia = perform_clustering(customer_portfolio_summary, n_clusters)

    # Generate recommendations for each segment
    print("Generating actionable recommendations...")
    recommendations, segment_stats = generate_segment_recommendations(clustered_data)

    # Generate visualizations and save paths
    print("Creating insightful visualizations...")
    results = {
        'elbow_plot': plot_elbow_method(k_range, inertia, output_dir),
        'cluster_scatter': plot_cluster_scatter(pca_df, output_dir),
        'nav_segment_distribution': plot_segment_distribution(
            clustered_data, 'nav_segment', 'Customer Distribution by Investment Size (NAV)', output_dir),
        'roi_segment_distribution': plot_segment_distribution(
            clustered_data, 'roi_segment', 'Customer Distribution by Performance (ROI)', output_dir),
        'trading_segment_distribution': plot_segment_distribution(
            clustered_data, 'trading_segment', 'Customer Distribution by Trading Activity', output_dir),
        'margin_segment_distribution': plot_segment_distribution(
            clustered_data, 'margin_segment', 'Customer Distribution by Margin Usage', output_dir),
        'cluster_distribution': plot_segment_distribution(
            clustered_data, 'cluster', 'Customer Distribution by Natural Clusters', output_dir),
        'feature_profiles': plot_segment_profiles(
            clustered_data, 'cluster',
            ['nav', 'avg_90days_match_value', 'portfolio_pnl_ratio', 'debt_margin', 'num_symbols', 'market_value',
             'age'],
            output_dir),
        'nav_profiles': plot_segment_profiles(
            clustered_data, 'nav_segment',
            ['nav', 'avg_90days_match_value', 'portfolio_pnl_ratio', 'debt_margin', 'num_symbols', 'age'],
            output_dir),
        'roi_profiles': plot_segment_profiles(
            clustered_data, 'roi_segment',
            ['nav', 'avg_90days_match_value', 'portfolio_pnl_ratio', 'debt_margin', 'num_symbols', 'age'],
            output_dir),
        'sector_distribution': plot_sector_distribution(clustered_data, 'sectors', 'nav_segment', output_dir),
        'age_distribution': plot_age_distribution(clustered_data, 'nav_segment', output_dir),
        'data_summary': {
            'total_customers': len(clustered_data),
            'nav_segments': segment_stats['nav_segment'],
            'roi_segments': segment_stats['roi_segment'],
            'trading_segments': segment_stats['trading_segment'],
            'margin_segments': segment_stats['margin_segment'],
            'clusters': clustered_data[
                'cluster'].value_counts().to_dict() if 'cluster' in clustered_data.columns else {}
        },
        'recommendations': recommendations
    }

    # Print key findings summary
    print("\n====== CUSTOMER SEGMENTATION SUMMARY ======")
    print(f"Total Customers Analyzed: {results['data_summary']['total_customers']}")

    print("\nKEY CUSTOMER SEGMENTS:")
    print("1. By Investment Size (NAV):")
    for segment, count in results['data_summary']['nav_segments'].items():
        print(f"   - {segment}: {count} customers")

    print("\n2. By Performance (ROI):")
    for segment, count in results['data_summary']['roi_segments'].items():
        print(f"   - {segment}: {count} customers")

    print("\n3. By Trading Activity:")
    for segment, count in results['data_summary']['trading_segments'].items():
        print(f"   - {segment}: {count} customers")

    print("\n4. By Margin Usage:")
    for segment, count in results['data_summary']['margin_segments'].items():
        print(f"   - {segment}: {count} customers")

    print("\nRECOMMENDED FOCUS:")
    print("- High-Value Customers: Platinum and Gold segments")
    print("- Growth Opportunity: Convert Bronze to Silver, Silver to Gold")
    print("- Risk Management: Monitor Underperformers and high Margin Users")
    print("- Revenue Generation: Increase trading activity of Passive Traders")

    print(f"\nOutput files saved to: {os.path.abspath(create_output_dir())}")

    return results


if __name__ == "__main__":
    # Run the analysis with user-friendly output
    results = run_customer_segmentation(num_customers=1000, n_clusters=4)
    print("\nAnalysis complete! You can now use these insights to better serve your customers.")