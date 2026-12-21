# Databricks notebook source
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
