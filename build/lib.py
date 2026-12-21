"""%md-sandbox の部品と、ノートブック（Databricks SOURCE 形式 .py）の組み立て。"""
import html as _html

SEP = "\n\n# COMMAND ----------\n\n"

CALLOUT = {
    "info": ("ℹ️", "#1976d2", "#e3f2fd", "#0d47a1"),
    "note": ("📝", "#7b1fa2", "#f3e5f5", "#4a148c"),
    "warn": ("⚠️", "#ff9800", "#fff3e0", "#e65100"),
    "ok": ("✅", "#4caf50", "#e8f5e9", "#2e7d32"),
    "tip": ("💡", "#009688", "#e0f2f1", "#00695c"),
    "config": ("⚙️", "#607d8b", "#eceff1", "#37474f"),
    "goal": ("🎯", "#ffc107", "#fffde7", "#ff8f00"),
    "look": ("👀", "#1976d2", "#e3f2fd", "#0d47a1"),
}


def md(*parts):
    body = "\n".join(parts)
    return "# MAGIC %md-sandbox\n" + "\n".join("# MAGIC " + l if l else "# MAGIC" for l in body.split("\n"))


def code(src, title=None):
    return (f"# DBTITLE 1,{title}\n" if title else "") + src.strip("\n")


def sql(src, title=None):
    lines = ["%sql"] + src.strip("\n").split("\n")
    return (f"# DBTITLE 1,{title}\n" if title else "") + "\n".join("# MAGIC " + l if l else "# MAGIC" for l in lines)


def run_config():
    return "# MAGIC %run ../00_config"


def banner(title, sub, tag=None):
    t = (f'<span style="background:{tag[1]}; color:#fff; font-size:13px; font-weight:700; padding:3px 10px; '
         f'border-radius:12px; margin-left:10px; vertical-align:middle;">{tag[0]}</span>') if tag else ""
    return f"""<div style="background: linear-gradient(135deg, #1a2744 0%, #24344f 100%); border-radius: 10px; padding: 24px 28px; margin: 0 0 20px 0; color: #fff; display: flex; align-items: center; gap: 18px;">
  <img src="https://cdn.simpleicons.org/databricks/FF3621" width="40" height="40" style="background:#fff; border-radius:8px; padding:6px;"/>
  <div>
    <div style="font-size: 26px; font-weight: 700; line-height: 1.2;">{title}{t}</div>
    <div style="font-size: 14px; opacity: 0.8; margin-top: 4px;">{sub}</div>
  </div>
</div>"""


def learn(text, head="このノートブックで学ぶこと"):
    return f"""<div style="background: #eaf3fb; border-radius: 8px; padding: 18px 22px; margin: 0 0 20px 0;">
  <div style="font-weight: 700; color: #1565c0; font-size: 1.05em; margin-bottom: 6px;">{head}</div>
  <div style="color: #333; line-height: 1.7;">{text}</div>
</div>"""


def cards(items):
    n = len(items)
    cells = "".join(f"""
  <div style="border: 1px solid #d5e0ec; border-top: 3px solid #1565c0; border-radius: 8px; padding: 18px; text-align: center; background:#fff;">
    <div style="display:inline-block; width:34px; height:34px; line-height:34px; border-radius:8px; background:#1565c0; color:#fff; font-weight:700; margin-bottom:10px;">{i}</div>
    <div style="font-weight:700; color:#1a2744; font-size:1.05em;">{t}</div>
    <div style="color:#667; font-size:0.9em; margin-top:4px;">{d}</div>
  </div>""" for i, (t, d) in enumerate(items, 1))
    return f'<div style="display: grid; grid-template-columns: repeat({n}, 1fr); gap: 16px; margin: 20px 0;">{cells}\n</div>'


def callout(kind, head, body):
    e, b, bg, tc = CALLOUT[kind]
    return f"""<div style="border-left: 4px solid {b}; background: {bg}; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
  <div style="display: flex; align-items: flex-start; gap: 12px;">
    <span style="font-size: 24px;">{e}</span>
    <div>
      <strong style="color: {tc}; font-size: 1.1em;">{head}</strong>
      <div style="margin: 8px 0 0 0; color: #333; line-height: 1.7;">{body}</div>
    </div>
  </div>
</div>"""


def step(n, title, text=""):
    t = f'<div style="color:#444; margin-top:6px; line-height:1.7;">{text}</div>' if text else ""
    return f"""<div style="border-left: 5px solid #FF3621; padding: 6px 0 6px 14px; margin: 24px 0 8px 0;">
  <div style="font-size: 20px; font-weight: 700; color: #1a2744;">STEP {n}　{title}</div>{t}
</div>"""


def prompt(text, head="Genie Code に送る指示"):
    """Genie Code に貼り付ける指示文。コピーしやすいよう等幅の枠に入れる。"""
    return f"""<div style="border: 2px solid #7b1fa2; border-radius: 8px; margin: 12px 0; overflow: hidden;">
  <div style="background: #7b1fa2; color: #fff; padding: 6px 14px; font-weight: 700;">✨ {head}（そのままコピーして送る）</div>
  <pre style="margin: 0; padding: 14px 16px; background: #faf5fc; white-space: pre-wrap; font-size: 14px; line-height: 1.7; color: #222;">{_html.escape(text)}</pre>
</div>"""


def fallback(nb, step_no):
    return callout("warn", "うまくいかないとき",
                   f"Genie Code に直してもらうのを2〜3回試しても動かないときは、<b>正解/{nb}</b> の <b>STEP {step_no}</b> のセルを実行してください。"
                   "同じ名前のテーブルを作るので、そのまま次のステップに進めます。")


def mermaid(src):
    return f"""<div class="mermaid">
{src.strip()}
</div>
<script type="module">
import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs";
mermaid.initialize({{ startOnLoad: true, theme: "default" }});
</script>"""


def table(head, rows):
    th = "".join(f'<th style="padding:8px 10px; text-align:left; border:1px solid #c9d3df;">{h}</th>' for h in head)
    tr = "".join("<tr>" + "".join(f'<td style="padding:8px 10px; border:1px solid #c9d3df; vertical-align:top;">{c}</td>' for c in r) + "</tr>" for r in rows)
    return f'<table style="border-collapse:collapse; width:100%; font-size:0.92em; margin:8px 0;"><tr style="background:#1a2744; color:#fff;">{th}</tr>{tr}</table>'


def notebook(cells):
    return "# Databricks notebook source\n" + SEP.join(cells) + "\n"
