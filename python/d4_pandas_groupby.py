# df.info(), df.describe(), and df.isna().sum()

import pandas as pd
df = pd.read_parquet("data/yellow_tripdata_2024-01.parquet")
zones = pd.read_csv("data/taxi_zone_lookup.csv")

# One expression cleanup
# clean = df[
#     (df["trip_distance"] > 0)
#     & (df["fare_amount"] > 0)
#     & (df["tpep_dropoff_datetime"] > df["tpep_pickup_datetime"])
# ]

print(f"Starting rows: {len(df):,}")

print(df.head())
print(df.shape)
print(df.columns.tolist())
print(df.info())
print(df.describe())
print(df.isna().sum())

# Filter 1: trip_distance > 0
before = len(df)
df = df[df["trip_distance"] > 0]
print(f"trip_distance > 0   removed {before - len(df):,}")

# Filter 2: fare_amount > 0
before = len(df)
df = df[df["fare_amount"] > 0]
print(f"fare_amount > 0     removed {before - len(df):,}")

# Filter 3: dropoff after pickup
before = len(df)
df = df[df["tpep_dropoff_datetime"] > df["tpep_pickup_datetime"]]
print(f"dropoff > pickup    removed {before - len(df):,}")

df["trip_minutes"] = (df["tpep_dropoff_datetime"] - df["tpep_pickup_datetime"]).dt.total_seconds() / 60
print(df["trip_minutes"])
print(df["trip_minutes"].describe())

print(f"Remaining rows: {len(df):,}")
print(df.shape)
# still dirty: max trip is 9,455 min (6.6 days), so filter trip_minutes to 1-180
# print(df.groupby("PULocationID").size().sort_values(ascending=False).head(10))
top10 = df.groupby("PULocationID").size().sort_values(ascending=False).head(10).reset_index(name="trips")
result = top10.merge(zones, left_on="PULocationID", right_on="LocationID")
print(result[["Zone", "Borough", "trips"]])
