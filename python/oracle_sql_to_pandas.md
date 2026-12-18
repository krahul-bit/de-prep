# Oracle SQL → pandas: A Reference for SQL People

This is a side-by-side reference for someone who knows Oracle SQL well and is learning pandas.
Each item shows the Oracle query and then the pandas version. Where the two behave differently
(NULLs, sort order, dtypes, join defaults, offsets, case), a short **Note** says how.

The running example is the NYC yellow-taxi data:

| SQL table | pandas DataFrame | Source file | Key columns |
|---|---|---|---|
| `TRIPS` | `trips` | `data/yellow_tripdata_2024-01.parquet` | `VendorID`, `tpep_pickup_datetime`, `tpep_dropoff_datetime`, `passenger_count`, `trip_distance`, `PULocationID`, `DOLocationID`, `payment_type`, `fare_amount`, `tip_amount`, `tolls_amount`, `total_amount`, `congestion_surcharge`, `Airport_fee` |
| `ZONES` | `zones` | `data/taxi_zone_lookup.csv` | `LocationID`, `Borough`, `Zone`, `service_zone` |

`payment_type` codes: 1 = Credit card, 2 = Cash, 3 = No charge, 4 = Dispute.

Written for **pandas 3.x** (tested on 3.1.2, NumPy 2.5). Copy-on-Write is always on, and text columns use the
dedicated `str` dtype. All snippets avoid deprecated APIs.

## Setup

```python
import re
import numpy as np
import pandas as pd

trips = pd.read_parquet("data/yellow_tripdata_2024-01.parquet")   # needs pyarrow (or fastparquet) installed
zones = pd.read_csv("data/taxi_zone_lookup.csv")
```

> **Note:** `read_csv` turns the literal strings `"N/A"`, `"NA"`, `""` and similar into NaN, so zone 264's
> `Zone = 'N/A'` comes in as missing. Pass `keep_default_na=False, na_values=[""]` to keep them as text.

The snippets below assume `trips`, `zones`, `np`, `pd` and `re` already exist. Most snippets return a new
DataFrame and leave `trips` unchanged. To keep a result, assign it (`trips = ...` or `result = ...`).

---

## Table of contents

0. [Quick-reference cheat sheet](#0-quick-reference-cheat-sheet)
1. [SELECT: columns, aliases, DISTINCT, computed columns](#1-select)
2. [WHERE: filtering](#2-where)
3. [ORDER BY](#3-order-by)
4. [Row limiting: ROWNUM, FETCH FIRST, OFFSET, top-N per group](#4-row-limiting)
5. [Aggregates, GROUP BY, HAVING, ROLLUP/CUBE](#5-aggregates-group-by-having)
6. [Joins](#6-joins)
7. [Set operations](#7-set-operations)
8. [Conditional logic: CASE, DECODE, NVL, COALESCE, NULLIF](#8-conditional-logic)
9. [String functions](#9-string-functions)
10. [Date functions](#10-date-functions)
11. [Numeric functions and casting](#11-numeric-functions-and-casting)
12. [Analytic / window functions](#12-analytic--window-functions)
13. [Subqueries and CTEs](#13-subqueries-and-ctes)
14. [PIVOT / UNPIVOT](#14-pivot--unpivot)
15. [DML: INSERT, UPDATE, DELETE, MERGE](#15-dml-insert-update-delete-merge)
16. [DDL-ish and I/O: CTAS, DESC, reading and writing](#16-ddl-ish-and-io)
17. [Gotchas for SQL people](#17-gotchas-for-sql-people)

---

## 0. Quick-reference cheat sheet

| Oracle SQL | pandas |
|---|---|
| `SELECT a, b` | `df[["a", "b"]]` |
| `SELECT a AS x` | `.rename(columns={"a": "x"})` |
| `SELECT a + b AS c` | `.assign(c=df["a"] + df["b"])` |
| `SELECT DISTINCT a, b` | `df[["a", "b"]].drop_duplicates()` |
| `WHERE cond` | `df[mask]`, `df.loc[mask, cols]`, `df.query("...")` |
| `AND / OR / NOT` | `&` / `\|` / `~` (wrap each comparison in parentheses) |
| `IN (...)` / `NOT IN (...)` | `.isin([...])` / `~.isin([...])` |
| `BETWEEN a AND b` | `.between(a, b)` |
| `LIKE 'abc%'` | `.str.startswith("abc")`, `.str.contains(...)`, `.str.fullmatch(regex)` |
| `IS NULL / IS NOT NULL` | `.isna()` / `.notna()` |
| `ORDER BY a DESC NULLS LAST` | `.sort_values("a", ascending=False, na_position="last")` |
| `FETCH FIRST n ROWS ONLY` / `ROWNUM <= n` | `.head(n)` (after sorting), `.nlargest(n, col)` |
| `OFFSET m ROWS FETCH NEXT n` | `.iloc[m:m+n]` |
| `COUNT(*)` / `COUNT(col)` / `COUNT(DISTINCT col)` | `len(df)` or `size` / `.count()` / `.nunique()` |
| `GROUP BY ... ` + aggregates | `.groupby(keys).agg(name=(col, func), ...)` |
| `HAVING` | filter after `.agg(...)`, or `groupby(...).filter(...)` |
| `ROLLUP / CUBE` | `concat` of several `groupby`s; `pivot_table(margins=True)` |
| `JOIN ... ON` | `.merge(other, on=..., how="inner")` (inner is the default) |
| `LEFT / RIGHT / FULL OUTER JOIN` | `how="left"` / `"right"` / `"outer"` |
| `CROSS JOIN` | `how="cross"` |
| `UNION ALL` / `UNION` | `pd.concat([...])` / `+ .drop_duplicates()` |
| `INTERSECT` / `MINUS` | `merge(how="inner")` / `merge(indicator=True)` and keep `left_only` |
| `CASE WHEN` | `Series.case_when`, `np.select`, `np.where` |
| `DECODE(x, ...)` | `.map({...}).fillna(default)` |
| `NVL(a, b)` / `COALESCE(a, b, c)` | `.fillna(b)` / `.combine_first(...)`, `bfill(axis=1)` |
| `NULLIF(a, v)` | `.mask(a == v)` |
| `UPPER / SUBSTR / INSTR / LENGTH` | `.str.upper()` / `.str[i:j]` / `.str.find()+1` / `.str.len()` |
| `REGEXP_LIKE / _SUBSTR / _REPLACE` | `.str.contains` / `.str.extract` / `.str.replace(regex=True)` |
| `a \|\| b` | `a + b` or `a.str.cat(b, na_rep="")` |
| `SYSDATE` | `pd.Timestamp.now()` |
| `TO_DATE` / `TO_CHAR(date)` | `pd.to_datetime(s, format=...)` / `.dt.strftime(...)` |
| `TRUNC(d)` / `TRUNC(d,'MM')` | `.dt.normalize()` / `.dt.to_period("M").dt.to_timestamp()` |
| `EXTRACT(YEAR FROM d)` | `.dt.year` |
| `ADD_MONTHS(d, n)` | `d + pd.DateOffset(months=n)` |
| `d2 - d1` (in days) | `(d2 - d1) / pd.Timedelta(days=1)` |
| `ROUND / TRUNC / MOD` | `.round()` (banker's rounding!) / `np.trunc` / `np.fmod` |
| `CAST / TO_NUMBER` | `.astype(...)` / `pd.to_numeric(errors="coerce")` |
| `ROW_NUMBER() OVER (PARTITION BY ...)` | `groupby(...).cumcount() + 1` (after sorting) |
| `RANK / DENSE_RANK` | `groupby(...)[col].rank(method="min" / "dense")` |
| `LAG / LEAD` | `groupby(...)[col].shift(1)` / `.shift(-1)` |
| `SUM(x) OVER (PARTITION BY g)` | `groupby(g)[x].transform("sum")` |
| running total / moving average | `groupby(...).cumsum()` / `.rolling(n).mean()` |
| `WHERE x IN (SELECT ...)` / `EXISTS` | `.isin(other_series)` / semi-join via `isin` or `merge` |
| `WITH cte AS (...)` | intermediate variables, or one method chain |
| `PIVOT` / `UNPIVOT` | `pivot_table` / `melt` |
| `INSERT` | `pd.concat([df, new_rows], ignore_index=True)` |
| `UPDATE ... SET ... WHERE` | `df.loc[mask, col] = value` |
| `DELETE ... WHERE cond` | `df = df[~cond]` |
| `MERGE` | `concat + drop_duplicates`, `combine_first`, `update` |
| `CREATE TABLE AS SELECT` | `new_df = df[...]` |
| `DESC table` | `df.info()`, `df.dtypes` |

---

## 1. SELECT

### 1.1 All columns / some columns

```sql
SELECT * FROM trips;
SELECT vendorid, fare_amount, tip_amount FROM trips;
```

```python
trips
trips[["VendorID", "fare_amount", "tip_amount"]]   # list of names gives a DataFrame
trips["fare_amount"]                              # a single name gives a Series (one column)
```

> **Note:** Oracle folds unquoted identifiers to uppercase, so `vendorid` matches `VENDORID`. pandas column
> names are exact, case-sensitive strings: `trips["vendorid"]` raises `KeyError`.

### 1.2 Column aliases

```sql
SELECT fare_amount AS fare, tip_amount AS tip FROM trips;
```

```python
trips[["fare_amount", "tip_amount"]].rename(columns={"fare_amount": "fare", "tip_amount": "tip"})
```

Table aliases (`FROM trips t`) have no equivalent. You use variable names instead.

### 1.3 Computed columns

```sql
SELECT t.*,
       fare_amount + tip_amount                    AS fare_plus_tip,
       tip_amount / NULLIF(fare_amount, 0) * 100   AS tip_pct
FROM   trips t;
```

```python
trips.assign(
    fare_plus_tip=trips["fare_amount"] + trips["tip_amount"],
    tip_pct=lambda d: d["tip_amount"] / d["fare_amount"].mask(d["fare_amount"] == 0) * 100,
)
```

> **Note:** pandas does not raise ORA-01476 on division by zero. `x / 0` gives `inf` and `0 / 0` gives `NaN`.
> `assign` returns a new DataFrame. To keep the columns, write `trips = trips.assign(...)` or
> `trips["fare_plus_tip"] = ...`. Inside `assign`, a lambda can refer to columns created earlier in the same call.

### 1.4 SELECT * except / columns by pattern

```sql
-- Oracle has no "SELECT * EXCEPT"; you list the columns explicitly
SELECT vendorid, fare_amount, tip_amount, tolls_amount, total_amount FROM trips;
```

```python
trips.drop(columns=["store_and_fwd_flag", "RatecodeID"])   # everything except these
trips.filter(like="amount")                                # columns whose name contains "amount"
trips.filter(regex=r"^(VendorID|.*_amount)$")
trips.select_dtypes("number")                              # numeric columns only
```

### 1.5 DISTINCT

```sql
SELECT DISTINCT payment_type FROM trips;
SELECT DISTINCT vendorid, payment_type FROM trips;
SELECT COUNT(DISTINCT payment_type) FROM trips;
```

```python
trips["payment_type"].unique()                         # NumPy array, in order of first appearance
trips["payment_type"].drop_duplicates()                # Series
trips[["VendorID", "payment_type"]].drop_duplicates()  # DataFrame
trips["payment_type"].nunique()
```

> **Note:** Like DISTINCT, `unique()`/`drop_duplicates()` keep a single NULL (NaN) value, and `nunique()` leaves NULLs
> out unless you pass `dropna=False`. The result is unsorted, so add `.sort_values()` if order matters.

---

## 2. WHERE

### 2.1 Comparisons

```sql
SELECT * FROM trips WHERE fare_amount > 50;
SELECT vendorid, fare_amount FROM trips WHERE fare_amount > 50;
```

```python
trips[trips["fare_amount"] > 50]
trips.loc[trips["fare_amount"] > 50, ["VendorID", "fare_amount"]]   # filter and project in one step
```

Operators: `=` becomes `==`. `<>`/`!=` stays `!=`. `<`, `<=`, `>`, `>=` are the same.

### 2.2 AND / OR / NOT

```sql
SELECT * FROM trips
WHERE  fare_amount > 20
AND    (payment_type = 1 OR tip_amount > 0)
AND    NOT vendorid = 2;
```

```python
trips[
    (trips["fare_amount"] > 20)
    & ((trips["payment_type"] == 1) | (trips["tip_amount"] > 0))
    & ~(trips["VendorID"] == 2)
]
```

> **Note:** `&`, `|` and `~` bind more tightly than `>` and `==`, so the parentheses around each comparison are
> **mandatory**. Python's `and`/`or`/`not` raise "truth value of a Series is ambiguous".
>
> **NULL trap:** Oracle uses three-valued logic. `WHERE passenger_count <> 1` drops rows where passenger_count
> is NULL. In pandas, `s != 1` is **True** for NaN, and `~(s == 1)` is also True for NaN. To match Oracle, add
> `& s.notna()`.

```python
pc = trips["passenger_count"]
trips[pc != 1]                  # includes NaN rows (differs from SQL)
trips[(pc != 1) & pc.notna()]   # same as Oracle: WHERE passenger_count <> 1
```

### 2.3 IN / NOT IN

```sql
SELECT * FROM trips WHERE payment_type IN (1, 2);
SELECT * FROM trips WHERE payment_type NOT IN (3, 4);
```

```python
trips[trips["payment_type"].isin([1, 2])]
trips[~trips["payment_type"].isin([3, 4])]
```

> **Note:** `~isin` keeps rows where the column is NaN. Oracle's `NOT IN` drops them. See also the
> NOT IN + NULL trap in [13.2](#132-in--not-in-subquery-and-the-null-trap).

### 2.4 BETWEEN

```sql
SELECT * FROM trips WHERE fare_amount BETWEEN 10 AND 20;
SELECT * FROM trips
WHERE  tpep_pickup_datetime >= DATE '2024-01-01'
AND    tpep_pickup_datetime <  DATE '2024-01-02';
```

```python
trips[trips["fare_amount"].between(10, 20)]          # inclusive at both ends, same as SQL
pickup = trips["tpep_pickup_datetime"]
trips[(pickup >= "2024-01-01") & (pickup < "2024-01-02")]   # half-open date range; strings are parsed
```

> **Note:** `between(a, b, inclusive="left")` gives a half-open interval. Write date ranges as `>= start` and
> `< next_day`, just as you would in Oracle, so the time portion doesn't drop rows at the end of the range.

### 2.5 LIKE (including escaping)

```sql
SELECT * FROM zones WHERE zone LIKE 'Upper%';          -- starts with
SELECT * FROM zones WHERE zone LIKE '%Airport';        -- ends with
SELECT * FROM zones WHERE zone LIKE '%Park%';          -- contains
SELECT * FROM zones WHERE zone LIKE 'J_m%';            -- _ = exactly one character
SELECT * FROM zones WHERE UPPER(zone) LIKE '%PARK%';   -- case-insensitive
SELECT * FROM zones WHERE service_zone LIKE '%\_%' ESCAPE '\';   -- literal underscore
```

```python
z = zones["Zone"]
zones[z.str.startswith("Upper", na=False)]
zones[z.str.endswith("Airport", na=False)]
zones[z.str.contains("Park", regex=False, na=False)]
zones[z.str.match(r"J.m", na=False)]                          # match() anchors at the start only
zones[z.str.contains("park", case=False, regex=False, na=False)]
zones[zones["service_zone"].str.contains("_", regex=False, na=False)]  # regex=False: no escaping needed
```

A helper that converts an Oracle LIKE pattern exactly (whole-string match, `%`, `_`, optional ESCAPE):

```python
def sql_like(series, pattern, escape=None, case=True):
    """Oracle LIKE semantics: % = any run of chars, _ = one char, pattern must match the whole value."""
    parts, i = [], 0
    while i < len(pattern):
        ch = pattern[i]
        if escape is not None and ch == escape and i + 1 < len(pattern):
            parts.append(re.escape(pattern[i + 1]))
            i += 2
            continue
        parts.append(".*" if ch == "%" else "." if ch == "_" else re.escape(ch))
        i += 1
    return series.str.fullmatch("".join(parts), case=case, flags=re.DOTALL, na=False)

zones[sql_like(zones["Zone"], "%Park%")]
zones[sql_like(zones["Zone"], "J_m%")]
zones[sql_like(zones["service_zone"], r"%\_%", escape="\\")]
```

> **Note:** Oracle `LIKE` is case-sensitive, and so are the pandas `.str` methods unless you pass `case=False`.
> `contains` treats its argument as a **regex** by default, so `.`, `(`, `+` and `?` are special. Pass
> `regex=False` for a literal search, or wrap the text in `re.escape(...)`. `na=False` makes NULL values evaluate
> to False, as they do in SQL.

### 2.6 IS NULL / IS NOT NULL

```sql
SELECT * FROM trips WHERE passenger_count IS NULL;
SELECT * FROM trips WHERE passenger_count IS NOT NULL AND ratecodeid IS NOT NULL;
```

```python
trips[trips["passenger_count"].isna()]
trips[trips["passenger_count"].notna() & trips["RatecodeID"].notna()]
trips.dropna(subset=["passenger_count", "RatecodeID"])     # same as the line above
trips[trips.isna().any(axis=1)]                            # rows with a NULL in any column
```

> **Note:** As with `= NULL` in SQL, `s == None` and `s == np.nan` are never True. Use `isna()`. Oracle also
> treats the empty string `''` as NULL. pandas does not: `""` is an ordinary value, and `isna()` is False for it.

### 2.7 `query()`: the SQL-flavoured alternative

```sql
SELECT * FROM trips
WHERE  fare_amount > :min_fare AND payment_type IN (1, 2) AND NOT vendorid = 2;
```

```python
min_fare = 20
trips.query("fare_amount > @min_fare and payment_type in [1, 2] and not VendorID == 2")
zones.query("Borough == 'Queens' and LocationID < 50")
```

> **Note:** `@name` reads a Python variable, much like a bind variable. Column names with spaces need backticks:
> ``df.query("`my col` > 0")``. `query()` reads well, but it is a string, so typos only show up at run time.

---

## 3. ORDER BY

### 3.1 One or more keys, mixed directions

```sql
SELECT * FROM trips ORDER BY fare_amount DESC;
SELECT * FROM trips ORDER BY vendorid ASC, fare_amount DESC;
```

```python
trips.sort_values("fare_amount", ascending=False)
trips.sort_values(["VendorID", "fare_amount"], ascending=[True, False])
```

### 3.2 NULLS FIRST / NULLS LAST

```sql
SELECT * FROM trips ORDER BY passenger_count DESC NULLS LAST;
SELECT * FROM trips ORDER BY passenger_count NULLS FIRST;
SELECT * FROM trips ORDER BY passenger_count DESC;   -- Oracle default for DESC is NULLS FIRST
```

```python
trips.sort_values("passenger_count", ascending=False, na_position="last")
trips.sort_values("passenger_count", na_position="first")
trips.sort_values("passenger_count", ascending=False, na_position="first")  # Oracle's DESC default
```

> **Note:** Oracle's defaults are ASC → NULLS LAST and DESC → NULLS FIRST. pandas always defaults to
> `na_position="last"`, whatever the direction, so a plain descending sort puts NULLs at the **opposite** end
> from Oracle.

`na_position` applies to every key at once. To mix NULL placement across keys, sort on a helper column:

```sql
SELECT * FROM trips ORDER BY passenger_count ASC NULLS FIRST, tip_amount DESC NULLS LAST;
```

```python
(trips
    .assign(_pc_present=trips["passenger_count"].notna())        # False (= NULL) sorts first
    .sort_values(["_pc_present", "passenger_count", "tip_amount"],
                 ascending=[True, True, False], na_position="last")
    .drop(columns="_pc_present"))
```

### 3.3 Order by an expression, and stable sorts

```sql
SELECT * FROM zones ORDER BY UPPER(zone);
SELECT * FROM trips ORDER BY tip_amount / NULLIF(fare_amount, 0) DESC;
```

```python
zones.sort_values("Zone", key=lambda s: s.str.upper())
trips.assign(_r=trips["tip_amount"] / trips["fare_amount"].mask(trips["fare_amount"] == 0)) \
     .sort_values("_r", ascending=False).drop(columns="_r")
trips.sort_values("fare_amount", kind="stable")   # ties keep their current relative order
```

> **Note:** A SQL result without ORDER BY has no guaranteed order. A DataFrame always has a definite row order,
> which is the order of its index. After filtering, rows keep their original index labels. Use
> `.reset_index(drop=True)` (or `ignore_index=True` in `sort_values`) to renumber them 0..n-1.

---

## 4. Row limiting

### 4.1 ROWNUM / FETCH FIRST

```sql
SELECT * FROM trips WHERE ROWNUM <= 10;                                    -- any 10 rows
SELECT * FROM trips ORDER BY fare_amount DESC FETCH FIRST 10 ROWS ONLY;   -- 12c+
SELECT * FROM (SELECT * FROM trips ORDER BY fare_amount DESC) WHERE ROWNUM <= 10;   -- pre-12c
SELECT * FROM trips ORDER BY fare_amount DESC FETCH FIRST 10 ROWS WITH TIES;
SELECT * FROM trips ORDER BY fare_amount DESC FETCH FIRST 10 PERCENT ROWS ONLY;
```

```python
trips.head(10)
trips.sort_values("fare_amount", ascending=False).head(10)
trips.nlargest(10, "fare_amount")                 # same result, faster; nsmallest() for ascending
trips.nlargest(10, "fare_amount", keep="all")     # WITH TIES
trips.sort_values("fare_amount", ascending=False).head(int(np.ceil(len(trips) * 0.10)))
```

> **Note:** The classic Oracle trap, where `WHERE ROWNUM <= 10 ORDER BY ...` takes 10 rows and *then* sorts them,
> can't happen in pandas. Operations run in the order you chain them. `nlargest` drops NaN values.

### 4.2 OFFSET (pagination)

```sql
SELECT * FROM trips ORDER BY fare_amount DESC OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY;
-- pre-12c:
SELECT * FROM (SELECT t.*, ROWNUM rn FROM (SELECT * FROM trips ORDER BY fare_amount DESC) t)
WHERE rn BETWEEN 21 AND 30;
```

```python
trips.sort_values("fare_amount", ascending=False).iloc[20:30]
```

> **Note:** `iloc` positions are **0-based**, and the end of a slice is **excluded**. Rows 21–30 in SQL terms are
> therefore `iloc[20:30]`. (`loc` slices by *label* and *includes* the end label, which is a common source of confusion.)

### 4.3 Top-N per group

```sql
SELECT *
FROM  (SELECT t.*,
              ROW_NUMBER() OVER (PARTITION BY pulocationid ORDER BY fare_amount DESC) AS rn
       FROM   trips t)
WHERE  rn <= 3;
```

```python
(trips
    .sort_values("fare_amount", ascending=False)
    .groupby("PULocationID")
    .head(3))

# with ties, i.e. RANK() <= 3 instead of ROW_NUMBER() <= 3
trips[trips.groupby("PULocationID")["fare_amount"].rank(method="min", ascending=False) <= 3]
```

> **Note:** `groupby(...).head(n)` keeps the frame's current order, so sort first. To break ties
> deterministically, add a second sort key, just as you would add one to the window's ORDER BY.

---

## 5. Aggregates, GROUP BY, HAVING

### 5.1 COUNT(*) vs COUNT(col) vs COUNT(DISTINCT col)

```sql
SELECT COUNT(*), COUNT(passenger_count), COUNT(DISTINCT pulocationid) FROM trips;
```

```python
len(trips)                           # COUNT(*): all rows
trips["passenger_count"].count()     # COUNT(col): non-NULL values only
trips["PULocationID"].nunique()      # COUNT(DISTINCT col): NULL excluded
trips.count()                        # COUNT(col) for every column at once
```

### 5.2 SUM / AVG / MIN / MAX (and friends)

```sql
SELECT SUM(fare_amount), AVG(fare_amount), MIN(fare_amount), MAX(fare_amount),
       MEDIAN(fare_amount), STDDEV(fare_amount), VARIANCE(fare_amount)
FROM   trips;
```

```python
trips["fare_amount"].agg(["sum", "mean", "min", "max", "median", "std", "var"])
trips[["fare_amount", "tip_amount"]].agg(["sum", "mean"])   # several columns
```

> **Note:** Like SQL aggregates, these skip NULLs. One important difference: **SUM over no rows, or over only
> NULLs, is 0 in pandas but NULL in Oracle.** Use `.sum(min_count=1)` to get NaN instead. `std()` and
> `var()` are the *sample* versions (ddof=1), which matches Oracle's `STDDEV` and `VARIANCE`.

```python
trips.loc[trips["fare_amount"] > 1e9, "fare_amount"].sum()              # 0.0
trips.loc[trips["fare_amount"] > 1e9, "fare_amount"].sum(min_count=1)   # nan, like SQL NULL
```

### 5.3 GROUP BY with named aggregation

```sql
SELECT   pulocationid, COUNT(*) AS trips, AVG(fare_amount) AS avg_fare
FROM     trips
GROUP BY pulocationid
ORDER BY trips DESC;
```

```python
(trips
    .groupby("PULocationID")
    .agg(trips=("fare_amount", "size"),        # "size" counts rows including NULLs = COUNT(*)
         avg_fare=("fare_amount", "mean"))
    .sort_values("trips", ascending=False)
    .reset_index())                            # move the group key back into a column
```

Several keys and several aggregates:

```sql
SELECT   vendorid, payment_type,
         COUNT(*)                     AS n,
         COUNT(passenger_count)       AS n_with_pax,
         COUNT(DISTINCT pulocationid) AS distinct_pu,
         SUM(total_amount)            AS revenue,
         AVG(tip_amount)              AS avg_tip
FROM     trips
GROUP BY vendorid, payment_type;
```

```python
summary = (trips
    .groupby(["VendorID", "payment_type"], as_index=False)
    .agg(n=("fare_amount", "size"),
         n_with_pax=("passenger_count", "count"),
         distinct_pu=("PULocationID", "nunique"),
         revenue=("total_amount", "sum"),
         avg_tip=("tip_amount", "mean")))
```

> **Note:** By default, **groupby silently drops rows whose key is NULL**. Oracle keeps them as a NULL group.
> Pass `groupby(..., dropna=False)` to match Oracle. groupby also sorts by the keys (`sort=True`).

### 5.4 GROUP BY an expression

```sql
SELECT TRUNC(tpep_pickup_datetime) AS pickup_day, SUM(total_amount)
FROM   trips
GROUP  BY TRUNC(tpep_pickup_datetime);
```

```python
trips.groupby(trips["tpep_pickup_datetime"].dt.normalize().rename("pickup_day"))["total_amount"].sum()

# time buckets: resample / Grouper (note: these also emit EMPTY buckets, which GROUP BY never does)
trips.resample("D", on="tpep_pickup_datetime")["total_amount"].sum()
trips.groupby(pd.Grouper(key="tpep_pickup_datetime", freq="h")).size()
```

### 5.5 HAVING

```sql
SELECT pulocationid, COUNT(*) AS n, AVG(fare_amount) AS avg_fare
FROM   trips
GROUP  BY pulocationid
HAVING COUNT(*) >= 5;
```

```python
g = trips.groupby("PULocationID").agg(n=("fare_amount", "size"), avg_fare=("fare_amount", "mean"))
g[g["n"] >= 5]
g.query("n >= 5")                                   # same

# keep the *detail rows* of groups that pass the HAVING test
trips.groupby("PULocationID").filter(lambda d: len(d) >= 5)
trips[trips.groupby("PULocationID")["fare_amount"].transform("size") >= 5]   # faster equivalent
```

### 5.6 Conditional aggregation: SUM(CASE ...), COUNT(CASE ...)

```sql
SELECT vendorid,
       SUM(CASE WHEN payment_type = 1 THEN 1 ELSE 0 END)       AS card_trips,
       AVG(CASE WHEN payment_type = 1 THEN tip_amount END)     AS avg_card_tip
FROM   trips
GROUP  BY vendorid;
```

```python
(trips
    .assign(is_card=trips["payment_type"].eq(1),
            card_tip=trips["tip_amount"].where(trips["payment_type"].eq(1)))   # NaN where not card
    .groupby("VendorID")
    .agg(card_trips=("is_card", "sum"), avg_card_tip=("card_tip", "mean")))
```

### 5.7 LISTAGG

```sql
SELECT borough, LISTAGG(zone, ', ') WITHIN GROUP (ORDER BY zone) AS zones
FROM   zones
GROUP  BY borough;
```

```python
(zones
    .dropna(subset=["Zone"])          # LISTAGG ignores NULLs; str.join would fail on NaN
    .sort_values("Zone")
    .groupby("Borough")["Zone"]
    .agg(", ".join))
```

### 5.8 ROLLUP / CUBE / GROUPING SETS (approximate)

pandas has no ROLLUP. Build each grouping level and `concat` them. Columns that a level doesn't group by
come out as NaN, playing the part of the NULLs that ROLLUP puts in subtotal rows.

```sql
SELECT vendorid, payment_type, SUM(total_amount) AS total
FROM   trips
GROUP  BY ROLLUP (vendorid, payment_type);
```

```python
by_both = trips.groupby(["VendorID", "payment_type"], as_index=False)["total_amount"].sum()
by_vendor = trips.groupby("VendorID", as_index=False)["total_amount"].sum()
grand = pd.DataFrame({"total_amount": [trips["total_amount"].sum()]})

rollup = (pd.concat([by_both, by_vendor, grand], ignore_index=True)
            .astype({"VendorID": "Int64", "payment_type": "Int64"})    # keep ints despite NULLs
            .sort_values(["VendorID", "payment_type"], na_position="last", ignore_index=True))
```

CUBE (every combination of keys) or GROUPING SETS (a chosen list of combinations):

```sql
SELECT vendorid, payment_type, SUM(total_amount) FROM trips GROUP BY CUBE (vendorid, payment_type);
```

```python
from itertools import combinations

keys = ["VendorID", "payment_type"]
grouping_sets = [list(c) for r in range(len(keys), 0, -1) for c in combinations(keys, r)]  # CUBE minus ()
parts = [trips.groupby(gs, as_index=False)["total_amount"].sum().assign(grouping=",".join(gs))
         for gs in grouping_sets]
parts.append(pd.DataFrame({"total_amount": [trips["total_amount"].sum()], "grouping": ["()"]}))
cube = pd.concat(parts, ignore_index=True).astype({"VendorID": "Int64", "payment_type": "Int64"})
```

For a 2-D report with totals, `pivot_table(margins=True)` gives a ROLLUP-like layout:

```python
trips.pivot_table(index="VendorID", columns="payment_type", values="total_amount",
                  aggfunc="sum", margins=True, margins_name="Total")
```

> **Note:** The `grouping` column above does the job of Oracle's `GROUPING()`/`GROUPING_ID()`. Without it, you can't
> tell a subtotal row from a group whose key really is NULL.

---

## 6. Joins

### 6.1 INNER JOIN

```sql
SELECT t.*, z.borough, z.zone
FROM   trips t
JOIN   zones z ON t.pulocationid = z.locationid;
```

```python
trips.merge(zones[["LocationID", "Borough", "Zone"]],
            left_on="PULocationID", right_on="LocationID")          # how="inner" is the default
# if the key had the same name on both sides:  a.merge(b, on="key")
```

> **Note:** `merge` defaults to an **inner** join (`DataFrame.join` defaults to *left*). With `left_on`/`right_on`,
> both key columns are kept, so drop one with `.drop(columns="LocationID")`. Clashing non-key column names get
> the suffixes `_x`/`_y`. Set your own with `suffixes=(...)`.

### 6.2 LEFT / RIGHT / FULL OUTER JOIN

```sql
SELECT t.*, z.zone FROM trips t LEFT  JOIN zones z ON t.pulocationid = z.locationid;
SELECT t.*, z.zone FROM trips t RIGHT JOIN zones z ON t.pulocationid = z.locationid;
SELECT t.*, z.zone FROM trips t FULL OUTER JOIN zones z ON t.pulocationid = z.locationid;
-- old Oracle syntax for the LEFT JOIN:  WHERE t.pulocationid = z.locationid(+)
```

```python
trips.merge(zones, how="left", left_on="PULocationID", right_on="LocationID")
trips.merge(zones, how="right", left_on="PULocationID", right_on="LocationID")
trips.merge(zones, how="outer", left_on="PULocationID", right_on="LocationID")
```

> **Note:** Unmatched rows get NaN. An integer column that picks up NaN becomes **float64**. Here `LocationID`
> turns into `1.0, 2.0, …`. Convert it back with `.astype("Int64")` (nullable integer). In a filter after an
> outer join, test `isna()` rather than `== None`.

### 6.3 CROSS JOIN

```sql
SELECT v.vendorid, p.payment_type
FROM   (SELECT 1 vendorid FROM dual UNION ALL SELECT 2 FROM dual) v
CROSS  JOIN (SELECT LEVEL payment_type FROM dual CONNECT BY LEVEL <= 4) p;
```

```python
vendors = pd.DataFrame({"VendorID": [1, 2]})
pay_types = pd.DataFrame({"payment_type": [1, 2, 3, 4]})
grid = vendors.merge(pay_types, how="cross")

# typical use: a complete grid so missing combinations show as 0
counts = trips.groupby(["VendorID", "payment_type"]).size().rename("n").reset_index()
grid.merge(counts, how="left", on=["VendorID", "payment_type"]).fillna({"n": 0}).astype({"n": "int64"})
```

### 6.4 Non-equi joins (BETWEEN in ON)

```sql
SELECT t.*, b.band
FROM   trips t JOIN fare_bands b ON t.fare_amount >= b.lo AND t.fare_amount < b.hi;
```

```python
bands = pd.DataFrame({"lo": [0, 10, 30], "hi": [10, 30, np.inf], "band": ["low", "mid", "high"]})

trips.merge(bands, how="cross").query("fare_amount >= lo and fare_amount < hi")   # small tables only
trips.assign(band=pd.cut(trips["fare_amount"], bins=[0, 10, 30, np.inf],
                         labels=["low", "mid", "high"], right=False))            # contiguous ranges
```

> **Note:** pandas has no general non-equi join. Cross join + filter costs `len(a) * len(b)` rows. Use `pd.cut` for
> contiguous ranges, and `pd.merge_asof` for "nearest earlier row" (as-of) joins.

### 6.5 Self join

```sql
SELECT a.zone AS zone_a, b.zone AS zone_b, a.borough
FROM   zones a JOIN zones b ON a.borough = b.borough AND a.locationid < b.locationid;
```

```python
pairs = zones.merge(zones, on="Borough", suffixes=("_a", "_b"))
pairs = pairs.loc[pairs["LocationID_a"] < pairs["LocationID_b"], ["Zone_a", "Zone_b", "Borough"]]
```

### 6.6 Joining the same lookup twice (pickup and dropoff zones)

```sql
SELECT t.*,
       pu.borough AS pickup_borough,  pu.zone AS pickup_zone,
       dz.borough AS dropoff_borough, dz.zone AS dropoff_zone
FROM   trips t
LEFT   JOIN zones pu ON t.pulocationid = pu.locationid
LEFT   JOIN zones dz ON t.dolocationid = dz.locationid;
```

```python
lookup = zones[["LocationID", "Borough", "Zone"]]
pu_z = lookup.add_prefix("pickup_")     # pickup_LocationID, pickup_Borough, pickup_Zone
do_z = lookup.add_prefix("dropoff_")

trips_z = (trips
    .merge(pu_z, how="left", left_on="PULocationID", right_on="pickup_LocationID", validate="many_to_one")
    .merge(do_z, how="left", left_on="DOLocationID", right_on="dropoff_LocationID", validate="many_to_one")
    .drop(columns=["pickup_LocationID", "dropoff_LocationID"]))

# lighter alternative for a single column: Series.map against a key-indexed Series
zone_name = zones.set_index("LocationID")["Zone"]
trips.assign(pickup_zone=trips["PULocationID"].map(zone_name),
             dropoff_zone=trips["DOLocationID"].map(zone_name))
```

### 6.7 Multi-column keys

```sql
SELECT d.*, tg.target
FROM   daily d
LEFT   JOIN targets tg ON tg.vendorid = d.vendorid AND tg.pickup_day = d.pickup_day;
```

```python
daily = (trips.assign(pickup_day=trips["tpep_pickup_datetime"].dt.normalize())
              .groupby(["VendorID", "pickup_day"], as_index=False)
              .agg(n=("fare_amount", "size")))
targets = pd.DataFrame({"VendorID": [1, 2],
                        "pickup_day": pd.to_datetime(["2024-01-01", "2024-01-01"]),
                        "target": [100, 150]})
daily.merge(targets, how="left", on=["VendorID", "pickup_day"])
# different names on each side: left_on=["a", "b"], right_on=["x", "y"]
```

> **Note:** Key dtypes must be compatible. An int key never matches a string key: Oracle would convert
> implicitly, pandas won't. Check with `.dtypes` and cast with `astype` first.

### 6.8 `indicator=True` and `validate=`

```sql
-- find trips whose pickup zone is missing from ZONES (orphans)
SELECT t.* FROM trips t
WHERE  NOT EXISTS (SELECT 1 FROM zones z WHERE z.locationid = t.pulocationid);
```

```python
chk = trips.merge(zones, how="left", left_on="PULocationID", right_on="LocationID",
                  indicator=True, validate="many_to_one")
chk["_merge"].value_counts()                                    # both / left_only / right_only
chk.loc[chk["_merge"] == "left_only", "PULocationID"].unique()  # orphan keys
```

> **Note on duplicate keys:** as in SQL, a key that appears k times on one side and m times on the other produces
> k×m rows. A lookup table with an accidental duplicate quietly **multiplies** your fact rows. Pass
> `validate="many_to_one"` (or `"one_to_one"`, `"one_to_many"`) to have `merge` raise `MergeError` instead.
>
> **NULL keys:** Oracle never matches `NULL = NULL` in a join. **pandas `merge` does match NaN to NaN.**
> Drop or fill NULL keys before merging if that matters.

---

## 7. Set operations

```python
# two small inputs used below
day1 = trips.loc[trips["tpep_pickup_datetime"].dt.day == 1, ["PULocationID"]]
day2 = trips.loc[trips["tpep_pickup_datetime"].dt.day == 2, ["PULocationID"]]
```

### 7.1 UNION ALL / UNION

```sql
SELECT pulocationid FROM trips WHERE EXTRACT(DAY FROM tpep_pickup_datetime) = 1
UNION ALL
SELECT pulocationid FROM trips WHERE EXTRACT(DAY FROM tpep_pickup_datetime) = 2;
-- UNION (distinct) is the same with UNION instead of UNION ALL
```

```python
pd.concat([day1, day2], ignore_index=True)                       # UNION ALL
pd.concat([day1, day2], ignore_index=True).drop_duplicates()     # UNION
```

> **Note:** SQL matches UNION columns **by position**. `concat` matches them **by name**, and mismatched names give
> extra NaN-filled columns. Rename the columns first so they line up.

### 7.2 INTERSECT

```sql
SELECT pulocationid FROM ... day 1 ...
INTERSECT
SELECT pulocationid FROM ... day 2 ...;
```

```python
day1.drop_duplicates().merge(day2.drop_duplicates(), how="inner")   # joins on all common columns
# single column shortcut:
day1.loc[day1["PULocationID"].isin(day2["PULocationID"])].drop_duplicates()
```

### 7.3 MINUS (EXCEPT)

```sql
SELECT pulocationid FROM ... day 1 ...
MINUS
SELECT pulocationid FROM ... day 2 ...;
```

```python
m = day1.drop_duplicates().merge(day2.drop_duplicates(), how="left", indicator=True)
m.loc[m["_merge"] == "left_only"].drop(columns="_merge")
# single column shortcut:
day1.loc[~day1["PULocationID"].isin(day2["PULocationID"])].drop_duplicates()
```

> **Note:** Oracle set operators treat two NULLs as equal, and so do `merge`, `isin` and `drop_duplicates`, so the
> results agree here.

---

## 8. Conditional logic

### 8.1 Searched CASE

```sql
SELECT t.*,
       CASE WHEN trip_distance < 2  THEN 'short'
            WHEN trip_distance < 10 THEN 'medium'
            ELSE 'long' END AS trip_len
FROM   trips t;
```

```python
# Series.case_when (pandas >= 2.2): start from the ELSE value; the first matching condition wins, like CASE
trips["trip_len"] = pd.Series("long", index=trips.index).case_when([
    (trips["trip_distance"] < 2, "short"),
    (trips["trip_distance"] < 10, "medium"),
])

# np.select: same semantics, returns a NumPy array
trips["trip_len"] = np.select(
    [trips["trip_distance"] < 2, trips["trip_distance"] < 10],
    ["short", "medium"],
    default="long",
)

# np.where: a simple IF/ELSE
trips["is_card"] = np.where(trips["payment_type"] == 1, "Y", "N")

# ranges specifically: pd.cut
trips["trip_len"] = pd.cut(trips["trip_distance"], [-np.inf, 2, 10, np.inf],
                           labels=["short", "medium", "long"], right=False)
```

> **Note:** A NULL in a condition evaluates to False in both worlds, so the row falls through to ELSE. CASE
> with no ELSE returns NULL. To get that, start `case_when` from `pd.Series(np.nan, index=..., dtype="str")`.
> Always give `np.select` a `default=` of the same type as the choices.

### 8.2 Simple CASE and DECODE

```sql
SELECT CASE payment_type WHEN 1 THEN 'Credit card' WHEN 2 THEN 'Cash' ELSE 'Other' END FROM trips;
SELECT DECODE(payment_type, 1, 'Credit card', 2, 'Cash', 3, 'No charge', 4, 'Dispute', 'Other') FROM trips;
```

```python
pay_names = {1: "Credit card", 2: "Cash", 3: "No charge", 4: "Dispute"}
trips["payment_type"].map(pay_names).fillna("Other")
```

> **Note:** `DECODE(x, NULL, 'none', ...)` matches NULLs, but a simple `CASE x WHEN NULL` never does. `map()`
> sends NaN to NaN, so handle NULL explicitly: `s.map(d).mask(s.isna(), "none").fillna("Other")`.

### 8.3 NVL / NVL2 / COALESCE / NULLIF

```sql
SELECT NVL(passenger_count, 1),
       NVL2(passenger_count, 'known', 'unknown'),
       COALESCE(airport_fee, congestion_surcharge, 0),
       NULLIF(fare_amount, 0)
FROM   trips;
```

```python
trips["passenger_count"].fillna(1)                                   # NVL
trips.fillna({"passenger_count": 1, "RatecodeID": 99})               # NVL on several columns at once
np.where(trips["passenger_count"].notna(), "known", "unknown")      # NVL2
trips["Airport_fee"].combine_first(trips["congestion_surcharge"]).fillna(0)        # COALESCE(a, b, 0)
trips[["Airport_fee", "congestion_surcharge"]].bfill(axis=1).iloc[:, 0].fillna(0)  # COALESCE across N columns
trips["fare_amount"].mask(trips["fare_amount"] == 0)                # NULLIF(fare_amount, 0)
```

> **Note:** NULLIF on an integer column produces NaN, which turns the column into float64. Use `astype("Int64")`
> if you need to keep integers.

### 8.4 GREATEST / LEAST

```sql
SELECT GREATEST(fare_amount, tip_amount), LEAST(fare_amount, tip_amount) FROM trips;
```

```python
trips[["fare_amount", "tip_amount"]].max(axis=1)
trips[["fare_amount", "tip_amount"]].min(axis=1, skipna=False)   # skipna=False: any NULL → NULL, like Oracle
```

> **Note:** Oracle's GREATEST/LEAST return NULL if any argument is NULL. pandas skips NaN unless you pass `skipna=False`.

---

## 9. String functions

### 9.1 UPPER / LOWER / INITCAP / LENGTH

```sql
SELECT UPPER(zone), LOWER(zone), INITCAP(zone), LENGTH(zone) FROM zones;
```

```python
zones["Zone"].str.upper()
zones["Zone"].str.lower()
zones["Zone"].str.title()
zones["Zone"].str.len()
```

> **Note:** `title()` is close to INITCAP but not identical: it capitalises after digits (`"3rd"` → `"3Rd"`).
> Oracle's `LENGTH('')` is NULL (because `''` is NULL), while `"".str.len()` is 0.

### 9.2 SUBSTR (1-based) → slicing (0-based)

```sql
SELECT SUBSTR(zone, 1, 3),    -- first 3 chars
       SUBSTR(zone, 5),       -- from the 5th char to the end
       SUBSTR(zone, -3),      -- last 3 chars
       SUBSTR(zone, 2, 4)     -- 4 chars starting at position 2
FROM   zones;
```

```python
zones["Zone"].str[:3]               # or .str.slice(0, 3)
zones["Zone"].str[4:]
zones["Zone"].str[-3:]
zones["Zone"].str[1:5]              # SUBSTR(s, m, n) == s.str[m-1 : m-1+n]
```

### 9.3 INSTR

```sql
SELECT INSTR(zone, '/')        AS first_slash,    -- 1-based, 0 if not found
       INSTR(zone, ' ', 1, 2)  AS second_space
FROM   zones;
```

```python
zones["Zone"].str.find("/") + 1      # find() is 0-based with -1 = not found, so +1 gives Oracle's numbering

def instr(s, sub, occurrence=1):
    pos = -1
    for _ in range(occurrence):
        pos = s.find(sub, pos + 1)
        if pos == -1:
            return 0
    return pos + 1

zones["Zone"].map(lambda s: instr(s, " ", 2), na_action="ignore")
```

### 9.4 TRIM / LTRIM / RTRIM

```sql
SELECT TRIM(zone), LTRIM(zone), RTRIM(zone),
       TRIM(BOTH '/' FROM zone), LTRIM(TO_CHAR(locationid, '000'), '0')
FROM   zones;
```

```python
zones["Zone"].str.strip()
zones["Zone"].str.lstrip()
zones["Zone"].str.rstrip()
zones["Zone"].str.strip("/")
zones["LocationID"].astype(str).str.zfill(3).str.lstrip("0")
```

> **Note:** Oracle `TRIM` removes one character. `LTRIM/RTRIM(s, set)` and pandas `strip(chars)` both remove *any
> character in the set*.

### 9.5 LPAD / RPAD

```sql
SELECT LPAD(locationid, 5, '0'), RPAD(zone, 20, '.') FROM zones;
```

```python
zones["LocationID"].astype(str).str.zfill(5)
zones["LocationID"].astype(str).str.pad(5, side="left", fillchar="0")
zones["Zone"].str.pad(20, side="right", fillchar=".").str[:20]
```

> **Note:** Oracle `LPAD`/`RPAD` **truncate** values longer than the target length. pandas `pad` does not, so add
> `.str[:n]` to mimic Oracle.

### 9.6 REPLACE / TRANSLATE

```sql
SELECT REPLACE(zone, '/', ' & '), TRANSLATE(zone, 'aeiou', 'AEIOU') FROM zones;
```

```python
zones["Zone"].str.replace("/", " & ", regex=False)
zones["Zone"].str.translate(str.maketrans("aeiou", "AEIOU"))
```

### 9.7 REGEXP_LIKE / REGEXP_SUBSTR / REGEXP_REPLACE / REGEXP_COUNT

```sql
SELECT * FROM zones WHERE REGEXP_LIKE(zone, '^(East|West) ');
SELECT * FROM zones WHERE REGEXP_LIKE(zone, 'park', 'i');
SELECT REGEXP_SUBSTR(zone, '^[^/]+')             AS before_slash,
       REGEXP_SUBSTR(zone, '/(.+)$', 1, 1, NULL, 1) AS after_slash,
       REGEXP_REPLACE(zone, '\s+', ' ')          AS squeezed,
       REGEXP_REPLACE(zone, '(\w+)/(\w+)', '\2/\1') AS swapped,
       REGEXP_COUNT(zone, '[aeiou]')             AS vowels
FROM   zones;
```

```python
zones[zones["Zone"].str.contains(r"^(?:East|West) ", na=False)]   # (?:...) = non-capturing group
zones[zones["Zone"].str.contains("park", case=False, na=False)]
zones["Zone"].str.extract(r"^([^/]+)", expand=False)               # extract() needs a capture group
zones["Zone"].str.extract(r"/(.+)$", expand=False)
zones["Zone"].str.replace(r"\s+", " ", regex=True)
zones["Zone"].str.replace(r"(\w+)/(\w+)", r"\2/\1", regex=True)    # \1, \2 back-references, as in Oracle
zones["Zone"].str.count(r"[aeiou]")
zones["Zone"].str.split("/", n=1, expand=True)                     # split into two columns
```

> **Note:** If you pass `str.contains` a pattern with a *capturing* group `( )`, it warns. Use `(?: )`.
> Oracle's `'i'` match parameter corresponds to `case=False` (or `flags=re.IGNORECASE`).

### 9.8 Concatenation: `||` and CONCAT

```sql
SELECT borough || ' - ' || zone, 'Zone ' || locationid FROM zones;
```

```python
zones["Borough"] + " - " + zones["Zone"]                         # any NULL operand → NaN
zones["Borough"].str.cat(zones["Zone"], sep=" - ", na_rep="")    # Oracle-like: NULL treated as ''
"Zone " + zones["LocationID"].astype(str)                        # numbers must be cast explicitly
```

> **Note:** In Oracle, `'a' || NULL` is `'a'`. In pandas, `"a" + NaN` is NaN. Concatenating a string with an int
> column raises `TypeError` rather than converting implicitly.

---

## 10. Date functions

```python
pickup = trips["tpep_pickup_datetime"]     # used below
```

### 10.1 SYSDATE / SYSTIMESTAMP / TRUNC(SYSDATE)

```sql
SELECT SYSDATE, SYSTIMESTAMP, TRUNC(SYSDATE) FROM dual;
```

```python
pd.Timestamp.now()                  # local wall clock, tz-naive (SYSDATE is the DB server's clock)
pd.Timestamp.now(tz="UTC")          # tz-aware, closer to SYSTIMESTAMP
pd.Timestamp.today().normalize()    # TRUNC(SYSDATE): today at midnight
```

### 10.2 TO_DATE / TO_TIMESTAMP

```sql
SELECT TO_DATE('2024-01-15 08:30', 'YYYY-MM-DD HH24:MI') FROM dual;
SELECT TO_DATE(str_col, 'DD/MM/YYYY') FROM staging;
```

```python
pd.Timestamp("2024-01-15 08:30")
pd.to_datetime("2024-01-15 08:30", format="%Y-%m-%d %H:%M")
staging = pd.Series(["15/01/2024", "31/02/2024", None])
pd.to_datetime(staging, format="%d/%m/%Y", errors="coerce")    # invalid → NaT instead of ORA-01839
```

Format model mapping:

| Oracle | strftime | Oracle | strftime |
|---|---|---|---|
| `YYYY` | `%Y` | `HH24` | `%H` |
| `YY` | `%y` | `HH` / `HH12` | `%I` |
| `MM` | `%m` | `MI` | `%M` (not `%m`!) |
| `MON` | `%b` | `SS` | `%S` |
| `MONTH` | `%B` | `AM` / `PM` | `%p` |
| `DD` | `%d` | `FF6` | `%f` |
| `DY` | `%a` | `DDD` | `%j` |
| `DAY` | `%A` | `IW` | `%V` |

### 10.3 TO_CHAR(date)

```sql
SELECT TO_CHAR(tpep_pickup_datetime, 'YYYY-MM-DD HH24:MI'),
       TO_CHAR(tpep_pickup_datetime, 'Day'),
       TO_CHAR(tpep_pickup_datetime, 'Mon YYYY')
FROM   trips;
```

```python
pickup.dt.strftime("%Y-%m-%d %H:%M")
pickup.dt.day_name()            # 'Monday'
pickup.dt.strftime("%b %Y")     # 'Jan 2024'
```

### 10.4 TRUNC(date) and TRUNC(date, fmt)

```sql
SELECT TRUNC(tpep_pickup_datetime),          -- midnight
       TRUNC(tpep_pickup_datetime, 'MM'),    -- first of month
       TRUNC(tpep_pickup_datetime, 'YYYY'),  -- first of year
       TRUNC(tpep_pickup_datetime, 'HH24'),  -- start of hour
       TRUNC(tpep_pickup_datetime, 'IW')     -- Monday of ISO week
FROM   trips;
```

```python
pickup.dt.normalize()                          # or pickup.dt.floor("D")
pickup.dt.to_period("M").dt.to_timestamp()
pickup.dt.to_period("Y").dt.to_timestamp()
pickup.dt.floor("h")
pickup.dt.normalize() - pd.to_timedelta(pickup.dt.day_of_week, unit="D")
```

> **Note:** `floor()` works only for fixed frequencies (D, h, min, s). Months and years vary in length, so go
> through `to_period(...)`.

### 10.5 EXTRACT and friends

```sql
SELECT EXTRACT(YEAR FROM tpep_pickup_datetime), EXTRACT(MONTH FROM tpep_pickup_datetime),
       EXTRACT(DAY FROM tpep_pickup_datetime),
       EXTRACT(HOUR FROM CAST(tpep_pickup_datetime AS TIMESTAMP)),
       TO_CHAR(tpep_pickup_datetime, 'D'), TO_CHAR(tpep_pickup_datetime, 'IW'),
       TO_CHAR(tpep_pickup_datetime, 'Q'), TO_CHAR(tpep_pickup_datetime, 'DDD')
FROM   trips;
```

```python
pickup.dt.year, pickup.dt.month, pickup.dt.day
pickup.dt.hour, pickup.dt.minute, pickup.dt.second
pickup.dt.day_of_week             # Monday=0 … Sunday=6
pickup.dt.isocalendar().week      # ISO week number (IW)
pickup.dt.quarter, pickup.dt.day_of_year
```

> **Note:** Oracle's `TO_CHAR(d, 'D')` is 1-based and depends on the NLS territory (Sunday or Monday = 1).
> `day_of_week` is always Monday = 0. Oracle allows `EXTRACT(HOUR ...)` only on TIMESTAMP, not DATE. pandas
> has no such restriction.

### 10.6 ADD_MONTHS / LAST_DAY

```sql
SELECT ADD_MONTHS(tpep_pickup_datetime, 1), ADD_MONTHS(tpep_pickup_datetime, -3),
       LAST_DAY(tpep_pickup_datetime)
FROM   trips;
```

```python
pickup + pd.DateOffset(months=1)
pickup - pd.DateOffset(months=3)
pickup + pd.offsets.MonthEnd(0)         # LAST_DAY: rolls forward to month end, keeps the time of day
pickup.dt.days_in_month
```

> **Note:** Both clamp Jan 31 + 1 month to Feb 29. Oracle has an extra rule: if the input is the *last day* of
> its month, the result is the last day of the target month (Feb 29 + 1 → Mar 31). `DateOffset` gives Mar 29.

### 10.7 MONTHS_BETWEEN (helper)

pandas has no built-in. This helper follows Oracle's documented rule: the result is a whole number when both
dates share a day-of-month or are both month-ends, and otherwise the fraction is based on a 31-day month and
includes the time of day.

```python
def months_between(d1, d2):
    """Oracle MONTHS_BETWEEN(d1, d2) for two datetime Series."""
    months = (d1.dt.year - d2.dt.year) * 12 + (d1.dt.month - d2.dt.month)
    secs1 = (d1 - d1.dt.normalize()).dt.total_seconds()
    secs2 = (d2 - d2.dt.normalize()).dt.total_seconds()
    frac = ((d1.dt.day - d2.dt.day) + (secs1 - secs2) / 86400) / 31
    whole = (d1.dt.day == d2.dt.day) | (d1.dt.is_month_end & d2.dt.is_month_end)
    return months + frac.where(~whole, 0.0)

months_between(pd.Series(pd.to_datetime(["1995-02-02", "2024-02-29"])),
               pd.Series(pd.to_datetime(["1995-01-01", "2024-01-31"])))   # 1.032258, 1.0
```

### 10.8 Date arithmetic and differences

```sql
SELECT (tpep_dropoff_datetime - tpep_pickup_datetime) * 24 * 60 AS duration_min,  -- DATE - DATE = days
       tpep_dropoff_datetime - tpep_pickup_datetime            AS duration_days,
       TRUNC(tpep_dropoff_datetime) - TRUNC(tpep_pickup_datetime) AS calendar_days,
       tpep_pickup_datetime + 1                                AS plus_1_day,
       tpep_pickup_datetime + 30/1440                          AS plus_30_min,
       tpep_pickup_datetime + INTERVAL '2' HOUR                AS plus_2_hours
FROM   trips;
```

```python
dur = trips["tpep_dropoff_datetime"] - trips["tpep_pickup_datetime"]      # a Timedelta Series
dur.dt.total_seconds() / 60                                               # minutes
dur / pd.Timedelta(days=1)                                                # fractional days
(trips["tpep_dropoff_datetime"].dt.normalize() - pickup.dt.normalize()).dt.days
pickup + pd.Timedelta(days=1)
pickup + pd.Timedelta(minutes=30)
pickup + pd.Timedelta(hours=2)
```

> **Note:** Subtracting two datetimes gives a **Timedelta**, not a number, and `timestamp + 1` raises `TypeError`.
> Watch out for `dur.dt.seconds`: it is only the seconds *component* (0–86399) and ignores whole days. Use
> `dur.dt.total_seconds()`.

### 10.9 Date-range filters and time zones

```sql
SELECT * FROM trips
WHERE  tpep_pickup_datetime >= DATE '2024-01-02' AND tpep_pickup_datetime < DATE '2024-01-03';

SELECT FROM_TZ(CAST(tpep_pickup_datetime AS TIMESTAMP), 'America/New_York') AT TIME ZONE 'UTC' FROM trips;
```

```python
trips[(pickup >= "2024-01-02") & (pickup < "2024-01-03")]
trips.set_index("tpep_pickup_datetime").sort_index().loc["2024-01-02"]     # partial-string indexing: whole day

pickup.dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")
```

---

## 11. Numeric functions and casting

### 11.1 ROUND

```sql
SELECT ROUND(fare_amount, 1), ROUND(fare_amount), ROUND(fare_amount, -1), ROUND(2.5) FROM trips;  -- ROUND(2.5) = 3
```

```python
trips["fare_amount"].round(1)
trips["fare_amount"].round(-1)
pd.Series([0.5, 1.5, 2.5, -2.5]).round()       # 0, 2, 2, -2 : banker's rounding (half to even)

def oracle_round(s, decimals=0):
    """ROUND half away from zero, as Oracle does for NUMBER."""
    f = 10.0 ** decimals
    return np.sign(s) * np.floor(np.abs(s) * f + 0.5) / f

oracle_round(pd.Series([0.5, 1.5, 2.5, -2.5]))  # 1, 2, 3, -3
```

> **Note:** pandas and NumPy round halves **to even**, while Oracle rounds halves **away from zero**. Floats are
> also binary: `1.005` is stored as 1.00499…, so it rounds down in either scheme. Oracle `NUMBER` is decimal and
> doesn't have this problem. For exact money arithmetic, use `decimal.Decimal`, or store integer cents.

### 11.2 TRUNC / CEIL / FLOOR / ABS / SIGN / POWER / SQRT

```sql
SELECT TRUNC(fare_amount), TRUNC(fare_amount, 1), CEIL(fare_amount), FLOOR(fare_amount),
       ABS(fare_amount), SIGN(fare_amount), POWER(trip_distance, 2), SQRT(trip_distance)
FROM   trips;
```

```python
np.trunc(trips["fare_amount"])
np.trunc(trips["fare_amount"] * 10) / 10
np.ceil(trips["fare_amount"])
np.floor(trips["fare_amount"])
trips["fare_amount"].abs()
np.sign(trips["fare_amount"])
trips["trip_distance"] ** 2
np.sqrt(trips["trip_distance"])
```

### 11.3 MOD

```sql
SELECT MOD(locationid, 10), MOD(-7, 3) FROM zones;   -- MOD(-7, 3) = -1
```

```python
zones["LocationID"] % 10
np.fmod(-7, 3)                       # -1.0 : result takes the sign of the dividend, like Oracle MOD
-7 % 3                               # 2    : Python's % takes the sign of the divisor
np.fmod(trips["fare_amount"], 5)
```

### 11.4 CAST / TO_NUMBER / TO_CHAR(number)

```sql
SELECT TO_NUMBER('12.50'),
       CAST(passenger_count AS INTEGER),
       CAST(locationid AS VARCHAR2(10)),
       TO_CHAR(fare_amount, 'FM9,990.00')
FROM   trips;
```

```python
pd.to_numeric(pd.Series(["12.50", "abc", None]), errors="coerce")   # bad → NaN instead of ORA-01722
trips["passenger_count"].astype("Int64")      # nullable integer; plain astype(int) raises on NaN
zones["LocationID"].astype(str)
trips["fare_amount"].map("{:,.2f}".format)
trips["fare_amount"].round().astype("int64")  # round first: astype(int) truncates
```

> **Note:** `CAST(2.7 AS INTEGER)` is **3** in Oracle, which rounds. `astype(int)` gives **2**, because it truncates.
> pandas does no implicit conversion either: `'5' == 5` is False, and string arithmetic raises.

---

## 12. Analytic / window functions

The basic translation: **PARTITION BY → `groupby`**, **ORDER BY → `sort_values` first**, and an aggregate
**OVER → `transform`**, which returns one value per input row instead of one per group.

> **Index alignment helps here.** You can compute on a sorted copy and assign back. pandas aligns on the index
> labels, so the original row order stays the same: `trips["rn"] = trips.sort_values(...).groupby(...).cumcount() + 1`.
> This needs a unique index.

### 12.1 ROW_NUMBER

```sql
SELECT t.*, ROW_NUMBER() OVER (PARTITION BY pulocationid ORDER BY tpep_pickup_datetime) AS rn
FROM   trips t;
```

```python
trips["rn"] = (trips.sort_values(["PULocationID", "tpep_pickup_datetime"])
                    .groupby("PULocationID").cumcount() + 1)

# alternative without sorting: rank(method="first") breaks ties by current row order
trips["rn2"] = (trips.groupby("PULocationID")["tpep_pickup_datetime"]
                     .rank(method="first").astype("int64"))
```

### 12.2 RANK / DENSE_RANK / PERCENT_RANK / CUME_DIST

```sql
SELECT t.*,
       RANK()       OVER (PARTITION BY pulocationid ORDER BY fare_amount DESC) AS rnk,
       DENSE_RANK() OVER (PARTITION BY pulocationid ORDER BY fare_amount DESC) AS drnk,
       RANK()       OVER (ORDER BY fare_amount DESC)                           AS overall_rnk,
       CUME_DIST()  OVER (ORDER BY fare_amount)                                AS cume,
       PERCENT_RANK() OVER (ORDER BY fare_amount)                              AS pct_rank
FROM   trips t;
```

```python
g = trips.groupby("PULocationID")["fare_amount"]
trips["rnk"] = g.rank(method="min", ascending=False).astype("Int64")
trips["drnk"] = g.rank(method="dense", ascending=False).astype("Int64")
trips["overall_rnk"] = trips["fare_amount"].rank(method="min", ascending=False)
trips["cume"] = trips["fare_amount"].rank(method="max", pct=True)
n = trips["fare_amount"].notna().sum()
trips["pct_rank"] = (trips["fare_amount"].rank(method="min") - 1) / (n - 1)
```

> **Note:** `rank()` returns floats. NULLs get a NaN rank by default, whereas Oracle ranks them (last for ASC,
> first for DESC). Pass `na_option="bottom"` or `"top"` to rank them.

### 12.3 LAG / LEAD

```sql
SELECT t.*,
       LAG(tpep_dropoff_datetime) OVER (PARTITION BY vendorid ORDER BY tpep_pickup_datetime) AS prev_dropoff,
       LEAD(fare_amount, 1, 0)    OVER (PARTITION BY vendorid ORDER BY tpep_pickup_datetime) AS next_fare
FROM   trips t;
```

```python
t = trips.sort_values(["VendorID", "tpep_pickup_datetime"])
g = t.groupby("VendorID")
t["prev_dropoff"] = g["tpep_dropoff_datetime"].shift(1)
t["next_fare"] = g["fare_amount"].shift(-1, fill_value=0)      # LEAD(x, 1, 0)
t["gap_min"] = (t["tpep_pickup_datetime"] - t["prev_dropoff"]).dt.total_seconds() / 60
```

### 12.4 Aggregates OVER (PARTITION BY ...)

```sql
SELECT t.*,
       COUNT(*)          OVER (PARTITION BY pulocationid) AS zone_trips,
       SUM(total_amount) OVER (PARTITION BY pulocationid) AS zone_revenue,
       AVG(fare_amount)  OVER (PARTITION BY pulocationid) AS zone_avg_fare,
       SUM(total_amount) OVER ()                          AS grand_total
FROM   trips t;
```

```python
g = trips.groupby("PULocationID")
trips["zone_trips"] = g["fare_amount"].transform("size")
trips["zone_revenue"] = g["total_amount"].transform("sum")
trips["zone_avg_fare"] = g["fare_amount"].transform("mean")
trips["grand_total"] = trips["total_amount"].sum()            # a scalar broadcasts to every row
```

### 12.5 Running totals

```sql
SELECT t.*,
       SUM(total_amount) OVER (PARTITION BY vendorid ORDER BY tpep_pickup_datetime
                               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_rev
FROM   trips t;
```

```python
t = trips.sort_values(["VendorID", "tpep_pickup_datetime"])
t["running_rev"] = t.groupby("VendorID")["total_amount"].cumsum()

# Oracle's DEFAULT frame with ORDER BY is RANGE, so rows tied on the ORDER BY value share one total:
t["running_rev_range"] = t.groupby(["VendorID", "tpep_pickup_datetime"])["running_rev"].transform("last")
```

> **Note:** `cumsum()` has ROWS semantics. If you write `SUM(x) OVER (ORDER BY d)` without a frame clause,
> Oracle uses RANGE, which treats ties as peers. That's why the second line exists. A NaN input gives NaN in
> that row only. The running total carries on past it.

### 12.6 Moving windows (ROWS BETWEEN / RANGE BETWEEN)

```sql
SELECT t.*,
       AVG(fare_amount) OVER (PARTITION BY vendorid ORDER BY tpep_pickup_datetime
                              ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)          AS ma3,
       AVG(fare_amount) OVER (PARTITION BY vendorid ORDER BY tpep_pickup_datetime
                              ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING)          AS centered3,
       SUM(total_amount) OVER (PARTITION BY vendorid ORDER BY tpep_pickup_datetime
                              RANGE BETWEEN INTERVAL '1' HOUR PRECEDING AND CURRENT ROW) AS rev_last_hour
FROM   trips t;
```

```python
t = trips.sort_values(["VendorID", "tpep_pickup_datetime"])
g = t.groupby("VendorID")["fare_amount"]
t["ma3"] = g.transform(lambda s: s.rolling(3, min_periods=1).mean())
t["centered3"] = g.transform(lambda s: s.rolling(3, center=True, min_periods=1).mean())

# time-based (RANGE) window: needs a datetime index, sorted within each group
ti = t.set_index("tpep_pickup_datetime")
t["rev_last_hour"] = (ti.groupby("VendorID")["total_amount"]
                        .transform(lambda s: s.rolling("1h", closed="both").sum())
                        .to_numpy())
# RANGE treats rows with the same timestamp as peers: give every peer the last (complete) value
t["rev_last_hour"] = t.groupby(["VendorID", "tpep_pickup_datetime"])["rev_last_hour"].transform("last")
```

> **Note:** `min_periods=1` reproduces Oracle's partial windows at the start of each partition. Without it you
> get NaN until the window is full. Oracle's `INTERVAL '1' HOUR PRECEDING` *includes* the row exactly one
> hour back, so pass `closed="both"`. The pandas default (`"right"`) excludes it. A pandas time-based `rolling`
> stops at the current *row*, while Oracle's RANGE also includes later rows that share the same timestamp. The
> last line fixes that.

### 12.7 RATIO_TO_REPORT

```sql
SELECT t.*, RATIO_TO_REPORT(total_amount) OVER (PARTITION BY pulocationid) AS share_of_zone
FROM   trips t;
```

```python
trips["share_of_zone"] = trips["total_amount"] / trips.groupby("PULocationID")["total_amount"].transform("sum")

# on an aggregated result: each zone's share of total revenue
rev = trips.groupby("PULocationID")["total_amount"].sum()
rev / rev.sum()
```

### 12.8 FIRST_VALUE / LAST_VALUE

```sql
SELECT t.*,
       FIRST_VALUE(fare_amount) OVER (PARTITION BY pulocationid ORDER BY tpep_pickup_datetime) AS first_fare,
       LAST_VALUE(fare_amount)  OVER (PARTITION BY pulocationid ORDER BY tpep_pickup_datetime
                    ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)               AS last_fare,
       FIRST_VALUE(passenger_count IGNORE NULLS) OVER (PARTITION BY pulocationid
                                                       ORDER BY tpep_pickup_datetime)       AS first_known_pax
FROM   trips t;
```

```python
t = trips.sort_values(["PULocationID", "tpep_pickup_datetime"])
g = t.groupby("PULocationID")
t["first_fare"] = g["fare_amount"].transform("first", skipna=False)          # respects NULLs (Oracle default)
t["last_fare"] = g["fare_amount"].transform("last", skipna=False)
t["first_known_pax"] = g["passenger_count"].transform("first")              # skipna=True = IGNORE NULLS
```

> **Note:** pandas `first`/`last` skip NaN **by default**, which is Oracle's `IGNORE NULLS`. Pass `skipna=False`
> for the default Oracle behaviour. **LAST_VALUE trap:** with only `ORDER BY`, Oracle's frame stops at the
> current row, so `LAST_VALUE` returns the current row's value. `transform("last")` always looks at the whole
> partition, which is what people usually want.

Related: Oracle's `MAX(x) KEEP (DENSE_RANK FIRST ORDER BY y DESC)`, i.e. "the row with the max y per group":

```sql
SELECT pulocationid,
       MAX(tpep_pickup_datetime) KEEP (DENSE_RANK FIRST ORDER BY fare_amount DESC) AS when_max_fare
FROM   trips GROUP BY pulocationid;
```

```python
trips.loc[trips.groupby("PULocationID")["fare_amount"].idxmax(),
          ["PULocationID", "tpep_pickup_datetime", "fare_amount"]]
```

> **Note:** `idxmax` raises if a group contains only NaN. Run `dropna(subset=[...])` first.

### 12.9 NTILE

```sql
SELECT t.*, NTILE(4) OVER (PARTITION BY pulocationid ORDER BY fare_amount DESC) AS fare_quartile
FROM   trips t;
```

```python
def ntile(s, n):
    """Oracle NTILE(n) over rows already in order: bucket sizes differ by at most 1, larger buckets first."""
    rn = np.arange(len(s))
    q, r = divmod(len(s), n)
    big = r * (q + 1)                                  # rows that fall into the larger buckets
    bucket = np.where(rn < big, rn // (q + 1), r + (rn - big) // max(q, 1))
    return pd.Series(bucket + 1, index=s.index)

t = trips.sort_values(["PULocationID", "fare_amount"], ascending=[True, False])
t["fare_quartile"] = t.groupby("PULocationID")["fare_amount"].transform(lambda s: ntile(s, 4))

# no partition, value-based quartiles (close to NTILE but not identical):
pd.qcut(trips["fare_amount"].rank(method="first"), 4, labels=False) + 1
```

---

## 13. Subqueries and CTEs

### 13.1 Scalar subqueries

```sql
SELECT * FROM trips WHERE fare_amount > (SELECT AVG(fare_amount) FROM trips);

SELECT t.*, (SELECT z.zone FROM zones z WHERE z.locationid = t.pulocationid) AS pickup_zone
FROM   trips t;
```

```python
trips[trips["fare_amount"] > trips["fare_amount"].mean()]

trips.assign(pickup_zone=trips["PULocationID"].map(zones.set_index("LocationID")["Zone"]))
```

> **Note:** `map()` against a Series whose index has duplicate keys raises an error, which is pandas' version of
> ORA-01427 (single-row subquery returns more than one row). Keys that don't match give NaN, just as a scalar
> subquery returns NULL.

### 13.2 IN / NOT IN (subquery) and the NULL trap

```sql
SELECT * FROM trips
WHERE  pulocationid IN (SELECT locationid FROM zones WHERE borough = 'Manhattan');

SELECT * FROM zones
WHERE  locationid NOT IN (SELECT pulocationid FROM trips);
-- TRAP: if the subquery returns even one NULL, NOT IN returns NO rows at all
```

```python
manhattan_ids = zones.loc[zones["Borough"] == "Manhattan", "LocationID"]
trips[trips["PULocationID"].isin(manhattan_ids)]

zones[~zones["LocationID"].isin(trips["PULocationID"])]

ids_with_null = pd.Series([1.0, 2.0, np.nan])
zones[~zones["LocationID"].isin(ids_with_null)]     # still returns rows; Oracle NOT IN would return none
```

> **Note:** `~isin` behaves like `NOT EXISTS`, not like `NOT IN`, so a NULL in the list doesn't wipe out the
> result. In most cases that's what you wanted anyway. But a pandas port of a query that "returned nothing" in
> Oracle may suddenly return rows.

### 13.3 EXISTS / NOT EXISTS (semi- and anti-joins)

```sql
SELECT * FROM zones z WHERE     EXISTS (SELECT 1 FROM trips t WHERE t.pulocationid = z.locationid);
SELECT * FROM zones z WHERE NOT EXISTS (SELECT 1 FROM trips t WHERE t.pulocationid = z.locationid);
```

```python
zones[zones["LocationID"].isin(trips["PULocationID"])]      # semi-join
zones[~zones["LocationID"].isin(trips["PULocationID"])]     # anti-join
```

Multi-column correlation:

```sql
SELECT * FROM trips t
WHERE  EXISTS (SELECT 1 FROM trips c
               WHERE c.payment_type = 2 AND c.vendorid = t.vendorid AND c.pulocationid = t.pulocationid);
```

```python
cash_pairs = trips.loc[trips["payment_type"] == 2, ["VendorID", "PULocationID"]].drop_duplicates()

# Option A: MultiIndex.isin keeps the original index
keys = pd.MultiIndex.from_frame(trips[["VendorID", "PULocationID"]])
trips[keys.isin(pd.MultiIndex.from_frame(cash_pairs))]       # EXISTS
trips[~keys.isin(pd.MultiIndex.from_frame(cash_pairs))]      # NOT EXISTS

# Option B: merge with indicator (deduplicate the right side or rows multiply!)
m = trips.merge(cash_pairs, on=["VendorID", "PULocationID"], how="left", indicator=True)
m[m["_merge"] == "both"].drop(columns="_merge")
```

### 13.4 Correlated subqueries → `groupby().transform()`

```sql
-- trips with a fare above their pickup zone's average
SELECT * FROM trips t
WHERE  fare_amount > (SELECT AVG(fare_amount) FROM trips t2 WHERE t2.pulocationid = t.pulocationid);

-- latest trip per vendor
SELECT * FROM trips t
WHERE  tpep_pickup_datetime = (SELECT MAX(tpep_pickup_datetime) FROM trips t2 WHERE t2.vendorid = t.vendorid);
```

```python
zone_avg = trips.groupby("PULocationID")["fare_amount"].transform("mean")
trips[trips["fare_amount"] > zone_avg]

latest = trips.groupby("VendorID")["tpep_pickup_datetime"].transform("max")
trips[trips["tpep_pickup_datetime"] == latest]
```

### 13.5 WITH (CTEs) → intermediate variables or method chaining

```sql
WITH zone_stats AS (
       SELECT pulocationid, COUNT(*) AS n, AVG(total_amount) AS avg_total
       FROM   trips GROUP BY pulocationid),
     busy AS (
       SELECT * FROM zone_stats WHERE n >= 3)
SELECT b.*, z.borough, z.zone
FROM   busy b JOIN zones z ON z.locationid = b.pulocationid
ORDER  BY avg_total DESC;
```

```python
# style 1: one variable per CTE (easy to inspect while learning)
zone_stats = (trips.groupby("PULocationID", as_index=False)
                   .agg(n=("fare_amount", "size"), avg_total=("total_amount", "mean")))
busy = zone_stats[zone_stats["n"] >= 3]
result = (busy.merge(zones, left_on="PULocationID", right_on="LocationID")
              .sort_values("avg_total", ascending=False))

# style 2: one chain (reads top-to-bottom like the SQL)
result = (trips
    .groupby("PULocationID", as_index=False)
    .agg(n=("fare_amount", "size"), avg_total=("total_amount", "mean"))
    .loc[lambda d: d["n"] >= 3]                       # filter on a column created in the chain
    .merge(zones, left_on="PULocationID", right_on="LocationID")
    .sort_values("avg_total", ascending=False))
```

> **Note:** `.loc[lambda d: ...]`, `.assign(col=lambda d: ...)` and `.pipe(func)` let a chain refer to the
> intermediate result, much as a later CTE refers to an earlier one. Recursive CTEs and `CONNECT BY` have no
> clean pandas equivalent. Write a loop of repeated merges, or use a graph library such as networkx.

---

## 14. PIVOT / UNPIVOT

### 14.1 PIVOT → `pivot_table`

```sql
SELECT *
FROM  (SELECT vendorid, payment_type, total_amount FROM trips)
PIVOT (SUM(total_amount) FOR payment_type IN (1 AS card, 2 AS cash, 3 AS no_charge, 4 AS dispute));
```

```python
pv = (trips
    .pivot_table(index="VendorID", columns="payment_type", values="total_amount", aggfunc="sum")
    .reindex(columns=[1, 2, 3, 4])                                    # fixed IN-list, in this order
    .rename(columns={1: "card", 2: "cash", 3: "no_charge", 4: "dispute"})
    .rename_axis(columns=None)
    .reset_index())
```

Multiple aggregates, counts, and no-aggregation pivots:

```python
pv2 = trips.pivot_table(index="VendorID", columns="payment_type", values="total_amount",
                        aggfunc=["sum", "count"])
pv2.columns = [f"{agg}_{pt}" for agg, pt in pv2.columns]      # flatten the MultiIndex columns

pd.crosstab(trips["VendorID"], trips["payment_type"])          # COUNT(*) pivot
```

> **Note:** SQL PIVOT needs a fixed IN-list. `pivot_table` finds the column values from the data. Combinations
> with no data come out NaN (Oracle returns NULL), unless you pass `fill_value=0`. Like groupby, `pivot_table`
> drops rows whose index/column key is NULL. `df.pivot(...)` (no aggregation) raises on duplicate entries.

### 14.2 UNPIVOT → `melt`

```sql
SELECT trip_id, vendorid, component, amount
FROM   trips_with_id
UNPIVOT (amount FOR component IN (fare_amount AS 'fare', tip_amount AS 'tip', tolls_amount AS 'tolls'));
```

```python
long = (trips
    .reset_index(names="trip_id")
    .melt(id_vars=["trip_id", "VendorID"],
          value_vars=["fare_amount", "tip_amount", "tolls_amount"],
          var_name="component", value_name="amount")
    .replace({"component": {"fare_amount": "fare", "tip_amount": "tip", "tolls_amount": "tolls"}})
    .dropna(subset=["amount"]))            # UNPIVOT defaults to EXCLUDE NULLS; melt keeps them

# and back again (PIVOT without aggregation)
long.pivot(index="trip_id", columns="component", values="amount")
```

---

## 15. DML: INSERT, UPDATE, DELETE, MERGE

DataFrames live in memory. There is no transaction, `COMMIT` or `ROLLBACK`, and nothing changes on disk until you
write the data out (`to_csv`, `to_parquet`, `to_sql`). To "roll back", keep the old variable.

### 15.1 INSERT

```sql
INSERT INTO zones (locationid, borough, zone, service_zone)
VALUES (266, 'Queens', 'New Zone', 'Boro Zone');

INSERT INTO trips_archive SELECT * FROM trips WHERE fare_amount < 0;
```

```python
new_row = pd.DataFrame([{"LocationID": 266, "Borough": "Queens", "Zone": "New Zone",
                         "service_zone": "Boro Zone"}])
zones = pd.concat([zones, new_row], ignore_index=True)

trips_archive = trips.iloc[0:0]                     # empty table with the same columns and dtypes
trips_archive = pd.concat([trips_archive, trips[trips["fare_amount"] < 0]], ignore_index=True)
```

> **Note:** `DataFrame.append` was removed in pandas 2.0. Inserting rows one at a time in a loop is slow, so
> collect them in a Python list and build one DataFrame at the end, then `concat` once.

### 15.2 UPDATE

```sql
UPDATE trips SET passenger_count = 1 WHERE passenger_count IS NULL;
UPDATE trips SET fare_amount = fare_amount * 1.1;
UPDATE trips SET tip_amount = 0, total_amount = total_amount - tip_amount WHERE payment_type = 2;
```

```python
trips.loc[trips["passenger_count"].isna(), "passenger_count"] = 1
trips["fare_amount"] = trips["fare_amount"] * 1.1

mask = trips["payment_type"] == 2
trips.loc[mask, "total_amount"] = trips.loc[mask, "total_amount"] - trips.loc[mask, "tip_amount"]
trips.loc[mask, "tip_amount"] = 0            # order matters: this must come after the line above

# WRONG (chained assignment): under Copy-on-Write this never modifies trips (pandas 3 warns)
# trips[trips["payment_type"] == 2]["tip_amount"] = 0
```

> **Note:** In Oracle, every expression in `SET a = ..., b = ...` sees the *pre-update* values. pandas statements
> run one after another, so compute the dependent column first. Always write `df.loc[row_mask, col] = value`.
> pandas 3 also refuses to put an incompatible value into a column (for example `1.5` into an int64 column raises
> `TypeError`), so cast the column first with `astype`.

UPDATE from another table (correlated UPDATE):

```sql
UPDATE trips t SET pu_borough = (SELECT z.borough FROM zones z WHERE z.locationid = t.pulocationid);
```

```python
trips["pu_borough"] = trips["PULocationID"].map(zones.set_index("LocationID")["Borough"])
```

### 15.3 DELETE / TRUNCATE

```sql
DELETE FROM trips WHERE fare_amount < 0;
DELETE FROM trips WHERE passenger_count IS NULL;
TRUNCATE TABLE trips;
```

```python
trips = trips[~(trips["fare_amount"] < 0)]     # keep the complement; NULL fares survive, as in SQL
trips = trips.dropna(subset=["passenger_count"])
trips = trips.iloc[0:0]                         # TRUNCATE: no rows, columns and dtypes kept
```

> **Note:** `DELETE WHERE fare_amount < 0` keeps rows whose fare is NULL. `trips[trips["fare_amount"] >= 0]`
> looks equivalent but **also drops the NULL rows**. `~(cond)` is the faithful translation.

Delete duplicates (the classic `ROWID` trick):

```sql
DELETE FROM trips
WHERE  ROWID NOT IN (SELECT MIN(ROWID) FROM trips
                     GROUP BY vendorid, tpep_pickup_datetime, pulocationid);
```

```python
trips = trips.drop_duplicates(subset=["VendorID", "tpep_pickup_datetime", "PULocationID"], keep="first")
```

### 15.4 MERGE (upsert)

```sql
MERGE INTO zones z
USING zone_updates u ON (z.locationid = u.locationid)
WHEN MATCHED THEN UPDATE SET z.borough = u.borough, z.zone = u.zone, z.service_zone = u.service_zone
WHEN NOT MATCHED THEN INSERT (locationid, borough, zone, service_zone)
                      VALUES (u.locationid, u.borough, u.zone, u.service_zone);
```

```python
zone_updates = pd.DataFrame({
    "LocationID": [1, 266],
    "Borough": ["EWR", "Queens"],
    "Zone": ["Newark Liberty Intl Airport", "New Zone"],
    "service_zone": ["EWR", "Boro Zone"],
})

# Option 1: whole-row upsert, source rows win
merged_1 = (pd.concat([zones, zone_updates])
              .drop_duplicates(subset="LocationID", keep="last")
              .sort_values("LocationID", ignore_index=True))

# Option 2: combine_first, where source values win but NULLs in the source do NOT overwrite
merged_2 = (zone_updates.set_index("LocationID")
              .combine_first(zones.set_index("LocationID"))
              .reset_index()[zones.columns])

# Option 3: WHEN MATCHED THEN UPDATE only (no inserts), in place on an indexed copy
zi = zones.set_index("LocationID")
zi.update(zone_updates.set_index("LocationID")[["Zone"]])     # NaN in source is ignored
merged_3 = zi.reset_index()

# Option 4: explicit and faithful (source NULLs DO overwrite, like Oracle's SET col = NULL)
m = zones.merge(zone_updates, on="LocationID", how="outer", suffixes=("", "_new"), indicator=True)
from_source = m["_merge"] != "left_only"
for col in ["Borough", "Zone", "service_zone"]:
    m[col] = m[col + "_new"].where(from_source, m[col])
merged_4 = m[zones.columns]
```

> **Note:** `update()` ignores rows that exist only in the source. If you need it, add the "not matched → insert"
> step with `concat`. Oracle's `WHEN MATCHED ... DELETE WHERE ...` corresponds to a filter on `m` above.

---

## 16. DDL-ish and I/O

### 16.1 CREATE TABLE AS SELECT

```sql
CREATE TABLE manhattan_trips AS
SELECT * FROM trips WHERE pulocationid IN (SELECT locationid FROM zones WHERE borough = 'Manhattan');

CREATE TABLE trips_empty AS SELECT * FROM trips WHERE 1 = 0;
```

```python
manhattan_ids = zones.loc[zones["Borough"] == "Manhattan", "LocationID"]
manhattan_trips = trips[trips["PULocationID"].isin(manhattan_ids)]
trips_empty = trips.iloc[0:0]
```

> **Note:** Under Copy-on-Write (pandas 3) a filtered result behaves as an independent table. You don't need
> `.copy()` and you won't see `SettingWithCopyWarning`. Modifying `manhattan_trips` never changes `trips`.

### 16.2 DESC / data dictionary

```sql
DESC trips
SELECT column_name, data_type, nullable FROM user_tab_columns WHERE table_name = 'TRIPS';
SELECT COUNT(*) FROM trips;
```

```python
trips.info()                       # columns, non-null counts, dtypes, memory
trips.dtypes
trips.shape                        # (rows, columns)
trips.columns.tolist()
trips.isna().sum()                 # NULLs per column
trips.describe()                   # min/max/mean/quantiles of numeric columns
trips.memory_usage(deep=True)
```

Rough type mapping:

| Oracle | pandas dtype |
|---|---|
| `NUMBER(p,0)` / `INTEGER` | `int64` (no NULLs) / `Int64` (nullable) |
| `NUMBER`, `NUMBER(p,s)`, `BINARY_DOUBLE` | `float64` (or `object` of `Decimal` for exact money) |
| `VARCHAR2`, `CHAR`, `CLOB` | `str` (pandas 3 default string dtype) |
| `DATE`, `TIMESTAMP` | `datetime64[us]` / `datetime64[ns]` |
| `TIMESTAMP WITH TIME ZONE` | `datetime64[ns, tz]` |
| `INTERVAL DAY TO SECOND` | `timedelta64` |
| `CHAR(1)` Y/N flag | `bool` / `boolean`, or `category` |

### 16.3 ALTER TABLE equivalents and constraints

```sql
ALTER TABLE trips ADD (note VARCHAR2(100));
ALTER TABLE trips DROP COLUMN store_and_fwd_flag;
ALTER TABLE trips RENAME COLUMN airport_fee TO airport_fee_usd;
ALTER TABLE trips MODIFY (vendorid NUMBER(3));
```

```python
trips["note"] = pd.Series(pd.NA, index=trips.index, dtype="str")
trips = trips.drop(columns=["store_and_fwd_flag"])
trips = trips.rename(columns={"Airport_fee": "airport_fee_usd"})
trips["VendorID"] = trips["VendorID"].astype("int16")

# no constraints in pandas: check them yourself
assert zones["LocationID"].is_unique                     # PRIMARY KEY / UNIQUE
assert zones["LocationID"].notna().all()                 # NOT NULL
(~trips["PULocationID"].isin(zones["LocationID"])).sum()   # FOREIGN KEY: number of orphan rows (want 0)
```

### 16.4 Reading and writing files

```python
zones = pd.read_csv("data/taxi_zone_lookup.csv", dtype={"LocationID": "int32"})
zones_raw = pd.read_csv("data/taxi_zone_lookup.csv", keep_default_na=False, na_values=[""])  # keep 'N/A' text
zones.to_csv("out/zones_clean.csv", index=False)       # index=False: don't write the row labels
```

```python
# Parquet needs pyarrow (or fastparquet) installed
trips = pd.read_parquet("data/yellow_tripdata_2024-01.parquet",
                        columns=["tpep_pickup_datetime", "PULocationID", "total_amount"])   # column pruning
trips.to_parquet("out/trips.parquet", index=False)
```

### 16.5 Reading from / writing to Oracle (oracledb + SQLAlchemy)

```python
# pip install oracledb sqlalchemy      (thin mode: no Oracle Client install needed)
from sqlalchemy import create_engine, text

engine = create_engine("oracle+oracledb://scott:tiger@dbhost:1521/?service_name=ORCLPDB1")

df = pd.read_sql(text("SELECT * FROM trips WHERE pulocationid = :pu"), engine, params={"pu": 132})

for chunk in pd.read_sql(text("SELECT * FROM trips"), engine, chunksize=100_000):   # stream big tables
    ...

df.to_sql("trips_stage", engine, if_exists="append", index=False, chunksize=10_000)
```

> **Note:** Push filters and aggregations into the SQL where you can. The database is usually faster than pulling
> every row into memory. The SQLAlchemy Oracle dialect returns case-insensitive (unquoted) column names in
> **lowercase**: `PULOCATIONID` becomes `pulocationid`. Use bind variables (`:name`) rather than f-strings.

---

## 17. Gotchas for SQL people

| # | Topic | Oracle | pandas | What to do |
|---|---|---|---|---|
| 1 | `<>` / `NOT` with NULL | `x <> 1` is UNKNOWN for NULL, so the row is dropped | `x != 1` and `~(x == 1)` are **True** for NaN | add `& x.notna()` |
| 2 | NULL = NULL in joins | never matches | `merge` **matches NaN to NaN** | drop or fill NULL keys first |
| 3 | NULL group keys | form their own group | **dropped** by `groupby`/`pivot_table` | `groupby(..., dropna=False)` |
| 4 | SUM of nothing | NULL | **0** | `.sum(min_count=1)` |
| 5 | COUNT | `COUNT(*)` vs `COUNT(col)` | `size`/`len` vs `count()` | pick deliberately |
| 6 | Introducing NULLs | type unchanged | int columns become **float64** (left join, `shift`, `where`, `reindex`) | `astype("Int64")` |
| 7 | Join default | you write the join type | `merge` = **inner**; `join` = **left** | always pass `how=` |
| 8 | Duplicate keys | rows multiply | rows multiply, silently | `validate="many_to_one"` |
| 9 | DESC sort NULLs | NULLS FIRST by default | `na_position="last"` regardless of direction | set `na_position` |
| 10 | Positions | `SUBSTR`/`INSTR`/`ROWNUM` are 1-based | `iloc`, `.str[...]`, `find` are **0-based**, slices exclude the end | subtract 1 / add 1 |
| 11 | `loc` slicing | n/a | `.loc["a":"c"]` **includes** `"c"` (label-based) | know which one you're using |
| 12 | Identifier case | unquoted names fold to uppercase | column names are **case-sensitive** | match exactly; `str.lower()` names if needed |
| 13 | String compare case | case-sensitive (binary NLS_SORT) | case-sensitive | `.str.lower()` both sides, or `case=False` |
| 14 | Empty string | `''` **is** NULL | `""` is a value, not NA | `.replace("", np.nan)` if you want Oracle behaviour |
| 15 | `\|\|` with NULL | NULL ignored | `+` gives NaN | `str.cat(..., na_rep="")` |
| 16 | ROUND | half away from zero | half **to even** | `oracle_round` helper / `Decimal` |
| 17 | MOD negative | sign of dividend | `%` uses sign of divisor | `np.fmod` |
| 18 | CAST to integer | rounds | `astype(int)` truncates | `.round().astype(...)` |
| 19 | Implicit conversion | `'5' = 5` works | no implicit conversion; mismatched keys never match | cast explicitly |
| 20 | UNION columns | by position | `concat` aligns **by name** | rename first |
| 21 | NOT IN with NULL in list | returns no rows | `~isin` ignores that (behaves like NOT EXISTS) | be aware when porting |
| 22 | Window default frame | `ORDER BY` alone means RANGE to current row (ties share; LAST_VALUE = current row) | `cumsum` = ROWS; `transform("last")` = whole partition | see 12.5 / 12.8 |
| 23 | Row order | undefined without ORDER BY | defined (index order); `groupby` sorts keys | sort explicitly anyway |
| 24 | Assignment | `UPDATE` by predicate | `df["c"] = series` aligns **by index label**, not position; mismatches become NaN | reset/align indexes, or `.to_numpy()` |
| 25 | Chained assignment | n/a | `df[mask]["c"] = v` modifies nothing under Copy-on-Write | `df.loc[mask, "c"] = v` |
| 26 | Logical operators | `AND OR NOT` | `& \| ~` with parentheses; `and/or` raise | wrap each comparison in `( )` |
| 27 | Time buckets | `GROUP BY TRUNC(d,'HH24')` only returns hours that have data | `resample`/`Grouper` also return **empty** buckets (0 / NaN) | filter them out, or use `groupby(dt.floor("h"))` |
| 28 | Date math | `date + 1` = next day; `d2 - d1` = number of days | `+ 1` raises; difference is a **Timedelta**; `.dt.seconds` ≠ total | `pd.Timedelta(days=1)`, `.dt.total_seconds()` |
| 29 | CSV NULL markers | `'N/A'` is a string | `read_csv` turns `N/A`, `NA`, `""` into NaN | `keep_default_na=False` |
| 30 | Statements modify tables | `UPDATE`/`DELETE` change the table | most methods return a **new** object | reassign: `trips = trips.dropna(...)` |
