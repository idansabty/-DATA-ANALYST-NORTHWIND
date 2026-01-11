import pandas as pd
df = pd.read_csv('northwind_revenue.csv')
total_units_sold = df["OrderDetailQuantity"].sum()

# הדפסה
print("Total Units Sold:", total_units_sold)
df["OrderDate"] = pd.to_datetime(df["OrderDate"])

# חילוץ שנה מתאריך
df["Year"] = df["OrderDate"].dt.year

# חישוב הביקוש (כמות שנמכרה) לפי שנה
demand_by_year = (
    df.groupby("Year")["OrderDetailQuantity"]
      .sum()
      .reset_index()
)

# הדפסה
print(demand_by_year)
demand_by_year.to_csv('demand_per_year.csv')

# חישוב הכנסה לפי מוצר–לקוח
prod_cust = (
    df.groupby(["ProductName", "CustomerName"])["Revenue"]
      .sum()
      .reset_index()
)

# חישוב סך ההכנסה לכל מוצר
prod_total = (
    prod_cust.groupby("ProductName")["Revenue"]
             .sum()
             .reset_index()
             .rename(columns={"Revenue": "TotalProductRevenue"})
)

# חיבור הסכום הכולל לכל מוצר
prod_cust = prod_cust.merge(prod_total, on="ProductName")

# חישוב חלקו של כל לקוח בהכנסות המוצר
prod_cust["CustomerShare"] = prod_cust["Revenue"] / prod_cust["TotalProductRevenue"]

# סינון מוצרים שבהם לקוח אחד אחראי ל־60% או יותר מההכנסות
dominant_customers = (
    prod_cust[prod_cust["CustomerShare"] >= 0.60]
    .sort_values("CustomerShare", ascending=False)
)

# הצגה
print(dominant_customers)

cust_cat_orders = (
    df.groupby(["CategoryID", "CustomerName"])["OrderID"]
      .nunique()
      .reset_index()
)

# שלב 2: הגדרת לקוח חוזר – יותר מהזמנה אחת באותה קטגוריה
cust_cat_orders["IsRepeatCustomer"] = cust_cat_orders["OrderID"] > 1

# שלב 3: חישוב הכנסות לכל לקוח בכל קטגוריה
revenue_by_cust_cat = (
    df.groupby(["CategoryID", "CustomerName"])["Revenue"]
      .sum()
      .reset_index()
)

# שלב 4: חיבור בין מספר ההזמנות להכנסות
merged = cust_cat_orders.merge(
    revenue_by_cust_cat,
    on=["CategoryID", "CustomerName"]
)

# שלב 5: חישוב אחוז ההכנסה מלקוחות חוזרים בכל קטגוריה
repeat_share_by_category = (
    merged.groupby("CategoryID", group_keys=False)
          .apply(lambda x: x.loc[x["IsRepeatCustomer"], "Revenue"].sum() / x["Revenue"].sum())
          .reset_index(name="RepeatRevenueShare")
)


# שלב 6: דירוג מהקטגוריה התלויה ביותר בלקוחות חוזרים
repeat_share_by_category = repeat_share_by_category.sort_values(
    "RepeatRevenueShare", ascending=False
)

# הצגה
print(repeat_share_by_category)

repeat_share_by_category.to_csv('repeat_share_by_category.csv')

purchase_frequency = (
    df.groupby("CustomerName")["OrderID"]
      .nunique()
      .reset_index(name="OrderCount")
)

# מיון מהלקוח עם הכי הרבה הזמנות
purchase_frequency = purchase_frequency.sort_values(
    "OrderCount", ascending=False
)

# הצגת 10 הלקוחות בעלי התדירות הגבוהה ביותר
top_customers = purchase_frequency.head(10)

print(top_customers)
top_customers.to_csv('top_customers.csv')
# חישוב סך הכנסות ומספר הזמנות לכל לקוח
customer_stats = (
    df.groupby("CustomerName")
      .agg(
          TotalRevenue=("Revenue", "sum"),
          OrderCount=("OrderID", "nunique")
      )
      .reset_index()
)

# חישוב גודל הזמנה ממוצע
customer_stats["AvgOrderSize"] = (
    customer_stats["TotalRevenue"] / customer_stats["OrderCount"]
)

# דירוג לקוחות לפי גודל הזמנה ממוצע
customer_stats = customer_stats.sort_values(
    "AvgOrderSize", ascending=False
)

# 10 הלקוחות עם ההזמנות הגדולות ביותר בממוצע
top_big_orders = customer_stats.head(10)

# 10 הלקוחות עם ההזמנות הקטנות ביותר בממוצע
top_small_orders = customer_stats.tail(10)

print("לקוחות עם הזמנות גדולות בממוצע:")
print(top_big_orders)

print("\nלקוחות עם הזמנות קטנות בממוצע:")
print(top_small_orders)
top_small_orders.to_csv('top_small_orders.csv')

df.to_csv('northwind_analyze.csv')