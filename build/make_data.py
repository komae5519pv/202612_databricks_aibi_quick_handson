"""外食版 AI/BI ハンズオンのサンプルデータ（架空の外食チェーン「ブリックスダイニング」）を作る。

data/csv/  : stores.csv（店舗マスタ）/ menus.csv（メニューマスタ）/ members.csv（会員マスタ）
             orders.csv（注文ヘッダー）/ order_items.csv（注文明細）
data/pdf/  : 店舗の月次報告（24店舗 × 2026年9〜11月 = 72本）。お客様の声はここにだけ入れる

データには分析のシナリオを5つ仕込んである（README の「分析のシナリオ」と同じ）。
  S1 麺屋ぶりっく 新宿西口店：10月から昼の客数が落ちた（昼のスタッフ不足で提供が遅い）
  S2 ぶりっく食堂 梅田店　　：10月から客単価が落ちた（小鉢セットの中身を変えて付けない人が増えた）
  S3 濃厚担々麺（10/1発売）　：全体では好調。秋葉原店・京都四条店だけ11月に落ちた（量・辛さへの不満）
  S4 麺屋ぶりっくのデリバリー：10月に減り、11/10の容器変更で戻った（麺がのびる・スープがこぼれる）
  S5 BRICKS CAFE 博多駅前店 ：11月にゴールド会員の来店が減った（近くに競合カフェが開店）
PDF は HTML を Chrome のヘッドレス印刷で作る（日本語フォントはヒラギノ）。
"""
import csv, os, random, subprocess, tempfile, datetime as dt
from collections import defaultdict

random.seed(20261224)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
START, END = dt.date(2026, 8, 1), dt.date(2026, 11, 30)
REPORT_MONTHS = ["2026-09", "2026-10", "2026-11"]

# ------------------------------------------------------------------ 店舗マスタ
# (store_id, 店舗名, ブランド, 都道府県, 立地, 席数, 開店日, デリバリー対応, 1日の注文数の目安)
STORES = [
    ("S01", "ぶりっく食堂 渋谷駅前店", "ぶりっく食堂", "東京都", "駅前", 48, "2019-04-01", True, 46),
    ("S02", "ぶりっく食堂 新宿東口店", "ぶりっく食堂", "東京都", "駅前", 52, "2018-10-01", True, 50),
    ("S03", "ぶりっく食堂 池袋西口店", "ぶりっく食堂", "東京都", "駅前", 44, "2020-07-01", True, 40),
    ("S04", "ぶりっく食堂 横浜西口店", "ぶりっく食堂", "神奈川県", "駅前", 46, "2021-03-01", True, 38),
    ("S05", "ぶりっく食堂 大宮店", "ぶりっく食堂", "埼玉県", "商業施設", 40, "2022-04-01", False, 32),
    ("S06", "ぶりっく食堂 梅田店", "ぶりっく食堂", "大阪府", "駅前", 50, "2019-09-01", True, 46),
    ("S07", "ぶりっく食堂 なんば店", "ぶりっく食堂", "大阪府", "商業施設", 42, "2021-11-01", False, 36),
    ("S08", "ぶりっく食堂 名古屋駅前店", "ぶりっく食堂", "愛知県", "駅前", 46, "2020-02-01", True, 38),
    ("S09", "ぶりっく食堂 町田ロードサイド店", "ぶりっく食堂", "東京都", "ロードサイド", 60, "2023-06-01", False, 30),
    ("S10", "ぶりっく食堂 仙台駅前店", "ぶりっく食堂", "宮城県", "駅前", 40, "2026-04-15", False, 28),
    ("S11", "麺屋ぶりっく 新宿西口店", "麺屋ぶりっく", "東京都", "駅前", 30, "2018-06-01", True, 70),
    ("S12", "麺屋ぶりっく 秋葉原店", "麺屋ぶりっく", "東京都", "駅前", 26, "2019-12-01", True, 62),
    ("S13", "麺屋ぶりっく 川崎店", "麺屋ぶりっく", "神奈川県", "駅前", 24, "2020-10-01", True, 52),
    ("S14", "麺屋ぶりっく 船橋店", "麺屋ぶりっく", "千葉県", "ロードサイド", 34, "2026-05-01", True, 40),
    ("S15", "麺屋ぶりっく 京都四条店", "麺屋ぶりっく", "京都府", "駅前", 24, "2021-04-01", True, 50),
    ("S16", "麺屋ぶりっく 天神店", "麺屋ぶりっく", "福岡県", "商業施設", 28, "2022-08-01", True, 48),
    ("S17", "麺屋ぶりっく 名古屋栄店", "麺屋ぶりっく", "愛知県", "駅前", 26, "2021-09-01", True, 50),
    ("S18", "麺屋ぶりっく 札幌すすきの店", "麺屋ぶりっく", "北海道", "駅前", 28, "2023-02-01", True, 46),
    ("S19", "BRICKS CAFE 表参道店", "BRICKS CAFE", "東京都", "路面", 40, "2019-03-01", False, 44),
    ("S20", "BRICKS CAFE 吉祥寺店", "BRICKS CAFE", "東京都", "駅前", 36, "2020-05-01", False, 38),
    ("S21", "BRICKS CAFE 二子玉川店", "BRICKS CAFE", "東京都", "商業施設", 44, "2026-06-01", False, 34),
    ("S22", "BRICKS CAFE 心斎橋店", "BRICKS CAFE", "大阪府", "路面", 38, "2021-07-01", False, 36),
    ("S23", "BRICKS CAFE 博多駅前店", "BRICKS CAFE", "福岡県", "駅前", 42, "2020-11-01", False, 40),
    ("S24", "BRICKS CAFE 名古屋栄店", "BRICKS CAFE", "愛知県", "商業施設", 36, "2022-03-01", False, 32),
]
AREA = {"東京都": "関東", "神奈川県": "関東", "埼玉県": "関東", "千葉県": "関東", "大阪府": "関西", "京都府": "関西",
        "愛知県": "中部", "宮城県": "東北", "北海道": "北海道", "福岡県": "九州"}

# ------------------------------------------------------------------ メニューマスタ
# (menu_id, メニュー名, ブランド, 分類, 価格, 原価, 発売日, 期間限定)
MENUS = [
    ("M101", "唐揚げ定食", "ぶりっく食堂", "定食", 980, 330, "2018-10-01", False),
    ("M102", "生姜焼き定食", "ぶりっく食堂", "定食", 950, 320, "2018-10-01", False),
    ("M103", "さば塩焼き定食", "ぶりっく食堂", "定食", 1050, 380, "2018-10-01", False),
    ("M104", "チキン南蛮定食", "ぶりっく食堂", "定食", 1080, 360, "2020-04-01", False),
    ("M105", "日替わり定食", "ぶりっく食堂", "定食", 880, 320, "2018-10-01", False),
    ("M106", "ミックスフライ定食", "ぶりっく食堂", "定食", 1180, 420, "2021-09-01", False),
    ("M111", "小鉢セット", "ぶりっく食堂", "セット追加", 200, 70, "2018-10-01", False),
    ("M112", "ポテトサラダ", "ぶりっく食堂", "サイド", 250, 80, "2018-10-01", False),
    ("M113", "唐揚げ単品（3個）", "ぶりっく食堂", "サイド", 380, 130, "2018-10-01", False),
    ("M114", "生ビール", "ぶりっく食堂", "ドリンク", 550, 160, "2018-10-01", False),
    ("M115", "ウーロン茶", "ぶりっく食堂", "ドリンク", 250, 40, "2018-10-01", False),
    ("M116", "わらび餅", "ぶりっく食堂", "デザート", 300, 90, "2022-04-01", False),
    ("M201", "醤油ラーメン", "麺屋ぶりっく", "ラーメン", 850, 260, "2018-06-01", False),
    ("M202", "味噌ラーメン", "麺屋ぶりっく", "ラーメン", 950, 300, "2018-06-01", False),
    ("M203", "豚骨ラーメン", "麺屋ぶりっく", "ラーメン", 900, 290, "2018-06-01", False),
    ("M204", "つけ麺", "麺屋ぶりっく", "ラーメン", 980, 310, "2019-04-01", False),
    ("M205", "濃厚担々麺", "麺屋ぶりっく", "ラーメン", 1080, 360, "2026-10-01", True),
    ("M211", "餃子（6個）", "麺屋ぶりっく", "サイド", 380, 110, "2018-06-01", False),
    ("M212", "半チャーハン", "麺屋ぶりっく", "サイド", 350, 100, "2018-06-01", False),
    ("M213", "味玉", "麺屋ぶりっく", "トッピング", 150, 40, "2018-06-01", False),
    ("M214", "替え玉", "麺屋ぶりっく", "トッピング", 150, 30, "2018-06-01", False),
    ("M215", "生ビール", "麺屋ぶりっく", "ドリンク", 550, 160, "2018-06-01", False),
    ("M301", "ブレンドコーヒー", "BRICKS CAFE", "ドリンク", 480, 80, "2019-03-01", False),
    ("M302", "カフェラテ", "BRICKS CAFE", "ドリンク", 580, 110, "2019-03-01", False),
    ("M303", "抹茶ラテ", "BRICKS CAFE", "ドリンク", 620, 130, "2020-05-01", False),
    ("M304", "アイスティー", "BRICKS CAFE", "ドリンク", 500, 70, "2019-03-01", False),
    ("M311", "クラブハウスサンド", "BRICKS CAFE", "フード", 1050, 340, "2019-03-01", False),
    ("M312", "パスタランチ", "BRICKS CAFE", "フード", 1280, 400, "2019-03-01", False),
    ("M313", "パンケーキ", "BRICKS CAFE", "スイーツ", 980, 260, "2019-03-01", False),
    ("M314", "チーズケーキ", "BRICKS CAFE", "スイーツ", 550, 150, "2019-03-01", False),
    ("M315", "季節のパフェ（栗）", "BRICKS CAFE", "スイーツ", 1200, 380, "2026-11-01", True),
]
M = {m[0]: m for m in MENUS}


def menu_ids(brand, cat):
    return [m[0] for m in MENUS if m[2] == brand and m[3] == cat]


# ------------------------------------------------------------------ 会員マスタ
PREF_OF_AREA = {"関東": ["東京都", "神奈川県", "埼玉県", "千葉県"], "関西": ["大阪府", "京都府", "兵庫県"],
                "中部": ["愛知県", "岐阜県"], "東北": ["宮城県"], "北海道": ["北海道"], "九州": ["福岡県", "佐賀県"]}
AGE = ["10代", "20代", "30代", "40代", "50代", "60代以上"]
AGE_W = [6, 24, 24, 20, 15, 11]


def make_members(n=9000):
    rows, home = [], {}
    store_w = [s[8] for s in STORES]
    for i in range(1, n + 1):
        mid = f"C{i:05d}"
        st = random.choices(STORES, weights=store_w)[0]
        area = AREA[st[3]]
        pref = st[3] if random.random() < 0.8 else random.choice(PREF_OF_AREA[area])
        rank = random.choices(["ゴールド", "シルバー", "レギュラー"], weights=[10, 25, 65])[0]
        reg = dt.date(2019, 1, 1) + dt.timedelta(days=random.randint(0, (dt.date(2026, 10, 31) - dt.date(2019, 1, 1)).days))
        reg = max(reg, dt.date.fromisoformat(st[6]))
        rows.append([mid, random.choice(["女性", "男性"]) if random.random() < 0.96 else "回答しない",
                     random.choices(AGE, weights=AGE_W)[0], pref, rank, reg.isoformat(),
                     random.random() < (0.85 if rank == "ゴールド" else 0.55)])
        home[mid] = (st[0], rank, reg)
    return rows, home


# ------------------------------------------------------------------ 注文
HOURS = {
    "ぶりっく食堂": {11: 10, 12: 22, 13: 14, 14: 5, 15: 2, 16: 2, 17: 5, 18: 12, 19: 14, 20: 9, 21: 5},
    "麺屋ぶりっく": {11: 11, 12: 20, 13: 13, 14: 5, 15: 3, 16: 3, 17: 5, 18: 10, 19: 12, 20: 9, 21: 6, 22: 3},
    "BRICKS CAFE": {9: 5, 10: 8, 11: 9, 12: 13, 13: 12, 14: 12, 15: 13, 16: 10, 17: 7, 18: 6, 19: 5},
}
GUESTS = {"ぶりっく食堂": [55, 30, 9, 6], "麺屋ぶりっく": [72, 22, 4, 2], "BRICKS CAFE": [38, 45, 10, 7]}
MAIN_CAT = {"ぶりっく食堂": "定食", "麺屋ぶりっく": "ラーメン", "BRICKS CAFE": None}


def channel_weights(store, day):
    brand, delivery = store[2], store[7]
    w = {"店内": 70, "テイクアウト": 12, "モバイルオーダー": 10, "デリバリー": 8 if delivery else 0}
    if brand == "BRICKS CAFE":
        w = {"店内": 80, "テイクアウト": 15, "モバイルオーダー": 5, "デリバリー": 0}
    if brand == "麺屋ぶりっく":  # S4：10/1〜11/9 は麺がのびる不満でデリバリーが減り、11/10 の容器変更で戻る
        if dt.date(2026, 10, 1) <= day < dt.date(2026, 11, 10):
            w["デリバリー"] = 4
        elif day >= dt.date(2026, 11, 10):
            w["デリバリー"] = 9
    return w


def daily_orders(store, day):
    sid, base = store[0], store[8]
    if day < dt.date.fromisoformat(store[6]):
        return 0
    f = 1.18 if day.weekday() >= 5 else 1.0
    if store[4] == "駅前" and day.weekday() >= 5:
        f = 0.95
    if store[2] == "BRICKS CAFE" and day.weekday() >= 5:
        f = 1.35
    if sid == "S21":  # 二子玉川は6月開店。立ち上がり中
        f *= 0.8 + 0.25 * min(1, (day - dt.date(2026, 8, 1)).days / 120)
    return max(0, int(random.gauss(base * f, base * 0.08)))


def hour_factor(store, day, hour):
    """S1：新宿西口店の昼（11〜14時）は10月に大きく、11月も少し落ちたまま。"""
    if store[0] == "S11" and 11 <= hour <= 14:
        if day.month == 10:
            return 0.68
        if day.month == 11:
            return 0.82
    return 1.0


def pick_member(store, day, members_by_store, gold_by_store):
    """会員の注文は約55%。S5：博多駅前店は11月にゴールド会員の来店が減る。"""
    if random.random() > 0.55:
        return ""
    sid = store[0]
    pool, gold = members_by_store[sid], gold_by_store[sid]
    if gold and random.random() < 0.38:  # ゴールド会員はよく来る
        if sid == "S23" and day.month == 11 and random.random() < 0.6:
            return random.choice(pool)  # 来なかったゴールド会員の分は、ほかの会員に置き換わる
        return random.choice(gold)
    return random.choice(pool)


def make_items(store, day, guests):
    brand, sid = store[2], store[0]
    items = []
    for _ in range(guests):
        if brand == "ぶりっく食堂":
            items.append(random.choices(menu_ids(brand, "定食"), weights=[22, 18, 12, 14, 20, 14])[0])
            kobachi = 0.46
            if sid == "S06" and day >= dt.date(2026, 10, 1):  # S2：梅田店は小鉢セットの中身を変えて付ける人が減った
                kobachi = 0.17
            if random.random() < kobachi:
                items.append("M111")
            if random.random() < (0.12 if sid != "S06" or day < dt.date(2026, 10, 1) else 0.08):
                items.append(random.choice(["M112", "M113"]))
            if random.random() < 0.18:
                items.append(random.choice(["M114", "M115"]))
            if random.random() < 0.06:
                items.append("M116")
        elif brand == "麺屋ぶりっく":
            mains, w = ["M201", "M202", "M203", "M204"], [26, 22, 30, 22]
            if day >= dt.date(2026, 10, 1):  # S3：濃厚担々麺
                share = 0.26 if day.month == 10 else 0.24
                if sid in ("S12", "S15") and day.month == 11:
                    share = 0.09
                if random.random() < share:
                    items.append("M205")
                else:
                    items.append(random.choices(mains, weights=w)[0])
            else:
                items.append(random.choices(mains, weights=w)[0])
            if random.random() < 0.34:
                items.append("M211")
            if random.random() < 0.18:
                items.append("M212")
            if random.random() < 0.22:
                items.append(random.choice(["M213", "M214"]))
            if random.random() < 0.10:
                items.append("M215")
        else:
            items.append(random.choices(["M301", "M302", "M303", "M304"], weights=[30, 32, 20, 18])[0])
            r = random.random()
            if r < 0.30:
                items.append(random.choice(["M311", "M312"]))
            if random.random() < 0.38:
                if day.month == 11 and random.random() < 0.35:
                    items.append("M315")
                else:
                    items.append(random.choice(["M313", "M314"]))
    agg = defaultdict(int)
    for mid in items:
        agg[mid] += 1
    return list(agg.items())


def make_orders(members_by_store, gold_by_store):
    orders, lines, oid = [], [], 0
    day = START
    while day <= END:
        for st in STORES:
            n = daily_orders(st, day)
            hours = HOURS[st[2]]
            for _ in range(n):
                hour = random.choices(list(hours), weights=list(hours.values()))[0]
                if random.random() > hour_factor(st, day, hour):
                    continue
                ch_w = channel_weights(st, day)
                ch = random.choices(list(ch_w), weights=list(ch_w.values()))[0]
                g = random.choices([1, 2, 3, 4], weights=GUESTS[st[2]])[0]
                if ch in ("テイクアウト", "デリバリー"):
                    g = random.choices([1, 2], weights=[70, 30])[0]
                oid += 1
                o_id = f"O{oid:07d}"
                ts = dt.datetime.combine(day, dt.time(hour, random.randint(0, 59), random.randint(0, 59)))
                its = make_items(st, day, g)
                total = 0
                for ln, (mid, q) in enumerate(its, 1):
                    price = M[mid][4]
                    lines.append([o_id, ln, mid, q, price, price * q])
                    total += price * q
                pay = random.choices(["クレジットカード", "QRコード決済", "交通系IC", "現金"], weights=[38, 27, 15, 20])[0]
                orders.append([o_id, st[0], pick_member(st, day, members_by_store, gold_by_store),
                               ts.strftime("%Y-%m-%d %H:%M:%S"), ch, g, total, pay])
        day += dt.timedelta(days=1)
    return orders, lines


# ------------------------------------------------------------------ 月次報告（PDF）
VOICE_POOL = {
    "ぶりっく食堂": [
        ("味・品質", "唐揚げが外はカリッと中はジューシーで、毎回満足している", "良い"),
        ("味・品質", "日替わり定食のおかずが日によって量が違う気がする", "悪い"),
        ("接客", "店員さんがご飯のおかわりを声かけしてくれてうれしかった", "良い"),
        ("店内環境", "昼どきはカウンターが狭く、隣の人と肘が当たる", "悪い"),
        ("価格", "この内容で1,000円前後なのはありがたい", "良い"),
        ("提供時間", "注文してから10分以内に出てきて、昼休みでも使いやすい", "良い"),
    ],
    "麺屋ぶりっく": [
        ("味・品質", "豚骨スープが濃厚で、替え玉まで頼んでしまう", "良い"),
        ("味・品質", "醤油ラーメンのスープが前より少ししょっぱく感じた", "悪い"),
        ("接客", "食券を買わなくてもモバイルオーダーで済むのが便利", "良い"),
        ("店内環境", "券売機の前が混んでいて、後ろに並びにくい", "悪い"),
        ("提供時間", "着席してすぐ出てくるので回転が早い", "良い"),
        ("価格", "餃子とのセットがお得に感じる", "良い"),
    ],
    "BRICKS CAFE": [
        ("味・品質", "パンケーキがふわふわで、写真を撮りたくなる見た目", "良い"),
        ("店内環境", "電源席が多くて仕事に使いやすい", "良い"),
        ("店内環境", "週末は満席で、入れないことが多い", "悪い"),
        ("接客", "ラテアートを毎回変えてくれるのが楽しみ", "良い"),
        ("価格", "ドリンクが少し高めだが、居心地を考えると納得", "良い"),
        ("提供時間", "パスタランチは出てくるまで15分ほど待った", "悪い"),
    ],
}

# シナリオの店舗・月だけに入れる声と出来事（店舗ID, 月）→ (声のリスト, 出来事, 来月の取り組み)
SCENARIO = {
    ("S11", "2026-10"): ([("提供時間", "昼の時間帯は注文してから20分近く待った。昼休みに間に合わない", "悪い", 14),
                          ("提供時間", "12時台は行列が店の外まで伸びていて、あきらめて別の店に行った", "悪い", 9),
                          ("接客", "店員さんが少なくて、水のおかわりを頼みにくかった", "悪い", 6)],
                         "10月初めに昼の時間帯のアルバイト2名が退職し、11〜14時のスタッフが4名から2名になった。昼のピーク時の提供時間が平均8分から約17分に延びた。",
                         "昼の時間帯のアルバイトを2名採用予定。11月中旬からの勤務を目指す。"),
    ("S11", "2026-11"): ([("提供時間", "前より昼の待ち時間が短くなったが、まだ少し待つ", "悪い", 6),
                          ("接客", "新しいスタッフさんが丁寧に案内してくれた", "良い", 4)],
                         "11月18日から昼のアルバイト1名が勤務開始。昼の提供時間は平均12分まで戻ったが、10月以前の水準には届いていない。",
                         "12月にもう1名の採用を進め、昼の提供時間を10分以内に戻す。"),
    ("S06", "2026-10"): ([("価格", "小鉢セットの中身が冷奴だけになって、200円払う気がしなくなった", "悪い", 11),
                          ("味・品質", "小鉢が前は2品だったのに1品に減って寂しい", "悪い", 8),
                          ("味・品質", "定食そのものの味は変わらずおいしい", "良い", 7)],
                         "原価の見直しのため、10月1日から梅田店で小鉢セットの内容を2品から1品（冷奴のみ）に変更した（試験導入）。小鉢セットを付けるお客様が目に見えて減った。",
                         "小鉢セットの内容を元の2品に戻すか、価格を下げるかを本部と相談する。"),
    ("S06", "2026-11"): ([("価格", "小鉢セットは頼まなくなった。定食だけで十分", "悪い", 9),
                          ("味・品質", "生姜焼きのタレがご飯に合う", "良い", 5)],
                         "小鉢セットの内容は1品のまま。付けるお客様の割合は10月と同じく低いまま。本部の判断待ち。",
                         "12月から小鉢セットを2品に戻す方向で本部と調整中。"),
    ("S12", "2026-11"): ([("味・品質", "濃厚担々麺、発売直後より麺の量が減ったように感じる", "悪い", 10),
                          ("味・品質", "担々麺は辛さが物足りない。もっと辛くできるようにしてほしい", "悪い", 7),
                          ("価格", "担々麺の1,080円は量を考えると高い", "悪い", 5)],
                         "濃厚担々麺の注文が10月に比べて大きく減った。麺の量と辛さへの不満の声が続いている。",
                         "辛さを選べる仕組み（辛さ増し）を本部に提案する。"),
    ("S15", "2026-11"): ([("味・品質", "濃厚担々麺はおいしいが、量が少なくて足りない", "悪い", 8),
                          ("味・品質", "担々麺の辛さが控えめで、期待していたほどではない", "悪い", 6),
                          ("接客", "観光客にも英語のメニューを出してくれて助かった", "良い", 4)],
                         "濃厚担々麺は発売月の10月はよく出たが、11月に入って注文が減った。リピートのお客様が少ない。",
                         "担々麺の麺の量を見直すよう本部に相談する。"),
    ("S23", "2026-11"): ([("価格", "駅ビルにできた新しいカフェの方がポイント還元が多い", "悪い", 8),
                          ("店内環境", "新しいカフェができてから、こちらは空いていて入りやすくなった", "良い", 4),
                          ("接客", "常連なのに、最近はスタンプカードの案内がない", "悪い", 3)],
                         "11月1日に駅ビル内に競合のカフェチェーンが開店した。よく来ていたゴールド会員のお客様の来店が減っている。",
                         "ゴールド会員向けの限定メニューや、ポイント2倍デーを本部に提案する。"),
}
NOODLE_DELIVERY = {  # S4：麺屋ぶりっくの全店（デリバリー対応）
    "2026-10": ([("デリバリー", "デリバリーで届いたラーメンの麺がのびていた", "悪い", None),
                 ("デリバリー", "デリバリーの容器からスープがこぼれて袋がびしょびしょだった", "悪い", None)],
                "デリバリーで「麺がのびる」「スープがこぼれる」という声が続き、デリバリーの注文が減った。"),
    "2026-11": ([("デリバリー", "麺とスープが別の容器になって、家でもおいしく食べられた", "良い", None)],
                "11月10日から、デリバリーの容器を麺とスープの別容器に変更した（全店）。変更後はデリバリーの注文が戻ってきている。"),
}
TANTAN_GOOD = ("味・品質", "濃厚担々麺のごまの香りがよく、また食べたい", "良い")
PARFAIT = ("味・品質", "季節のパフェ（栗）が見た目もかわいくておいしかった", "良い")


def monthly_stats(orders):
    """店舗×月の客数（来店人数）と注文件数。報告の「前月と比べて」の文をデータと合わせるために使う。"""
    s = defaultdict(lambda: [0, 0, 0])
    for o in orders:
        k = (o[1], o[3][:7])
        s[k][0] += 1
        s[k][1] += o[5]
        s[k][2] += o[6]
    return s


def trend(cur, prev):
    r = cur / prev - 1
    if r <= -0.07:
        return "前月より減った"
    if r >= 0.07:
        return "前月より増えた"
    return "前月とほぼ同じ"


CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: 'Hiragino Kaku Gothic ProN', 'Hiragino Sans', sans-serif; font-size: 10.5pt; color: #222; line-height: 1.75; }
h1 { font-size: 17pt; border-bottom: 3px solid #c0504d; padding-bottom: 6px; margin: 0 0 4px 0; }
h2 { font-size: 12pt; color: #7a2e2c; border-left: 5px solid #c0504d; padding-left: 8px; margin: 18px 0 6px 0; }
.sub { color: #666; font-size: 9.5pt; margin-bottom: 12px; }
table { border-collapse: collapse; width: 100%; margin: 6px 0; font-size: 10pt; }
th, td { border: 1px solid #bbb; padding: 5px 8px; text-align: left; vertical-align: top; }
th { background: #f3e3e2; }
.foot { margin-top: 22px; font-size: 8.5pt; color: #999; border-top: 1px solid #ddd; padding-top: 6px; }
"""


def report_html(store, month, stats):
    sid, name, brand = store[0], store[1], store[2]
    y, m = month.split("-")
    prev = f"{y}-{int(m) - 1:02d}"
    cur, pv = stats[(sid, month)], stats[(sid, prev)]
    guests_t = trend(cur[1], pv[1]) if pv[1] else "比較できる前月のデータがない"
    unit_cur, unit_prev = cur[2] / cur[1], (pv[2] / pv[1] if pv[1] else None)
    unit_t = trend(unit_cur, unit_prev) if unit_prev else "比較できる前月のデータがない"

    rnd = random.Random(f"{sid}{month}")
    voices = []
    for cat, text, pn in rnd.sample(VOICE_POOL[brand], 3):
        voices.append((cat, text, pn, rnd.randint(2, 7)))
    events = "特に大きな出来事はなかった。"
    plan = "引き続き、昼のピーク時の提供時間と店内の清潔さを保つ。"
    if brand == "麺屋ぶりっく" and month in NOODLE_DELIVERY:
        vs, ev = NOODLE_DELIVERY[month]
        voices = [(c, t, p, rnd.randint(4, 9)) for c, t, p, _ in vs] + voices[:2]
        events = ev
        plan = "デリバリーの評価（星の数）とコメントを毎週確認する。" if month == "2026-11" else "本部と相談し、デリバリーの容器の変更を急ぐ。"
    if brand == "麺屋ぶりっく" and month in ("2026-10", "2026-11") and sid not in ("S12", "S15"):
        voices.append((TANTAN_GOOD[0], TANTAN_GOOD[1], TANTAN_GOOD[2], rnd.randint(5, 12)))
    if brand == "麺屋ぶりっく" and month == "2026-10" and sid in ("S12", "S15"):
        voices.append((TANTAN_GOOD[0], TANTAN_GOOD[1], TANTAN_GOOD[2], rnd.randint(6, 10)))
    if brand == "BRICKS CAFE" and month == "2026-11":
        voices.append((PARFAIT[0], PARFAIT[1], PARFAIT[2], rnd.randint(5, 11)))
    if (sid, month) in SCENARIO:
        vs, ev, pl = SCENARIO[(sid, month)]
        voices = list(vs) + voices[:2]
        events = ev if events.startswith("特に") else ev + "\n" + events
        plan = pl
    if month == "2026-09" and brand != "BRICKS CAFE" and sid not in ("S10", "S14"):
        events = "9月は大きな出来事はなかった。残暑で、冷たいドリンクの注文が多かった。"

    rows = "".join(f"<tr><td>{c}</td><td>{t}</td><td>{p}</td><td>{n}件</td></tr>" for c, t, p, n in voices)
    ev_html = "".join(f"<p>{e}</p>" for e in events.split("\n"))
    body = f"""
<h1>店舗 月次報告　{int(y)}年{int(m)}月</h1>
<div class="sub">店舗：{name}（店舗ID {sid}）　ブランド：{brand}　作成：店長　提出先：ブリックスダイニング 営業本部</div>
<h2>1. 今月の概況</h2>
<p>来店客数は{guests_t}。お客様1人あたりの金額は{unit_t}。</p>
<h2>2. お客様の声（店頭アンケート・口コミサイト・アプリのレビューから）</h2>
<table><tr><th>分類</th><th>お客様の声（要約）</th><th>評価</th><th>件数</th></tr>{rows}</table>
<h2>3. 今月の出来事</h2>
{ev_html}
<h2>4. 来月の取り組み</h2>
<p>{plan}</p>
<div class="foot">ハンズオン用のサンプル資料　ブリックスダイニング株式会社は架空の会社です</div>
"""
    return f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"


def to_pdf(html, out):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html)
        src = f.name
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", f"file://{src}"], check=True, capture_output=True)
    os.remove(src)


def write_csv(name, header, rows):
    with open(f"{ROOT}/csv/{name}", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    os.makedirs(f"{ROOT}/csv", exist_ok=True)
    os.makedirs(f"{ROOT}/pdf", exist_ok=True)
    members, home = make_members()
    by_store, gold = defaultdict(list), defaultdict(list)
    for mid, (sid, rank, reg) in home.items():
        by_store[sid].append(mid)
        if rank == "ゴールド":
            gold[sid].append(mid)
    orders, lines = make_orders(by_store, gold)

    write_csv("stores.csv", ["store_id", "store_name", "brand", "prefecture", "area", "location_type", "seats", "open_date", "delivery_available"],
              [[s[0], s[1], s[2], s[3], AREA[s[3]], s[4], s[5], s[6], s[7]] for s in STORES])
    write_csv("menus.csv", ["menu_id", "menu_name", "brand", "category", "price", "cost", "launch_date", "is_limited"],
              [list(m) for m in MENUS])
    write_csv("members.csv", ["member_id", "gender", "age_group", "prefecture", "member_rank", "registered_date", "app_registered"], members)
    write_csv("orders.csv", ["order_id", "store_id", "member_id", "order_datetime", "channel", "guests", "total_amount", "payment_method"], orders)
    write_csv("order_items.csv", ["order_id", "line_no", "menu_id", "quantity", "unit_price", "amount"], lines)

    stats = monthly_stats(orders)
    for st in STORES:
        for month in REPORT_MONTHS:
            if (st[0], month) not in stats:
                continue
            to_pdf(report_html(st, month, stats), f"{ROOT}/pdf/monthly_report_{month}_{st[0]}.pdf")
    print(f"orders={len(orders)} lines={len(lines)} members={len(members)} pdf={len(os.listdir(ROOT + '/pdf'))}")


if __name__ == "__main__":
    main()
