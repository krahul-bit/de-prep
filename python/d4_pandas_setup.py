import pandas as pd

print(pd.__version__)   # 2.3.3

df = pd.read_parquet("data/yellow_tripdata_2024-01.parquet")
# print(df.head())
print(df.info())

# print(df.shape)
# print(df.columns.tolist())

zones = pd.read_csv("data/taxi_zone_lookup.csv")
print(zones.head())
# print(zones.shape)
# print(zones.dtypes)
