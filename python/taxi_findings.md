# NYC Yellow Taxi — January 2024 findings

- **Cleaning:** 2,964,624 raw trips → 2,859,022 after filters (96.4% kept). Removed: 60,371 zero/negative distance, 34,539 zero/negative fare, 112 dropoff ≤ pickup, 10,580 outside 1–180 min (raw max was 9,455 min ≈ 6.6 days).
- **Typical trip:** median 1.7 miles, 11.8 minutes, $12.80 fare.
- **Peak demand is the evening rush:** 6 PM is the busiest hour (205,653 trips), followed by 5 PM and 4 PM; 4–5 AM is the quietest (~15–17k trips).
- **Early-morning trips cost the most:** average fare peaks at 5 AM ($27.46) versus $16.98 at 6 PM, likely because more early trips are long airport runs.
- **Busiest pickup zones:** Upper East Side South (139,825), Midtown Center (139,824), JFK Airport (136,986), Upper East Side North, Midtown East.
- **Top routes are short Upper East Side hops:** UES South → UES North (21,615) and the reverse (19,176) lead; four of the top five pairs start and end on the Upper East Side.
- **Payment:** 80.2% credit card, 14.7% cash. Code 0 (4.0%, 140,162 trips) has `passenger_count` missing in 100% of rows, so it looks like incomplete records rather than real Flex Fare trips.
- **Data quality caveat:** 17 cleaned trips have pickup dates outside January 2024 (earliest is 2002-12-31), so a date-range filter should be added.
