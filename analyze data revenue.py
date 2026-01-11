import pandas as pd
df = pd.read_csv('northwind_clean.csv')
df['Revenue'] = df['OrderDetailUnitPrice'] * df['OrderDetailQuantity'] * (1 - df['OrderDetailDiscount'])
df['Profit']  = df['Revenue'] - df['Freight']
df['Year'] = pd.to_datetime(df['OrderDate']).dt.year
profit_by_year = df.groupby('Year')['Profit'].sum()
revenue_by_year = df.groupby('Year')['Revenue'].sum()
profitability = (profit_by_year / revenue_by_year) * 100
print(profitability)
df['Month'] = pd.to_datetime(df['OrderDate']).dt.month
df['Quarter'] = pd.to_datetime(df['OrderDate']).dt.to_period('Q')
monthly = df.groupby(['Year','Month']).agg(
    Revenue=('Revenue','sum'),
    Profit=('Profit','sum')
)

monthly['Profitability_%'] = (monthly['Profit'] / monthly['Revenue']) * 100
quarterly = df.groupby('Quarter').agg(
    Revenue=('Revenue','sum'),
    Profit=('Profit','sum')
)

quarterly['Profitability_%'] = (quarterly['Profit'] / quarterly['Revenue']) * 100
monthly.to_csv('monthly.csv')
quarterly.to_csv('quarterly.csv')

df["Revenue"] = (
    df["OrderDetailUnitPrice"]
    * df["OrderDetailQuantity"]
    * (1 - df["OrderDetailDiscount"])
)

# 3) סיכום הכנסה לפי קטגוריה (CategoryID) + דירוג מהגבוה לנמוך
rev_by_category = (
    df.groupby("CategoryID", as_index=False)["Revenue"]
      .sum()
      .sort_values("Revenue", ascending=False)
)

# 4) הדפסה
print(rev_by_category)
rev_by_category.to_csv('rev_by category.csv')
print(df.dtypes)

df_suppliers = df.groupby('SupplierID')['Revenue'].sum()
print(df_suppliers)
df_suppliers.to_csv('revenue_suppliers.csv')
df_product = df.groupby('ProductName')['Revenue'].sum()
print(df_product)
df_product.to_csv('revenue_product.csv')
df_customer = df.groupby('CustomerID')['Revenue'].sum()
df_customer.to_csv('Revenue_customer.csv')
df_employee = df.groupby('EmployeeID')['Revenue'].sum()
print(df_employee)
df_employee.to_csv('employee_revenue.csv')
df_discount = df.groupby('OrderDetailDiscount')['Revenue'].sum()
print(df_discount)
df_discount.to_csv('revenue_discount.csv')
df["Revenue"] = df["OrderDetailUnitPrice"] * df["OrderDetailQuantity"] * (1 - df["OrderDetailDiscount"])
df["Profit"] = df["Revenue"] - df["Freight"]

# אגרגציה לפי מוצר
product_stats = df.groupby("ProductName").agg(
    UnitsSold=("OrderDetailQuantity", "sum"),
    Revenue=("Revenue", "sum"),
    Profit=("Profit", "sum"),
    AvgDiscount=("OrderDetailDiscount", "mean")
).reset_index()

# חישוב רווחיות
product_stats["Profitability"] = product_stats["Profit"] / product_stats["Revenue"]

# חישוב ספים
units_threshold = product_stats["UnitsSold"].quantile(0.75)
discount_threshold = product_stats["AvgDiscount"].quantile(0.75)
profitability_mean = product_stats["Profitability"].mean()

# סינון מוצרים שמוכרים הרבה אך שוחקים רווח
erosion_products = product_stats[
    (product_stats["UnitsSold"] >= units_threshold) &
    (product_stats["AvgDiscount"] >= discount_threshold) &
    (product_stats["Profitability"] < profitability_mean)
].sort_values("UnitsSold", ascending=False)

print(erosion_products)
df["Revenue"] = (
    df["OrderDetailUnitPrice"]
    * df["OrderDetailQuantity"]
    * (1 - df["OrderDetailDiscount"])
)

df["Profit"] = df["Revenue"] - df["Freight"]

# 3) אגרגציה לפי מוצר
prod = (
    df.groupby("ProductName")
      .agg(
          UnitsSold=("OrderDetailQuantity", "sum"),
          Revenue=("Revenue", "sum"),
          Profit=("Profit", "sum"),
          AvgDiscount=("OrderDetailDiscount", "mean")
      )
      .reset_index()
)

# 4) רווחיות (Profitability)
prod["Profitability"] = prod["Profit"] / prod["Revenue"]

# 5) הגדרה: "נמכרים מעט" = רבעון תחתון בכמות
#    "רווחיים במיוחד" = רבעון עליון ברווחיות
low_units_threshold = prod["UnitsSold"].quantile(0.25)
high_profitability_threshold = prod["Profitability"].quantile(0.75)

# 6) סינון המוצרים שעונים על הקריטריונים
low_volume_high_margin = prod[
    (prod["UnitsSold"] <= low_units_threshold) &
    (prod["Profitability"] >= high_profitability_threshold)
].sort_values(["Profitability", "UnitsSold"], ascending=[False, True])

# 7) הצגה
print("Thresholds:")
print("Low UnitsSold <= ", low_units_threshold)
print("High Profitability >= ", high_profitability_threshold)
print("\nLow-Volume, High-Margin Products:")
print(low_volume_high_margin)
low_volume_high_margin.to_csv('low_volume.csv')
df.to_csv('northwind_revenue.csv')






