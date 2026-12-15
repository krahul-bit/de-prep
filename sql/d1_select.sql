#1757
select product_id from products where low_fats='Y' and recyclable='Y'
#584 
select name from Customer where nvl(referee_id,0)<>2
#594
select name,population,area from World 
where area>=3000000 or population>=25000000
#1148
select distinct author_id as id from Views 
where author_id=viewer_id order by author_id
#1683
select tweet_id from Tweets where LENGTH(content)>15;
