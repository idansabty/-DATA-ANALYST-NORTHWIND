import pandas as pd
df = pd.read_csv('data_base_northwind.csv')

df_filtered = df.select_dtypes(exclude=['object'])

# רשימת העמודות לבדוק עליהן חריגות
listing = ['Freight', 'UnitPrice', 'UnitsInStock', 'UnitsOnOrder', 'ReorderLevel',
           'Discontinued', 'OrderDetailQuantity', 'OrderDetailUnitPrice', 'OrderDetailDiscount']

# חישוב חריגות והחלפתם בממוצע
for i in listing:
    if df[i].isnull().sum() > 0:
        df[i] = df[i].fillna(df[i].mean())

    Q1 = df[i].quantile(0.25)
    Q3 = df[i].quantile(0.75)
    IQR = Q3 - Q1

    outliers = (df[i] < (Q1 - 1.5 * IQR)) | (df[i] > (Q3 + 1.5 * IQR))

    mean = df[i].mean()

    # אם העמודה היא INT – נעגל את הממוצע
    if pd.api.types.is_integer_dtype(df[i]):
        mean = int(round(mean))

    # החלפה בטוחה ללא אזהרות
    df.loc[outliers, i] = mean
print(df)
for d in listing:
    print((df[d]<0).sum())
print(df[(df['Discontinued'] == 1) & (df['UnitsOnOrder'] > 0)])
print(df[(df['UnitsInStock'] == 0) & (df['UnitsOnOrder'] == 0) & (df['OrderDetailQuantity'] > 0)])
print(df[df['OrderDetailDiscount'] > 0.3])
print(df.duplicated())
print(df.describe())
df.to_csv('northwind_clean.csv')




