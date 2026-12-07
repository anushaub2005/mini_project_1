import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os

os.makedirs('reports', exist_ok=True)
df = pd.read_csv('dataset/processed/processed_data.csv', parse_dates=['date'])

monthly = df.groupby(df['date'].dt.to_period('M'))['sales_quantity'].sum().reset_index()
monthly['date'] = monthly['date'].astype(str)
plt.figure(figsize=(12,5))
plt.plot(monthly['date'], monthly['sales_quantity'], marker='o')
plt.title('Monthly Sales Trend')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('reports/monthly_sales_trend.png')
plt.close()

cat_sales = df.groupby('category')['sales_quantity'].sum().sort_values(ascending=False)
plt.figure(figsize=(10,5))
sns.barplot(x=cat_sales.index, y=cat_sales.values)
plt.title('Sales by Category')
plt.tight_layout()
plt.savefig('reports/category_sales.png')
plt.close()

top10 = df.groupby('product_name')['sales_quantity'].sum().nlargest(10)
plt.figure(figsize=(10,5))
sns.barplot(x=top10.values, y=top10.index)
plt.title('Top 10 Products by Sales')
plt.tight_layout()
plt.savefig('reports/top10_products.png')
plt.close()

print("EDA plots saved to reports/")
