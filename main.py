import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Load dataset
df = pd.read_csv("sample_ecommerce_dataset_with_india.csv", parse_dates=['InvoiceDate'])

# Clean data
df = df.dropna(subset=['CustomerID'])
df = df[df['Quantity'] > 0]
df['UnitPrice'] = pd.to_numeric(df['UnitPrice'], errors='coerce').fillna(0.0)
df["TotalAmount"] = df["Quantity"] * df["UnitPrice"]
df["Description"] = df["Description"].astype(str)

print("\nAvailable Countries:")
print(df["Country"].unique())

# -------------------------------
# 🔍 FILTERS SECTION
# -------------------------------

# Country Filter
country = input("\nEnter Country (or press Enter for ALL): ")
if country.strip() != "":
    df = df[df["Country"].str.lower() == country.lower()]

# Year Filter
years = df["InvoiceDate"].dt.year.unique()
print("\nAvailable Years:", years)
year = input("Enter Year (or press Enter for ALL): ")
if year.strip() != "":
    df = df[df["InvoiceDate"].dt.year == int(year)]

# Month Filter
month = input("Enter Month (1-12 or press Enter for ALL): ")
if month.strip() != "":
    df = df[df["InvoiceDate"].dt.month == int(month)]

# Product Keyword Filter
keyword = input("Enter Product Keyword (or press Enter to skip): ")
if keyword.strip() != "":
    df = df[df["Description"].str.contains(keyword, case=False, na=False)]

# Quantity Range Filter
min_qty = input("Enter Minimum Quantity (default 1): ")
max_qty = input("Enter Maximum Quantity (default MAX): ")

min_qty = int(min_qty) if min_qty.strip() != "" else 1
max_qty = int(max_qty) if max_qty.strip() != "" else df["Quantity"].max()

df = df[(df["Quantity"] >= min_qty) & (df["Quantity"] <= max_qty)]

# Unit Price Range Filter
min_price = input("Enter Minimum Unit Price (default 0): ")
max_price = input("Enter Maximum Unit Price (default MAX): ")

min_price = float(min_price) if min_price.strip() != "" else 0
max_price = float(max_price) if max_price.strip() != "" else df["UnitPrice"].max()

df = df[(df["UnitPrice"] >= min_price) & (df["UnitPrice"] <= max_price)]

print(f"\nFiltered Rows: {df.shape[0]}")
if df.empty:
    print("\n❌ No data found for selected filters! Try different values.")
    quit()

# -------------------------------
# 📊 CHARTS SECTION
# -------------------------------

# Monthly revenue
df["YearMonth"] = df["InvoiceDate"].dt.to_period("M")
monthly = df.groupby("YearMonth")["TotalAmount"].sum()

plt.figure(figsize=(10,5))
plt.plot(monthly.index.astype(str), monthly.values, marker='o')
plt.title(f"Monthly Revenue ({country if country else 'All Countries'})")
plt.xticks(rotation=45)
plt.show()

# Top products
top_products = df.groupby("Description")["Quantity"].sum().sort_values(ascending=False).head(10)

plt.figure(figsize=(10,5))
sns.barplot(x=top_products.values, y=top_products.index)
plt.title("Top 10 Products")
plt.show()

# Country-wise revenue
country_sales = df.groupby("Country")["TotalAmount"].sum().sort_values(ascending=False).head(10)

plt.figure(figsize=(10,5))
sns.barplot(x=country_sales.values, y=country_sales.index)
plt.title("Top Countries by Revenue")
plt.show()

# Scatter plot
sample = df.sample(n=min(500, len(df)), random_state=1)

plt.figure(figsize=(8,5))
plt.scatter(sample["Quantity"], sample["TotalAmount"], alpha=0.6)
plt.title("Quantity vs Total Amount")
plt.xlabel("Quantity")
plt.ylabel("Total Amount")
plt.show()

# Correlation heatmap
corr = df[["Quantity","UnitPrice","TotalAmount"]].corr()

plt.figure(figsize=(6,5))
sns.heatmap(corr, annot=True, cmap="Blues")
plt.title("Correlation Heatmap")
plt.show()

print("\n✅ Analysis Complete!")
