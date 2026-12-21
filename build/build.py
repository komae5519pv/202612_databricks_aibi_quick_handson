"""ノートブック一式を notebooks/ に書き出す。 00_config / 01_データを準備する / 02_追加課題_PDFのお客様の声を表にする"""
import os
import lib
from lib import *

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "notebooks")
SUB = "AI/BI ハンズオン（外食版・2026年12月）｜架空の外食チェーン「ブリックスダイニング」"
NB1, NB2 = "01_データを準備する", "02_追加課題_PDFのお客様の声を表にする"


def nav2(prev=None, nxt=None):
    """同じフォルダーの中のノートブックへのリンク（相対パス）。"""
    def a(x, label, right=False):
        if not x:
            return '<div style="flex:1;"></div>'
        al = "text-align:right;" if right else ""
        arrow = f"{x} »" if right else f"« {x}"
        return (f'<a href="./{x}" style="flex:1; border:1px solid #e0e0e0; border-radius:8px; padding:16px 20px; text-decoration:none; {al}">'
                f'<span style="display:block; font-size:12px; color:#666; margin-bottom:4px;">{label}</span>'
                f'<span style="display:block; font-size:16px; font-weight:600; color:#1a5276;">{arrow}</span></a>')
    return f'<div style="display:flex; gap:16px; margin:24px 0;">{a(prev, "前へ")}{a(nxt, "次へ", True)}</div>'


# ------------------------------------------------------------------ 00_config
CONFIG = '''# Databricks notebook source
# DBTITLE 1,共通変数の定義
# --- カタログ・スキーマ（ここだけ書き換える）---
CATALOG = "handson"
SCHEMA = "dining"          # 一人ずつ分けるときは "dining_<苗字>" のようにする

# --- ボリューム ---
VOL_REPORTS = "reports"    # 店舗の月次報告（PDF）
VOL_RAW = "raw"            # CSV の置き場

# --- AI 関数で使うモデル（02_追加課題 で使う）---
LLM_ENDPOINT = "system.ai.claude-sonnet-4-6"        # Unity ゲートウェイのモデル名（AI ゲートウェイ → モデルで確認できる）
# LLM_ENDPOINT = "databricks-claude-sonnet-4-6"   # Serving のエンドポイント名で指定する場合

# --- カタログ・スキーマ・ボリュームの初期化 ---
# spark.sql(f"CREATE CATALOG IF NOT EXISTS {CATALOG}")
spark.sql(f"USE CATALOG {CATALOG}")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA}")
spark.sql(f"USE SCHEMA {SCHEMA}")
spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOG}.{SCHEMA}.{VOL_REPORTS} COMMENT '店舗の月次報告（PDF）。お客様の声・その月の出来事・来月の取り組み'")
spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOG}.{SCHEMA}.{VOL_RAW} COMMENT 'ハンズオンの CSV の置き場'")
REPORTS_ROOT = f"/Volumes/{CATALOG}/{SCHEMA}/{VOL_REPORTS}"
RAW_ROOT = f"/Volumes/{CATALOG}/{SCHEMA}/{VOL_RAW}"

# --- サンプルデータの場所（このリポジトリの data フォルダー）---
import os
_here = "/Workspace" + os.path.dirname(dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get())
DATA_DIR = next(d for d in (f"{_here}/data", f"{os.path.dirname(_here)}/data") if os.path.isdir(d))

print(f"✅ Catalog:   {CATALOG}")
print(f"✅ Schema:    {SCHEMA}")
print(f"✅ Reports:   {REPORTS_ROOT}")
print(f"✅ Raw:       {RAW_ROOT}")
print(f"✅ Data:      {DATA_DIR}")
print(f"✅ LLM:       {LLM_ENDPOINT}")
'''

# ------------------------------------------------------------------ 01 テーブル定義（1テーブル1セル）
TABLES = [
    ("stores", "店舗マスタ", "店舗マスタ。架空の外食チェーン「ブリックスダイニング」の24店舗（ぶりっく食堂・麺屋ぶりっく・BRICKS CAFE の3ブランド）。1行＝1店舗", ["store_id"], [
        ("store_id", "STRING", "店舗ID（S01〜S24）。orders.store_id とつながる"),
        ("store_name", "STRING", "店舗名（例：麺屋ぶりっく 新宿西口店）"),
        ("brand", "STRING", "ブランド（ぶりっく食堂＝定食／麺屋ぶりっく＝ラーメン／BRICKS CAFE＝カフェ）"),
        ("prefecture", "STRING", "店舗のある都道府県"),
        ("area", "STRING", "エリア（関東・関西・中部・東北・北海道・九州）"),
        ("location_type", "STRING", "立地（駅前・商業施設・ロードサイド・路面）"),
        ("seats", "INT", "席数"),
        ("open_date", "DATE", "開店日"),
        ("delivery_available", "BOOLEAN", "デリバリーに対応しているか"),
    ]),
    ("menus", "メニューマスタ", "メニューマスタ。ブランドごとのメニュー31品。1行＝1メニュー。価格は税込みの円", ["menu_id"], [
        ("menu_id", "STRING", "メニューID。order_items.menu_id とつながる"),
        ("menu_name", "STRING", "メニュー名"),
        ("brand", "STRING", "そのメニューを出しているブランド"),
        ("category", "STRING", "分類（定食・ラーメン・セット追加・サイド・トッピング・ドリンク・フード・スイーツ・デザート）"),
        ("price", "INT", "販売価格（税込み・円）"),
        ("cost", "INT", "原価（円）"),
        ("launch_date", "DATE", "発売日"),
        ("is_limited", "BOOLEAN", "期間限定メニューか"),
    ]),
    ("members", "会員マスタ", "会員マスタ。アプリ・ポイントカードの会員。1行＝1会員。個人を特定する情報は持たない", ["member_id"], [
        ("member_id", "STRING", "会員ID。orders.member_id とつながる"),
        ("gender", "STRING", "性別（女性・男性・回答しない）"),
        ("age_group", "STRING", "年代（10代〜60代以上）"),
        ("prefecture", "STRING", "住んでいる都道府県"),
        ("member_rank", "STRING", "会員ランク（ゴールド・シルバー・レギュラー）"),
        ("registered_date", "DATE", "会員登録日"),
        ("app_registered", "BOOLEAN", "アプリに登録しているか"),
    ]),
    ("orders", "注文ヘッダー", "注文ヘッダー（POS）。2026年8月〜11月の全店の注文。1行＝1回の会計", ["order_id"], [
        ("order_id", "STRING", "注文ID。order_items.order_id とつながる"),
        ("store_id", "STRING", "注文を受けた店舗。stores.store_id とつながる"),
        ("member_id", "STRING", "会員ID。会員でないお客様の注文は空（NULL）。members.member_id とつながる"),
        ("order_datetime", "TIMESTAMP", "注文日時"),
        ("channel", "STRING", "注文の経路（店内・テイクアウト・モバイルオーダー・デリバリー）"),
        ("guests", "INT", "その会計の人数（来店した人数。テイクアウト・デリバリーは注文した人数）"),
        ("total_amount", "INT", "会計の合計金額（税込み・円）。order_items.amount の合計と同じ"),
        ("payment_method", "STRING", "支払い方法"),
    ]),
    ("order_items", "注文明細", "注文明細（POS）。1行＝1回の会計の中の1メニュー", ["order_id", "line_no"], [
        ("order_id", "STRING", "注文ID。orders.order_id とつながる"),
        ("line_no", "INT", "会計の中の行番号"),
        ("menu_id", "STRING", "メニューID。menus.menu_id とつながる"),
        ("quantity", "INT", "数量"),
        ("unit_price", "INT", "単価（税込み・円）"),
        ("amount", "INT", "金額（単価×数量・円）"),
    ]),
]

CREATE_FN = '''def create_table(table, comment, columns, primary_key):
    """CSV（RAW_ROOT/<table>.csv）からテーブルを作り、テーブルと列の説明・主キーを付ける。"""
    cols = ", ".join(f"{c} {t}" + (" NOT NULL" if c in primary_key else "") + f" COMMENT '{d}'" for c, (t, d) in columns.items())
    pk = f", CONSTRAINT {table}_pk PRIMARY KEY ({', '.join(primary_key)})"
    spark.sql(f"CREATE OR REPLACE TABLE {table} ({cols}{pk}) COMMENT '{comment}'")
    schema = ", ".join(f"{c} {t}" for c, (t, _) in columns.items())
    spark.sql(f"""INSERT INTO {table}
                  SELECT * FROM read_files('{RAW_ROOT}/{table}.csv', format => 'csv', header => true, schema => '{schema}')""")
    n = spark.table(table).count()
    print(f"✅ {table}: {n:,} 行")'''


def table_cell(t):
    name, ja, comment, pk, cols = t
    lines = [f'TABLE = "{name}"', f'COMMENT = "{comment}"', f"PRIMARY_KEY = {pk!r}", "COLUMNS = {"]
    w = max(len(c[0]) for c in cols) + 2
    for c, ty, d in cols:
        lines.append(f'    {(chr(34) + c + chr(34) + ":").ljust(w + 1)} ("{ty}", "{d}"),')
    lines += ["}", "", "create_table(TABLE, COMMENT, COLUMNS, PRIMARY_KEY)"]
    return code("\n".join(lines), f"{ja}（{name}）")


ER = mermaid('''erDiagram
  stores ||--o{ orders : "store_id"
  members ||--o{ orders : "member_id"
  orders ||--|{ order_items : "order_id"
  menus ||--o{ order_items : "menu_id"
  stores { string store_id "店舗ID" string store_name "店舗名" string brand "ブランド" }
  members { string member_id "会員ID" string member_rank "会員ランク" }
  orders { string order_id "注文ID" timestamp order_datetime "注文日時" int guests "人数" int total_amount "合計金額" }
  order_items { string order_id "注文ID" string menu_id "メニューID" int quantity "数量" }
  menus { string menu_id "メニューID" string menu_name "メニュー名" int price "価格" }''')

nb1 = [
    md(banner("01 データを準備する", SUB),
       learn("CSV 5つからテーブルを作り、店舗の月次報告（PDF 72本）をボリュームに置きます。"
             "上から順に、すべてのセルを実行してください（右上の［すべてを実行］で約2〜3分）。",
             head="このノートブックでやること"),
       table(["作るもの", "名前", "中身"], [
           ["テーブル", "stores", "店舗マスタ（24店舗）"],
           ["テーブル", "menus", "メニューマスタ（31品）"],
           ["テーブル", "members", "会員マスタ（9,000人）"],
           ["テーブル", "orders", "注文ヘッダー（2026年8〜11月・約12.6万件）"],
           ["テーブル", "order_items", "注文明細（約31万行）"],
           ["ボリューム", "reports", "店舗の月次報告 PDF（24店舗×9〜11月）。お客様の声はここにだけある"],
       ]),
       callout("info", "テーブルのつながり", "5つのテーブルは、下の ID でつながっています。")
       + ER),
    md(step(0, "共通の設定を読み込む", "カタログとスキーマの名前は <b>00_config</b> の先頭で変えられます。")),
    "# MAGIC %run ./00_config",
    md(step(1, "ファイルをボリュームにコピーする", "CSV は raw、PDF は reports のボリュームに置きます。")),
    code('''import os, shutil

for sub, dst in (("csv", RAW_ROOT), ("pdf", REPORTS_ROOT)):
    src = f"{DATA_DIR}/{sub}"
    for fn in sorted(os.listdir(src)):
        shutil.copy(f"{src}/{fn}", f"{dst}/{fn}")
    print(f"✅ {sub}: {len(os.listdir(dst))} ファイル → {dst}")''', "CSV と PDF をボリュームにコピー"),
    md(step(2, "テーブルを作る", "1つのセルで1つのテーブルを作ります。テーブルと列の説明（コメント）も一緒に付けます。"
            "Genie はこの説明を読んで、質問の意味を理解します。")),
    code(CREATE_FN, "テーブルを作る関数"),
] + [table_cell(t) for t in TABLES] + [
    md(step(3, "テーブルのつながり（外部キー）を登録する", "どの列でつながるかを登録しておくと、Genie が結合の仕方を迷いません。")),
    sql('''ALTER TABLE orders ADD CONSTRAINT orders_store_fk FOREIGN KEY (store_id) REFERENCES stores (store_id);
ALTER TABLE orders ADD CONSTRAINT orders_member_fk FOREIGN KEY (member_id) REFERENCES members (member_id);
ALTER TABLE order_items ADD CONSTRAINT items_order_fk FOREIGN KEY (order_id) REFERENCES orders (order_id);
ALTER TABLE order_items ADD CONSTRAINT items_menu_fk FOREIGN KEY (menu_id) REFERENCES menus (menu_id);''', "外部キーを登録"),
    md(step(4, "できたか確かめる")),
    sql('''SELECT s.brand AS `ブランド`, date_format(o.order_datetime, 'yyyy-MM') AS `月`,
       sum(o.total_amount) AS `売上（円）`, sum(o.guests) AS `客数`, count(*) AS `注文件数`
FROM orders o JOIN stores s USING (store_id)
GROUP BY ALL ORDER BY 1, 2''', "ブランド別・月別の売上"),
    md(callout("ok", "準備ができました",
               "テーブル5つとボリューム reports ができました。ここからは画面での操作です。"
               "ダッシュボード → Genie Agent（テーブル5つとボリューム reports を追加）→ Genie One の順に進みます。"),
       nav2(None, NB2)),
]

# ------------------------------------------------------------------ 02 追加課題
FLOW = mermaid('''flowchart LR
  A["店舗の月次報告<br/>PDF 72本"] -->|"ai_parse_document"| B["report_texts<br/>PDF の文字"]
  B -->|"ai_query<br/>（項目を抜き出す）"| C["customer_voices<br/>お客様の声の表"]
  C -->|"店舗IDと月でつなぐ"| D["orders<br/>注文"]''')

nb2 = [
    md(banner("02 追加課題：PDF のお客様の声を表にする", SUB, ("追加課題", "#7b1fa2")),
       learn("Genie Agent はボリュームの PDF をそのまま読めます。ただ、「悪い声が多い分類は？」のように"
             "<b>数えたい</b>ときは、PDF から項目を抜き出して表にしておくと確実です。"
             "このノートブックでは、AI 関数で PDF をテキストにし、お客様の声を1行ずつの表にして、注文のデータとつなぎます。",
             head="このノートブックでやること"),
       FLOW,
       table(["使い方", "向いている質問", "例"], [
           ["PDF をそのまま（ボリューム）", "理由・経緯・中身を読む", "新宿西口店で昼の客数が減った理由は？"],
           ["表にする（このノートブック）", "件数・割合・順位を数える", "11月に悪い声が多かった分類と店舗は？"],
       ]),
       callout("warn", "始める前に", "<b>01_データを準備する</b> を先に実行してください。"
               "PDF 72本を読むので、STEP 1・2 はそれぞれ数分かかります。")),
    md(step(0, "共通の設定を読み込む")),
    "# MAGIC %run ./00_config",
    md(step(1, "PDF をテキストにする（ai_parse_document）", "ボリュームの PDF を読み、ページの中の文字を取り出します。")),
    code('''spark.sql(f"""
CREATE OR REPLACE TABLE report_texts
COMMENT '店舗の月次報告（PDF）から取り出した文字。1行＝1本の報告'
AS
SELECT
  regexp_extract(path, '([^/]+)$', 1) AS file_name,
  concat_ws('\\n', transform(try_cast(ai_parse_document(content):document:elements AS ARRAY<VARIANT>),
                             e -> e:content::STRING)) AS report_text
FROM read_files('{REPORTS_ROOT}', format => 'binaryFile')
""")
display(spark.sql("SELECT file_name, left(report_text, 200) AS `先頭の200文字` FROM report_texts ORDER BY file_name LIMIT 5"))''', "PDF をテキストにする"),
    md(step(2, "お客様の声を抜き出す（ai_query）", "テキストから「店舗ID・月・お客様の声（分類・内容・評価・件数）」を JSON で抜き出します。")),
    code('''PROMPT = ("次の店舗の月次報告から、店舗ID・対象の月・お客様の声の表の全行を抜き出して、JSON だけを返してください（説明やコードブロックは付けない）。"
          '形式: {"store_id":"S01","report_month":"2026-10","voices":[{"category":"提供時間","voice":"...","rating":"悪い","mentions":14}]}')

spark.sql(f"""
CREATE OR REPLACE TABLE report_extracted
COMMENT '月次報告から AI で抜き出した項目（店舗ID・月・お客様の声の配列）'
AS
SELECT
  file_name,
  from_json(
    -- 返ってきた文から {{ … }} の部分だけを取り出す
    regexp_extract(ai_query('{LLM_ENDPOINT}', concat('{PROMPT}', '\\n\\n', report_text)), '(?s)([{{].*[}}])', 1),
    'STRUCT<store_id STRING, report_month STRING, voices ARRAY<STRUCT<category STRING, voice STRING, rating STRING, mentions INT>>>'
  ) AS r
FROM report_texts
""")
display(spark.sql("SELECT file_name, r.store_id, r.report_month, size(r.voices) AS `声の数` FROM report_extracted ORDER BY file_name LIMIT 5"))''', "お客様の声を抜き出す"),
    md(step(3, "1つの声を1行にした表を作る")),
    sql('''CREATE OR REPLACE TABLE customer_voices (
  store_id STRING COMMENT '店舗ID。stores.store_id とつながる',
  report_month STRING COMMENT '報告の対象の月（yyyy-MM）',
  category STRING COMMENT '声の分類（味・品質／提供時間／接客／店内環境／価格／デリバリー）',
  voice STRING COMMENT 'お客様の声の要約',
  rating STRING COMMENT '評価（良い・悪い）',
  mentions INT COMMENT '同じ内容の声の件数',
  file_name STRING COMMENT '元の PDF のファイル名'
) COMMENT '店舗の月次報告から抜き出したお客様の声。1行＝1つの声';

INSERT INTO customer_voices
SELECT r.store_id, r.report_month, v.category, v.voice, v.rating, v.mentions, file_name
FROM report_extracted LATERAL VIEW explode(r.voices) t AS v;

SELECT count(*) AS `声の数`, count(DISTINCT file_name) AS `報告の数` FROM customer_voices;''', "お客様の声の表"),
    md(step(4, "注文のデータとつないで分析する", "悪い声の件数と、客数の前月比を店舗ごとに並べます。")),
    sql('''WITH guests AS (
  SELECT store_id, date_format(order_datetime, 'yyyy-MM') AS report_month, sum(guests) AS guests
  FROM orders GROUP BY ALL
), bad AS (
  SELECT store_id, report_month, sum(mentions) AS bad_mentions,
         max_by(voice, mentions) AS top_voice
  FROM customer_voices WHERE rating = '悪い' GROUP BY ALL
)
SELECT s.store_name AS `店舗`, g.report_month AS `月`, g.guests AS `客数`,
       round(100 * (g.guests / lag(g.guests) OVER (PARTITION BY g.store_id ORDER BY g.report_month) - 1), 1) AS `客数の前月比（%）`,
       b.bad_mentions AS `悪い声の件数`, b.top_voice AS `いちばん多い悪い声`
FROM guests g JOIN stores s USING (store_id) LEFT JOIN bad b USING (store_id, report_month)
WHERE g.report_month >= '2026-09'
QUALIFY `悪い声の件数` IS NOT NULL
ORDER BY `悪い声の件数` DESC
LIMIT 10''', "悪い声と客数の変化"),
    md(callout("tip", "Genie Agent に足してみる",
               "customer_voices を Genie Agent のテーブルに追加すると、"
               "「11月に悪い声が多かった分類を店舗別に」のような<b>数える質問</b>にも SQL で答えられます。"
               "理由や経緯は、これまでどおりボリュームの PDF から読みます。"),
       nav2(NB1, None)),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/00_config.py", "w", encoding="utf-8") as f:
        f.write(CONFIG)
    with open(f"{OUT}/{NB1}.py", "w", encoding="utf-8") as f:
        f.write(notebook(nb1))
    with open(f"{OUT}/{NB2}.py", "w", encoding="utf-8") as f:
        f.write(notebook(nb2))
    print("written:", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
