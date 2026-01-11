import pandas as pd
df = pd.read_csv('northwind_analyze.csv')
df["OrderDate"] = pd.to_datetime(df["OrderDate"], errors="coerce")
df["ShippedDate"] = pd.to_datetime(df["ShippedDate"], errors="coerce")

# חישוב זמן האספקה (בימים)
df["ShippingDelayDays"] = (df["ShippedDate"] - df["OrderDate"]).dt.days

# חישוב זמן ממוצע למשלוח
average_shipping_time = df["ShippingDelayDays"].mean()

# הדפסה
print("Average Shipping Time (days):", average_shipping_time)

df["OrderDate"] = pd.to_datetime(df["OrderDate"], errors="coerce")
df["ShippedDate"] = pd.to_datetime(df["ShippedDate"], errors="coerce")

# חישוב זמן אספקה בימים
df["ShippingDelayDays"] = (df["ShippedDate"] - df["OrderDate"]).dt.days

# חישוב זמן אספקה ממוצע לפי ספק
supplier_delay = (
    df.groupby("SupplierID")  # או SupplierName אם יש
      .agg(
          AvgDelay=("ShippingDelayDays", "mean"),
          OrderCount=("OrderID", "nunique")
      )
      .reset_index()
)

# מיון מהספק המאחר ביותר
supplier_delay = supplier_delay.sort_values("AvgDelay", ascending=False)

print(supplier_delay)
supplier_delay.to_csv('suppliers delay.csv')
df["OrderDate"] = pd.to_datetime(df["OrderDate"], errors="coerce")
df["RequiredDate"] = pd.to_datetime(df["RequiredDate"], errors="coerce")
df["ShippedDate"] = pd.to_datetime(df["ShippedDate"], errors="coerce")

# חישוב איחור (ימים). ערך חיובי = איחור
df["LateDays"] = (df["ShippedDate"] - df["RequiredDate"]).dt.days

# סימון הזמנות באיחור
df["IsLate"] = df["LateDays"] > 0

# ספירת מספר הזמנות באיחור (ייחודיות לפי OrderID)
late_orders_count = df.loc[df["IsLate"], "OrderID"].nunique()

# סך כל ההזמנות
total_orders = df["OrderID"].nunique()

# אחוז ההזמנות שאיחרו
late_rate = late_orders_count / total_orders * 100

print("Late Orders:", late_orders_count)
print("Total Orders:", total_orders)
print("Late Rate (%):", round(late_rate, 2))

for c in ["OrderDate", "RequiredDate", "ShippedDate"]:
    df[c] = pd.to_datetime(df[c], errors="coerce")

# KPI-ים ברמת שורה
df["ShippingDelayDays"] = (df["ShippedDate"] - df["OrderDate"]).dt.days
df["IsLate"] = (df["ShippedDate"] > df["RequiredDate"])

# אגרגציה לפי ספק
supplier_kpi = (
    df.groupby("SupplierID")   # או SupplierName אם קיים
      .agg(
          AvgDelay=("ShippingDelayDays", "mean"),
          LateRate=("IsLate", "mean"),          # אחוז איחורים
          Orders=("OrderID", "nunique")
      )
      .reset_index()
)

# ספי "בעיה" (רבעון עליון)
delay_thr = supplier_kpi["AvgDelay"].quantile(0.75)
late_thr  = supplier_kpi["LateRate"].quantile(0.75)

# ספקים בעייתיים: איטיים וגם מאחרים
problematic_suppliers = supplier_kpi[
    (supplier_kpi["AvgDelay"] >= delay_thr) &
    (supplier_kpi["LateRate"] >= late_thr)
].sort_values(["LateRate", "AvgDelay"], ascending=False)

print("Thresholds:")
print("Delay >= ", delay_thr, " | LateRate >= ", late_thr)
print("\nProblematic suppliers:")
print(problematic_suppliers)
problematic_suppliers.to_csv('problem_suppliers.csv')

demand = (
    df.groupby("ProductName")["OrderDetailQuantity"]
      .sum()
      .reset_index(name="TotalUnitsSold")
)

# שמירת נתוני מלאי ייחודיים לכל מוצר
stock = (
    df.groupby("ProductName")
      .agg(
          UnitsInStock=("UnitsInStock", "mean"),
          ReorderLevel=("ReorderLevel", "mean")
      )
      .reset_index()
)

# מיזוג
product_stock = stock.merge(demand, on="ProductName")

# חישוב סיכון
product_stock["StockRisk"] = product_stock["UnitsInStock"] < product_stock["ReorderLevel"]

print(product_stock.head())
product_stock.to_csv('product_stock.csv')


# ביקוש מצטבר לכל מוצר
demand = (
    df.groupby("ProductName")["OrderDetailQuantity"]
      .sum()
      .reset_index(name="TotalUnitsSold")
)

# נתוני מלאי
stock = (
    df.groupby("ProductName")
      .agg(
          UnitsInStock=("UnitsInStock","mean"),
          ReorderLevel=("ReorderLevel","mean")
      )
      .reset_index()
)

# מיזוג
product_inventory = stock.merge(demand, on="ProductName")

# יחס מלאי לביקוש
product_inventory["StockToDemand"] = (
    product_inventory["UnitsInStock"] / product_inventory["TotalUnitsSold"]
)

# כלל Overstock – מעל הרבעון העליון
threshold = product_inventory["StockToDemand"].quantile(0.75)

overstock_products = product_inventory[
    product_inventory["StockToDemand"] > threshold
].sort_values("StockToDemand", ascending=False)

print(overstock_products)
overstock_products.to_csv('overstock_products.csv')

demand = (
    df.groupby("ProductName")["OrderDetailQuantity"]
      .sum()
      .reset_index(name="TotalUnitsSold")
)

# 2) ReorderLevel לכל מוצר (בדרך כלל קבוע; ניקח ממוצע כדי לנטרל כפילויות)
reorder = (
    df.groupby("ProductName")["ReorderLevel"]
      .mean()
      .reset_index()
)

# 3) מיזוג לטבלת בדיקה
check = demand.merge(reorder, on="ProductName")

# 4) בדיקת התאמה סטטיסטית: מתאם (Correlation)
corr = check["TotalUnitsSold"].corr(check["ReorderLevel"])

print("Correlation (TotalUnitsSold vs ReorderLevel):", corr)

# 5) הצגת מוצרים "לא מותאמים" (ביקוש גבוה אבל ReorderLevel נמוך, ולהפך)
# נגדיר "גבוה/נמוך" לפי רבעונים
high_demand_thr = check["TotalUnitsSold"].quantile(0.75)
low_demand_thr  = check["TotalUnitsSold"].quantile(0.25)

high_reorder_thr = check["ReorderLevel"].quantile(0.75)
low_reorder_thr  = check["ReorderLevel"].quantile(0.25)

misaligned = check[
    ((check["TotalUnitsSold"] >= high_demand_thr) & (check["ReorderLevel"] <= low_reorder_thr)) |
    ((check["TotalUnitsSold"] <= low_demand_thr)  & (check["ReorderLevel"] >= high_reorder_thr))
].sort_values(["TotalUnitsSold", "ReorderLevel"], ascending=[False, True])

print("\nMisaligned products (high demand + low reorder OR low demand + high reorder):")
print(misaligned)
misaligned.to_csv('misaligned.csv')