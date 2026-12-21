# Databricks notebook source
# MAGIC %md-sandbox
# MAGIC <div style="background: linear-gradient(135deg, #1a2744 0%, #24344f 100%); border-radius: 10px; padding: 24px 28px; margin: 0 0 20px 0; color: #fff; display: flex; align-items: center; gap: 18px;">
# MAGIC   <img src="https://cdn.simpleicons.org/databricks/FF3621" width="40" height="40" style="background:#fff; border-radius:8px; padding:6px;"/>
# MAGIC   <div>
# MAGIC     <div style="font-size: 26px; font-weight: 700; line-height: 1.2;">02 追加課題：PDF のお客様の声を表にする<span style="background:#7b1fa2; color:#fff; font-size:13px; font-weight:700; padding:3px 10px; border-radius:12px; margin-left:10px; vertical-align:middle;">追加課題</span></div>
# MAGIC     <div style="font-size: 14px; opacity: 0.8; margin-top: 4px;">AI/BI ハンズオン（外食版・2026年12月）｜架空の外食チェーン「ブリックスダイニング」</div>
# MAGIC   </div>
# MAGIC </div>
# MAGIC <div style="background: #eaf3fb; border-radius: 8px; padding: 18px 22px; margin: 0 0 20px 0;">
# MAGIC   <div style="font-weight: 700; color: #1565c0; font-size: 1.05em; margin-bottom: 6px;">このノートブックでやること</div>
# MAGIC   <div style="color: #333; line-height: 1.7;">Genie Agent はボリュームの PDF をそのまま読めます。ただ、「悪い声が多い分類は？」のように<b>数えたい</b>ときは、PDF から項目を抜き出して表にしておくと確実です。このノートブックでは、AI 関数で PDF をテキストにし、お客様の声を1行ずつの表にして、注文のデータとつなぎます。</div>
# MAGIC </div>
# MAGIC <div class="mermaid">
# MAGIC flowchart LR
# MAGIC   A["店舗の月次報告<br/>PDF 72本"] -->|"ai_parse_document"| B["report_texts<br/>PDF の文字"]
# MAGIC   B -->|"ai_query<br/>（項目を抜き出す）"| C["customer_voices<br/>お客様の声の表"]
# MAGIC   C -->|"店舗IDと月でつなぐ"| D["orders<br/>注文"]
# MAGIC </div>
# MAGIC <script type="module">
# MAGIC import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs";
# MAGIC mermaid.initialize({ startOnLoad: true, theme: "default" });
# MAGIC </script>
# MAGIC <table style="border-collapse:collapse; width:100%; font-size:0.92em; margin:8px 0;"><tr style="background:#1a2744; color:#fff;"><th style="padding:8px 10px; text-align:left; border:1px solid #c9d3df;">使い方</th><th style="padding:8px 10px; text-align:left; border:1px solid #c9d3df;">向いている質問</th><th style="padding:8px 10px; text-align:left; border:1px solid #c9d3df;">例</th></tr><tr><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">PDF をそのまま（ボリューム）</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">理由・経緯・中身を読む</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">新宿西口店で昼の客数が減った理由は？</td></tr><tr><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">表にする（このノートブック）</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">件数・割合・順位を数える</td><td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">11月に悪い声が多かった分類と店舗は？</td></tr></table>
# MAGIC <div style="border-left: 4px solid #ff9800; background: #fff3e0; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC   <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC     <span style="font-size: 24px;">⚠️</span>
# MAGIC     <div>
# MAGIC       <strong style="color: #e65100; font-size: 1.1em;">始める前に</strong>
# MAGIC       <div style="margin: 8px 0 0 0; color: #333; line-height: 1.7;"><b>01_データを準備する</b> を先に実行してください。PDF 72本を読むので、STEP 1・2 はそれぞれ数分かかります。</div>
# MAGIC     </div>
# MAGIC   </div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
# MAGIC   <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP 0　共通の設定を読み込む</div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
# MAGIC   <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP 1　PDF をテキストにする（ai_parse_document）</div><div style="color:#444; margin-top:6px; line-height:1.7;">ボリュームの PDF を読み、ページの中の文字を取り出します。</div>
# MAGIC </div>

# COMMAND ----------

# DBTITLE 1,PDF をテキストにする
spark.sql(f"""
CREATE OR REPLACE TABLE report_texts
COMMENT '店舗の月次報告（PDF）から取り出した文字。1行＝1本の報告'
AS
SELECT
  regexp_extract(path, '([^/]+)$', 1) AS file_name,
  concat_ws('\n', transform(try_cast(ai_parse_document(content):document:elements AS ARRAY<VARIANT>),
                             e -> e:content::STRING)) AS report_text
FROM read_files('{REPORTS_ROOT}', format => 'binaryFile')
""")
display(spark.sql("SELECT file_name, left(report_text, 200) AS `先頭の200文字` FROM report_texts ORDER BY file_name LIMIT 5"))

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
# MAGIC   <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP 2　お客様の声を抜き出す（ai_query）</div><div style="color:#444; margin-top:6px; line-height:1.7;">テキストから「店舗ID・月・お客様の声（分類・内容・評価・件数）」を JSON で抜き出します。</div>
# MAGIC </div>

# COMMAND ----------

# DBTITLE 1,お客様の声を抜き出す
PROMPT = ("次の店舗の月次報告から、店舗ID・対象の月・お客様の声の表の全行を抜き出して、JSON だけを返してください（説明やコードブロックは付けない）。"
          '形式: {"store_id":"S01","report_month":"2026-10","voices":[{"category":"提供時間","voice":"...","rating":"悪い","mentions":14}]}')

spark.sql(f"""
CREATE OR REPLACE TABLE report_extracted
COMMENT '月次報告から AI で抜き出した項目（店舗ID・月・お客様の声の配列）'
AS
SELECT
  file_name,
  from_json(
    -- 返ってきた文から {{ … }} の部分だけを取り出す
    regexp_extract(ai_query('{LLM_ENDPOINT}', concat('{PROMPT}', '\n\n', report_text)), '(?s)([{{].*[}}])', 1),
    'STRUCT<store_id STRING, report_month STRING, voices ARRAY<STRUCT<category STRING, voice STRING, rating STRING, mentions INT>>>'
  ) AS r
FROM report_texts
""")
display(spark.sql("SELECT file_name, r.store_id, r.report_month, size(r.voices) AS `声の数` FROM report_extracted ORDER BY file_name LIMIT 5"))

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
# MAGIC   <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP 3　1つの声を1行にした表を作る</div>
# MAGIC </div>

# COMMAND ----------

# DBTITLE 1,お客様の声の表
# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE customer_voices (
# MAGIC   store_id STRING COMMENT '店舗ID。stores.store_id とつながる',
# MAGIC   report_month STRING COMMENT '報告の対象の月（yyyy-MM）',
# MAGIC   category STRING COMMENT '声の分類（味・品質／提供時間／接客／店内環境／価格／デリバリー）',
# MAGIC   voice STRING COMMENT 'お客様の声の要約',
# MAGIC   rating STRING COMMENT '評価（良い・悪い）',
# MAGIC   mentions INT COMMENT '同じ内容の声の件数',
# MAGIC   file_name STRING COMMENT '元の PDF のファイル名'
# MAGIC ) COMMENT '店舗の月次報告から抜き出したお客様の声。1行＝1つの声';
# MAGIC
# MAGIC INSERT INTO customer_voices
# MAGIC SELECT r.store_id, r.report_month, v.category, v.voice, v.rating, v.mentions, file_name
# MAGIC FROM report_extracted LATERAL VIEW explode(r.voices) t AS v;
# MAGIC
# MAGIC SELECT count(*) AS `声の数`, count(DISTINCT file_name) AS `報告の数` FROM customer_voices;

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
# MAGIC   <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP 4　注文のデータとつないで分析する</div><div style="color:#444; margin-top:6px; line-height:1.7;">悪い声の件数と、客数の前月比を店舗ごとに並べます。</div>
# MAGIC </div>

# COMMAND ----------

# DBTITLE 1,悪い声と客数の変化
# MAGIC %sql
# MAGIC WITH guests AS (
# MAGIC   SELECT store_id, date_format(order_datetime, 'yyyy-MM') AS report_month, sum(guests) AS guests
# MAGIC   FROM orders GROUP BY ALL
# MAGIC ), bad AS (
# MAGIC   SELECT store_id, report_month, sum(mentions) AS bad_mentions,
# MAGIC          max_by(voice, mentions) AS top_voice
# MAGIC   FROM customer_voices WHERE rating = '悪い' GROUP BY ALL
# MAGIC )
# MAGIC SELECT s.store_name AS `店舗`, g.report_month AS `月`, g.guests AS `客数`,
# MAGIC        round(100 * (g.guests / lag(g.guests) OVER (PARTITION BY g.store_id ORDER BY g.report_month) - 1), 1) AS `客数の前月比（%）`,
# MAGIC        b.bad_mentions AS `悪い声の件数`, b.top_voice AS `いちばん多い悪い声`
# MAGIC FROM guests g JOIN stores s USING (store_id) LEFT JOIN bad b USING (store_id, report_month)
# MAGIC WHERE g.report_month >= '2026-09'
# MAGIC QUALIFY `悪い声の件数` IS NOT NULL
# MAGIC ORDER BY `悪い声の件数` DESC
# MAGIC LIMIT 10

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC <div style="border-left: 4px solid #009688; background: #e0f2f1; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC   <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC     <span style="font-size: 24px;">💡</span>
# MAGIC     <div>
# MAGIC       <strong style="color: #00695c; font-size: 1.1em;">Genie Agent に足してみる</strong>
# MAGIC       <div style="margin: 8px 0 0 0; color: #333; line-height: 1.7;">customer_voices を Genie Agent のテーブルに追加すると、「11月に悪い声が多かった分類を店舗別に」のような<b>数える質問</b>にも SQL で答えられます。理由や経緯は、これまでどおりボリュームの PDF から読みます。</div>
# MAGIC     </div>
# MAGIC   </div>
# MAGIC </div>
# MAGIC <div style="display:flex; gap:16px; margin:24px 0;"><a href="./01_データを準備する" style="flex:1; border:1px solid #e0e0e0; border-radius:8px; padding:16px 20px; text-decoration:none; "><span style="display:block; font-size:12px; color:#666; margin-bottom:4px;">前へ</span><span style="display:block; font-size:16px; font-weight:600; color:#1a5276;">« 01_データを準備する</span></a><div style="flex:1;"></div></div>
