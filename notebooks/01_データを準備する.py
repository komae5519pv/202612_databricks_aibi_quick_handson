# Databricks notebook source
# MAGIC %md-sandbox
# MAGIC <div style="background: linear-gradient(135deg, #1a2744 0%, #24344f 100%); border-radius: 10px; padding: 24px 28px; margin: 0 0 20px 0; color: #fff; display: flex; align-items: center; gap: 18px;">
# MAGIC   <img src="https://cdn.simpleicons.org/databricks/FF3621" width="40" height="40" style="background:#fff; border-radius:8px; padding:6px;"/>
# MAGIC   <div>
# MAGIC     <div style="font-size: 26px; font-weight: 700; line-height: 1.2;">01 データを準備する</div>
# MAGIC     <div style="font-size: 14px; opacity: 0.8; margin-top: 4px;">AI/BI ハンズオン（外食版・2026年12月）｜架空の外食チェーン「ブリックスダイニング」</div>
# MAGIC   </div>
# MAGIC </div>
# MAGIC <div style="background: #eaf3fb; border-radius: 8px; padding: 18px 22px; margin: 0 0 20px 0;">
# MAGIC   <div style="font-weight: 700; color: #1565c0; font-size: 1.05em; margin-bottom: 6px;">このノートブックでやること</div>
# MAGIC   <div style="color: #333; line-height: 1.7;">CSV 5つからテーブルを作り、店舗の月次報告（PDF 72本）をボリュームに置きます。上から順に、すべてのセルを実行してください（右上の［すべてを実行］で約2〜3分）。</div>
# MAGIC </div>
# MAGIC <table style="border-collapse:collapse; width:100%; font-size:0.92em; margin:8px 0;"><tr style="background:#1a2744; color:#fff;"><th style="padding:8px 10px; text-align:left; border:1px solid #c9d3df;">作るもの</th><th style="padding:8px 10px; text-align:left; border:1px solid #c9d3df;">名前</th><th style="padding:8px 10px; text-align:left; border:1px solid #c9d3df;">中身</th></tr><tr><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">テーブル</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">stores</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">店舗マスタ（24店舗）</td></tr><tr><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">テーブル</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">menus</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">メニューマスタ（31品）</td></tr><tr><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">テーブル</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">members</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">会員マスタ（9,000人）</td></tr><tr><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">テーブル</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">orders</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">注文ヘッダー（2026年8〜11月・約12.6万件）</td></tr><tr><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">テーブル</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">order_items</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">注文明細（約31万行）</td></tr><tr><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">ボリューム</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">reports</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">店舗の月次報告 PDF（24店舗×9〜11月）。お客様の声はここにだけある</td></tr></table>
# MAGIC <div style="border-left: 4px solid #1976d2; background: #e3f2fd; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC   <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC     <span style="font-size: 24px;">ℹ️</span>
# MAGIC     <div>
# MAGIC       <strong style="color: #0d47a1; font-size: 1.1em;">テーブルのつながり</strong>
# MAGIC       <div style="margin: 8px 0 0 0; color: #333; line-height: 1.7;">5つのテーブルは、下の ID でつながっています。</div>
# MAGIC     </div>
# MAGIC   </div>
# MAGIC </div><div class="mermaid">
# MAGIC erDiagram
# MAGIC   stores ||--o{ orders : "store_id"
# MAGIC   members ||--o{ orders : "member_id"
# MAGIC   orders ||--|{ order_items : "order_id"
# MAGIC   menus ||--o{ order_items : "menu_id"
# MAGIC   stores { string store_id "店舗ID" string store_name "店舗名" string brand "ブランド" }
# MAGIC   members { string member_id "会員ID" string member_rank "会員ランク" }
# MAGIC   orders { string order_id "注文ID" timestamp order_datetime "注文日時" int guests "人数" int total_amount "合計金額" }
# MAGIC   order_items { string order_id "注文ID" string menu_id "メニューID" int quantity "数量" }
# MAGIC   menus { string menu_id "メニューID" string menu_name "メニュー名" int price "価格" }
# MAGIC </div>
# MAGIC <script type="module">
# MAGIC import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs";
# MAGIC mermaid.initialize({ startOnLoad: true, theme: "default" });
# MAGIC </script>

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
# MAGIC   <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP 0　共通の設定を読み込む</div><div style="color:#444; margin-top:6px; line-height:1.7;">カタログとスキーマの名前は <b>00_config</b> の先頭で変えられます。</div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
# MAGIC   <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP 1　ファイルをボリュームにコピーする</div><div style="color:#444; margin-top:6px; line-height:1.7;">CSV は raw、PDF は reports のボリュームに置きます。</div>
# MAGIC </div>

# COMMAND ----------

# DBTITLE 1,CSV と PDF をボリュームにコピー
import os, shutil

for sub, dst in (("csv", RAW_ROOT), ("pdf", REPORTS_ROOT)):
    src = f"{DATA_DIR}/{sub}"
    for fn in sorted(os.listdir(src)):
        shutil.copy(f"{src}/{fn}", f"{dst}/{fn}")
    print(f"✅ {sub}: {len(os.listdir(dst))} ファイル → {dst}")

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
# MAGIC   <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP 2　テーブルを作る</div><div style="color:#444; margin-top:6px; line-height:1.7;">1つのセルで1つのテーブルを作ります。テーブルと列の説明（コメント）も一緒に付けます。Genie はこの説明を読んで、質問の意味を理解します。</div>
# MAGIC </div>

# COMMAND ----------

# DBTITLE 1,テーブルを作る関数
def create_table(table, comment, columns, primary_key):
    """CSV（RAW_ROOT/<table>.csv）からテーブルを作り、テーブルと列の説明・主キーを付ける。"""
    cols = ", ".join(f"{c} {t}" + (" NOT NULL" if c in primary_key else "") + f" COMMENT '{d}'" for c, (t, d) in columns.items())
    pk = f", CONSTRAINT {table}_pk PRIMARY KEY ({', '.join(primary_key)})"
    spark.sql(f"CREATE OR REPLACE TABLE {table} ({cols}{pk}) COMMENT '{comment}'")
    schema = ", ".join(f"{c} {t}" for c, (t, _) in columns.items())
    spark.sql(f"""INSERT INTO {table}
                  SELECT * FROM read_files('{RAW_ROOT}/{table}.csv', format => 'csv', header => true, schema => '{schema}')""")
    n = spark.table(table).count()
    print(f"✅ {table}: {n:,} 行")

# COMMAND ----------

# DBTITLE 1,店舗マスタ（stores）
TABLE = "stores"
COMMENT = "店舗マスタ。架空の外食チェーン「ブリックスダイニング」の24店舗（ぶりっく食堂・麺屋ぶりっく・BRICKS CAFE の3ブランド）。1行＝1店舗"
PRIMARY_KEY = ['store_id']
COLUMNS = {
    "store_id":           ("STRING", "店舗ID（S01〜S24）。orders.store_id とつながる"),
    "store_name":         ("STRING", "店舗名（例：麺屋ぶりっく 新宿西口店）"),
    "brand":              ("STRING", "ブランド（ぶりっく食堂＝定食／麺屋ぶりっく＝ラーメン／BRICKS CAFE＝カフェ）"),
    "prefecture":         ("STRING", "店舗のある都道府県"),
    "area":               ("STRING", "エリア（関東・関西・中部・東北・北海道・九州）"),
    "location_type":      ("STRING", "立地（駅前・商業施設・ロードサイド・路面）"),
    "seats":              ("INT", "席数"),
    "open_date":          ("DATE", "開店日"),
    "delivery_available": ("BOOLEAN", "デリバリーに対応しているか"),
}

create_table(TABLE, COMMENT, COLUMNS, PRIMARY_KEY)

# COMMAND ----------

# DBTITLE 1,メニューマスタ（menus）
TABLE = "menus"
COMMENT = "メニューマスタ。ブランドごとのメニュー31品。1行＝1メニュー。価格は税込みの円"
PRIMARY_KEY = ['menu_id']
COLUMNS = {
    "menu_id":     ("STRING", "メニューID。order_items.menu_id とつながる"),
    "menu_name":   ("STRING", "メニュー名"),
    "brand":       ("STRING", "そのメニューを出しているブランド"),
    "category":    ("STRING", "分類（定食・ラーメン・セット追加・サイド・トッピング・ドリンク・フード・スイーツ・デザート）"),
    "price":       ("INT", "販売価格（税込み・円）"),
    "cost":        ("INT", "原価（円）"),
    "launch_date": ("DATE", "発売日"),
    "is_limited":  ("BOOLEAN", "期間限定メニューか"),
}

create_table(TABLE, COMMENT, COLUMNS, PRIMARY_KEY)

# COMMAND ----------

# DBTITLE 1,会員マスタ（members）
TABLE = "members"
COMMENT = "会員マスタ。アプリ・ポイントカードの会員。1行＝1会員。個人を特定する情報は持たない"
PRIMARY_KEY = ['member_id']
COLUMNS = {
    "member_id":       ("STRING", "会員ID。orders.member_id とつながる"),
    "gender":          ("STRING", "性別（女性・男性・回答しない）"),
    "age_group":       ("STRING", "年代（10代〜60代以上）"),
    "prefecture":      ("STRING", "住んでいる都道府県"),
    "member_rank":     ("STRING", "会員ランク（ゴールド・シルバー・レギュラー）"),
    "registered_date": ("DATE", "会員登録日"),
    "app_registered":  ("BOOLEAN", "アプリに登録しているか"),
}

create_table(TABLE, COMMENT, COLUMNS, PRIMARY_KEY)

# COMMAND ----------

# DBTITLE 1,注文ヘッダー（orders）
TABLE = "orders"
COMMENT = "注文ヘッダー（POS）。2026年8月〜11月の全店の注文。1行＝1回の会計"
PRIMARY_KEY = ['order_id']
COLUMNS = {
    "order_id":       ("STRING", "注文ID。order_items.order_id とつながる"),
    "store_id":       ("STRING", "注文を受けた店舗。stores.store_id とつながる"),
    "member_id":      ("STRING", "会員ID。会員でないお客様の注文は空（NULL）。members.member_id とつながる"),
    "order_datetime": ("TIMESTAMP", "注文日時"),
    "channel":        ("STRING", "注文の経路（店内・テイクアウト・モバイルオーダー・デリバリー）"),
    "guests":         ("INT", "その会計の人数（来店した人数。テイクアウト・デリバリーは注文した人数）"),
    "total_amount":   ("INT", "会計の合計金額（税込み・円）。order_items.amount の合計と同じ"),
    "payment_method": ("STRING", "支払い方法"),
}

create_table(TABLE, COMMENT, COLUMNS, PRIMARY_KEY)

# COMMAND ----------

# DBTITLE 1,注文明細（order_items）
TABLE = "order_items"
COMMENT = "注文明細（POS）。1行＝1回の会計の中の1メニュー"
PRIMARY_KEY = ['order_id', 'line_no']
COLUMNS = {
    "order_id":   ("STRING", "注文ID。orders.order_id とつながる"),
    "line_no":    ("INT", "会計の中の行番号"),
    "menu_id":    ("STRING", "メニューID。menus.menu_id とつながる"),
    "quantity":   ("INT", "数量"),
    "unit_price": ("INT", "単価（税込み・円）"),
    "amount":     ("INT", "金額（単価×数量・円）"),
}

create_table(TABLE, COMMENT, COLUMNS, PRIMARY_KEY)

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
# MAGIC   <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP 3　テーブルのつながり（外部キー）を登録する</div><div style="color:#444; margin-top:6px; line-height:1.7;">どの列でつながるかを登録しておくと、Genie が結合の仕方を迷いません。</div>
# MAGIC </div>

# COMMAND ----------

# DBTITLE 1,外部キーを登録
# MAGIC %sql
# MAGIC ALTER TABLE orders ADD CONSTRAINT orders_store_fk FOREIGN KEY (store_id) REFERENCES stores (store_id);
# MAGIC ALTER TABLE orders ADD CONSTRAINT orders_member_fk FOREIGN KEY (member_id) REFERENCES members (member_id);
# MAGIC ALTER TABLE order_items ADD CONSTRAINT items_order_fk FOREIGN KEY (order_id) REFERENCES orders (order_id);
# MAGIC ALTER TABLE order_items ADD CONSTRAINT items_menu_fk FOREIGN KEY (menu_id) REFERENCES menus (menu_id);

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
# MAGIC   <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP 4　できたか確かめる</div>
# MAGIC </div>

# COMMAND ----------

# DBTITLE 1,ブランド別・月別の売上
# MAGIC %sql
# MAGIC SELECT s.brand AS `ブランド`, date_format(o.order_datetime, 'yyyy-MM') AS `月`,
# MAGIC        sum(o.total_amount) AS `売上（円）`, sum(o.guests) AS `客数`, count(*) AS `注文件数`
# MAGIC FROM orders o JOIN stores s USING (store_id)
# MAGIC GROUP BY ALL ORDER BY 1, 2

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 4px solid #4caf50; background: #e8f5e9; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC   <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC     <span style="font-size: 24px;">✅</span>
# MAGIC     <div>
# MAGIC       <strong style="color: #2e7d32; font-size: 1.1em;">準備ができました</strong>
# MAGIC       <div style="margin: 8px 0 0 0; color: #333; line-height: 1.7;">テーブル5つとボリューム reports ができました。ここからは画面での操作です。ダッシュボード → Genie Agent（テーブル5つとボリューム reports を追加）→ Genie One の順に進みます。</div>
# MAGIC     </div>
# MAGIC   </div>
# MAGIC </div>
# MAGIC <div style="display:flex; gap:16px; margin:24px 0;"><div style="flex:1;"></div><a href="./02_追加課題_PDFのお客様の声を表にする" style="flex:1; border:1px solid #e0e0e0; border-radius:8px; padding:16px 20px; text-decoration:none; text-align:right;"><span style="display:block; font-size:12px; color:#666; margin-bottom:4px;">次へ</span><span style="display:block; font-size:16px; font-weight:600; color:#1a5276;">02_追加課題_PDFのお客様の声を表にする »</span></a></div>
