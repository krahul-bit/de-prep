-- Day 1: LeetCode SQL 50, Select

-- 1757 Recyclable and Low Fat Products
-- Trick: none, just two conditions joined with AND.
select product_id from products where low_fats='Y' and recyclable='Y';

-- 584 Find Customer Referee
-- Trick: NULL <> 2 is unknown, not true, so rows with no referee vanish unless NULL is handled.
-- COALESCE works everywhere (NVL is Oracle-only). Also fine: referee_id <> 2 or referee_id is null
select name from Customer where coalesce(referee_id,0)<>2;

-- 595 Big Countries
-- Trick: OR between the two size tests (a UNION of two selects also works).
select name,population,area from World
where area>=3000000 or population>=25000000;

-- 1148 Article Views I
-- Trick: own article means author_id = viewer_id. DISTINCT drops repeats, alias to id, then sort.
select distinct author_id as id from Views
where author_id=viewer_id order by author_id;

-- 1683 Invalid Tweets
-- Trick: LENGTH counts characters in Oracle/Postgres. In MySQL use CHAR_LENGTH (LENGTH counts bytes).
select tweet_id from Tweets where LENGTH(content)>15;
