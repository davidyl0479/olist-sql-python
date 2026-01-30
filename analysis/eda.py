import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt
import seaborn as sns
import os
from dotenv import load_dotenv


# Function to print DataFrame info
def print_dataframe_info(df):
    """
    Prints a summary of the DataFrame including data types, non-null counts, and null counts.

    Args:
        df (pd.DataFrame): The DataFrame to analyze.
    """
    # Create a new DataFrame to aggregate the info
    info_df = pd.DataFrame(
        {
            "Dtype": df.dtypes,
            "Non-Null Count": df.count(),
            "Null Count": df.isnull().sum(),
        }
    )
    print(info_df)


# Function to print DataFrame description
def print_dataframe_description(df):
    """
    Prints descriptive statistics separated by data type.
    """
    # Numeric
    if not df.select_dtypes(include="number").empty:
        print("\nNumeric Summary:")
        print(df.describe(include="number"))

    # Categorical
    if not df.select_dtypes(include="object").empty:
        print("\nCategorical Summary:")
        print(df.describe(include="object"))

    # Datetime
    if not df.select_dtypes(include="datetime").empty:
        print("\nDatetime Summary:")
        print(df.describe(include="datetime"))
    print()


def plot_categorical_distributions(df, df_name):
    """
    Plots horizontal bar charts for categorical columns.
    Top 10 categories are shown; others are grouped into 'Other'.
    """
    print(f"--- Visualizing {df_name} ---")
    # Select object columns
    cat_cols = df.select_dtypes(include=["object"]).columns

    for col in cat_cols:
        val_counts = df[col].value_counts()
        num_unique = len(val_counts)

        # Skip if single value or empty
        if num_unique <= 1:
            print(f"Skipping '{col}': {num_unique} unique values.")
            continue

        # Skip if likely an ID (most frequent value appears only once)
        if val_counts.iloc[0] == 1:
            print(f"Skipping '{col}': appears to be unique identifiers.")
            continue

        # Prepare data for plotting
        if num_unique > 10:
            top_9 = val_counts.head(9)
            other_count = val_counts.iloc[9:].sum()

            if other_count > (len(df) * 0.9):
                print(
                    f"Skipping '{col}': 'Other' count ({other_count}) is > 90% of total."
                )
                continue

            plot_data = pd.concat([top_9, pd.Series({"Other": other_count})])
        else:
            plot_data = val_counts

        plt.figure(figsize=(10, 6))
        ax = sns.barplot(
            x=plot_data.values, y=plot_data.index, hue=plot_data.index, legend=False
        )
        plt.title(f"Distribution of {col} ({df_name})")
        plt.xlabel("Count")
        plt.ylabel(col)

        # Add count labels
        max_width = plot_data.values.max()
        for p in ax.patches:
            width = p.get_width()
            if width == 0:
                continue

            # Place label inside if bar is long enough (> 20% of max), otherwise outside
            if width > max_width * 0.2:
                x = width - (max_width * 0.02)
                ha = "right"
                color = "white"
            else:
                x = width + (max_width * 0.01)
                ha = "left"
                color = "black"

            ax.text(
                x,
                p.get_y() + p.get_height() / 2,
                f"{int(width)}",
                va="center",
                ha=ha,
                color=color,
                fontweight="bold",
            )

        plt.show()
    print("\n")


def plot_numerical_distributions(df, df_name):
    """
    Plots distributions for numerical columns.
    Uses CountPlot for discrete (low cardinality) and HistPlot for continuous.
    Filters out top 1% outliers for continuous data to keep charts readable.
    """
    print(f"--- Visualizing Numerical {df_name} ---")
    num_cols = df.select_dtypes(include=["number"]).columns

    for col in num_cols:
        # Skip if column is empty
        if df[col].count() == 0:
            continue

        nunique = df[col].nunique()

        # 1. Discrete Variable (few unique values, e.g., review_score, installments)
        if nunique <= 30:
            plt.figure(figsize=(10, 6))
            sns.countplot(data=df, x=col)
            plt.title(f"Distribution of {col} (Discrete) - {df_name}")
            plt.ylabel("Count")
            plt.show()

        # 2. Continuous Variable (many unique values, e.g., price, weight)
        else:
            plt.figure(figsize=(10, 6))
            # Filter extreme outliers (99th percentile) for better visualization
            upper_limit = df[col].quantile(0.99)
            # Only filter if the max is significantly higher than the 99th percentile
            if df[col].max() > upper_limit:
                plot_data = df[df[col] <= upper_limit]
                title_suffix = " (99th Percentile)"
            else:
                plot_data = df
                title_suffix = ""

            sns.histplot(data=plot_data, x=col, kde=True, bins=30)
            plt.title(f"Distribution of {col} (Continuous){title_suffix} - {df_name}")
            plt.show()
    print("\n")


def plot_temporal_distributions(df, df_name):
    """
    Plots temporal distributions for datetime columns.
    Includes: Monthly Trend, Day of Week, and Hour of Day.
    """
    print(f"--- Visualizing Temporal {df_name} ---")
    date_cols = df.select_dtypes(include=["datetime"]).columns

    for col in date_cols:
        # Skip if column is empty
        if df[col].count() == 0:
            continue

        # 1. Monthly Trend (Line Chart)
        plt.figure(figsize=(12, 6))
        # Group by month and count
        monthly_counts = df[col].dt.to_period("M").value_counts().sort_index()
        sns.lineplot(x=monthly_counts.index.astype(str), y=monthly_counts.values)
        plt.title(f"Monthly Trend - {col} ({df_name})")
        plt.xticks(rotation=45)
        plt.ylabel("Count")
        plt.show()

        # 2. Day of Week (Bar Chart)
        plt.figure(figsize=(10, 6))
        days_order = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        ]
        sns.countplot(x=df[col].dt.day_name(), order=days_order)
        plt.title(f"Day of Week Distribution - {col} ({df_name})")
        plt.xticks(rotation=45)
        plt.show()

        # 3. Hour of Day (Bar Chart)
        plt.figure(figsize=(12, 6))
        sns.countplot(x=df[col].dt.hour)
        plt.title(f"Hour of Day Distribution - {col} ({df_name})")
        plt.xlabel("Hour (0-23)")
        plt.show()
    print("\n")


# 1. Connection Details
load_dotenv()
db_connection_str = os.environ.get("DB_CONNECTION_STRING")
db_connection = create_engine(db_connection_str)

# 2. Load Data
orders_df = pd.read_sql("SELECT * FROM orders", con=db_connection)
order_items_df = pd.read_sql("SELECT * FROM order_items", con=db_connection)
products_df = pd.read_sql("SELECT * FROM products", con=db_connection)
customers_df = pd.read_sql("SELECT * FROM customers", con=db_connection)
sellers_df = pd.read_sql("SELECT * FROM sellers", con=db_connection)
geolocation_df = pd.read_sql("SELECT * FROM geolocation", con=db_connection)
payments_df = pd.read_sql("SELECT * FROM order_payments", con=db_connection)
reviews_df = pd.read_sql("SELECT * FROM order_reviews", con=db_connection)

# 3. Display Basic Information
# Orders
print("--- orders_df ---")
print(f"Shape: {orders_df.shape}")
print_dataframe_info(orders_df)
print_dataframe_description(orders_df)

# Order Items
print("--- order_items_df ---")
print(f"Shape: {order_items_df.shape}")
print_dataframe_info(order_items_df)
print_dataframe_description(order_items_df)

# Products
print("--- products_df ---")
print(f"Shape: {products_df.shape}")
print_dataframe_info(products_df)
print_dataframe_description(products_df)

# Customers
print("--- customers_df ---")
print(f"Shape: {customers_df.shape}")
print_dataframe_info(customers_df)
print_dataframe_description(customers_df)

# Sellers
print("--- sellers_df ---")
print(f"Shape: {sellers_df.shape}")
print_dataframe_info(sellers_df)
print_dataframe_description(sellers_df)

# Geolocation
print("--- geolocation_df ---")
print(f"Shape: {geolocation_df.shape}")
print_dataframe_info(geolocation_df)
print_dataframe_description(geolocation_df)

# Payments
print("--- payments_df ---")
print(f"Shape: {payments_df.shape}")
print_dataframe_info(payments_df)
print_dataframe_description(payments_df)

# Reviews
print("--- reviews_df ---")
print(f"Shape: {reviews_df.shape}")
print_dataframe_info(reviews_df)
print_dataframe_description(reviews_df)

# 4. Visualizations
plot_categorical_distributions(orders_df, "orders_df")
# order_items_df does not have relevant categorical columns to plot
plot_categorical_distributions(products_df, "products_df")
plot_categorical_distributions(customers_df, "customers_df")
plot_categorical_distributions(sellers_df, "sellers_df")
plot_categorical_distributions(geolocation_df, "geolocation_df")
plot_categorical_distributions(payments_df, "payments_df")
plot_categorical_distributions(reviews_df, "reviews_df")

# 5. Numerical Visualizations
plot_numerical_distributions(order_items_df, "order_items_df")
plot_numerical_distributions(products_df, "products_df")
plot_numerical_distributions(payments_df, "payments_df")
plot_numerical_distributions(reviews_df, "reviews_df")

# 6. Temporal Visualizations
plot_temporal_distributions(orders_df, "orders_df")
plot_temporal_distributions(reviews_df, "reviews_df")
