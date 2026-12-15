newlist = [x*x for x in range(1, 21) if x % 2 == 0]
print(newlist)

tools = ["spark", "kafka", "airflow", "dbt"]
lengths_dict = {tool: len(tool) for tool in tools}
print(lengths_dict)

batches = [[1, 2], [3, 4], [5]]
flat = [item for batch in batches for item in batch]
print(flat)

rows = [{"id": 1, "status": "ok"}, {"id": 2, "status": "fail"}, {"id": 3, "status": "ok"}]
ok_ids = [row["id"] for row in rows if row["status"] == "ok"]
print(ok_ids)

emails = ["a@Gmail.com", "b@gmail.com", "c@Yahoo.com"]

unique_domains = sorted({email.split("@")[1].lower() for email in emails})
print(unique_domains)
