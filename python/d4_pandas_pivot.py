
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

# still dirty: max trip is 9,455 min (6.6 days), so filter trip_minutes to 1-180
before = len(df)
df = df[df["trip_minutes"].between(1, 180)]
print(f"trip_minutes 1-180  removed {before - len(df):,}")

df["pickup_hour"] = df["tpep_pickup_datetime"].dt.hour
aggregate_value = df.groupby("pickup_hour").agg(trips=("fare_amount","size"), avg_fare=("fare_amount","mean"), avg_minutes=("trip_minutes","mean"))
print(aggregate_value)

print(pd.pivot_table(df, index="pickup_hour", columns="payment_type", values="fare_amount", aggfunc="size"))

top_pairs = (
    df.groupby(["PULocationID", "DOLocationID"])
      .size()
      .sort_values(ascending=False)
      .head(5)
      .reset_index(name="trips")
)


result = (
    top_pairs
    .merge(zones, left_on="PULocationID", right_on="LocationID", how="left")
    .merge(zones, left_on="DOLocationID", right_on="LocationID", how="left",
           suffixes=("_pu", "_do"))
)

print(result[["Zone_pu", "Borough_pu", "Zone_do", "Borough_do", "trips"]])
