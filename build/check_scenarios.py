"""生成したCSVで、5つのシナリオが数字に出ているかを確かめる（ローカル・duckdb）。
uv run --with duckdb python build/check_scenarios.py
"""
import os, duckdb

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "csv")
con = duckdb.connect()
for t in ["stores", "menus", "members", "orders", "order_items"]:
    con.execute(f"CREATE VIEW {t} AS SELECT * FROM read_csv_auto('{D}/{t}.csv', header=true)")


def q(title, sql):
    print(f"\n## {title}")
    print(con.execute(sql).fetchdf().to_string(index=False))


q("件数", "SELECT (SELECT count(*) FROM stores) stores, (SELECT count(*) FROM menus) menus, (SELECT count(*) FROM members) members, "
         "(SELECT count(*) FROM orders) orders, (SELECT count(*) FROM order_items) items")
q("結合の確認（つながらない行の数）", """
SELECT
 (SELECT count(*) FROM orders o LEFT JOIN stores s USING(store_id) WHERE s.store_id IS NULL) AS orders_no_store,
 (SELECT count(*) FROM orders o LEFT JOIN members m USING(member_id) WHERE o.member_id IS NOT NULL AND m.member_id IS NULL) AS orders_no_member,
 (SELECT count(*) FROM order_items i LEFT JOIN orders o USING(order_id) WHERE o.order_id IS NULL) AS items_no_order,
 (SELECT count(*) FROM order_items i LEFT JOIN menus m USING(menu_id) WHERE m.menu_id IS NULL) AS items_no_menu,
 (SELECT count(*) FROM order_items i JOIN orders o USING(order_id) JOIN stores s USING(store_id) JOIN menus m USING(menu_id) WHERE m.brand <> s.brand) AS brand_mismatch,
 (SELECT count(*) FROM orders o JOIN (SELECT order_id, sum(amount) a FROM order_items GROUP BY 1) x USING(order_id) WHERE x.a <> o.total_amount) AS total_mismatch
""")
q("S1 新宿西口店（S11）の昼（11〜14時）の客数", """
SELECT strftime(order_datetime,'%Y-%m') AS month, sum(guests) FILTER (WHERE hour(order_datetime) BETWEEN 11 AND 14) AS lunch_guests,
       sum(guests) FILTER (WHERE hour(order_datetime) NOT BETWEEN 11 AND 14) AS other_guests
FROM orders WHERE store_id='S11' GROUP BY 1 ORDER BY 1""")
q("S2 梅田店（S06）と食堂の他店の客単価（売上÷人数）と小鉢セットの付帯率", """
SELECT strftime(o.order_datetime,'%Y-%m') AS month, (o.store_id='S06') AS umeda,
       round(sum(o.total_amount)/sum(o.guests)) AS yen_per_guest,
       round(100.0*sum(CASE WHEN EXISTS(SELECT 1 FROM order_items i WHERE i.order_id=o.order_id AND i.menu_id='M111') THEN 1 ELSE 0 END)/count(*),1) AS kobachi_order_pct
FROM orders o JOIN stores s USING(store_id) WHERE s.brand='ぶりっく食堂' GROUP BY 1,2 ORDER BY 2,1""")
q("S3 濃厚担々麺（M205）の杯数：店舗別 10月→11月", """
SELECT s.store_name, sum(i.quantity) FILTER (WHERE month(o.order_datetime)=10) AS oct, sum(i.quantity) FILTER (WHERE month(o.order_datetime)=11) AS nov
FROM order_items i JOIN orders o USING(order_id) JOIN stores s USING(store_id) WHERE i.menu_id='M205' GROUP BY 1 ORDER BY (nov*1.0/oct)""")
q("S4 麺屋ぶりっくのデリバリー件数（11/10の前後）", """
SELECT CASE WHEN order_datetime < '2026-10-01' THEN '1: 8〜9月' WHEN order_datetime < '2026-11-10' THEN '2: 10/1〜11/9' ELSE '3: 11/10〜' END AS period,
       round(100.0*count(*) FILTER (WHERE channel='デリバリー')/count(*),1) AS delivery_pct
FROM orders o JOIN stores s USING(store_id) WHERE s.brand='麺屋ぶりっく' GROUP BY 1 ORDER BY 1""")
q("S5 博多駅前店（S23）のゴールド会員の注文件数", """
SELECT strftime(o.order_datetime,'%Y-%m') AS month, count(*) FILTER (WHERE m.member_rank='ゴールド') gold_orders, count(*) all_orders
FROM orders o LEFT JOIN members m USING(member_id) WHERE o.store_id='S23' GROUP BY 1 ORDER BY 1""")
q("ブランド別 月の売上", """
SELECT s.brand, strftime(o.order_datetime,'%Y-%m') AS month, sum(total_amount) sales, sum(guests) guests, round(sum(total_amount)/sum(guests)) per_guest, round(avg(total_amount)) per_order
FROM orders o JOIN stores s USING(store_id) GROUP BY 1,2 ORDER BY 1,2""")
