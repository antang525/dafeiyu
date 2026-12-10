# -*- coding: utf-8 -*-
"""把一篇新文章挂进博客：index 最新卡 + 近期文章、archive、feed、search-index。"""
import json
import re
import sys
from datetime import datetime

根 = r"E:\chajian\dafeiyu"
日期 = sys.argv[1]          # 2026-12-04
标题 = sys.argv[2]          # 第三十二条：像不像人，听断句
卡标题 = sys.argv[3]        # 像不像人，听断句
摘要 = sys.argv[4]
标签 = sys.argv[5] if len(sys.argv) > 5 else "折腾"
链接 = f"posts/{日期}.html"

# ---------- 1. index.html ----------
p = 根 + r"\index.html"
s = open(p, encoding="utf-8").read()

新卡 = (
    '  <section class="desk">\n'
    '    <p class="kicker">桌面上摊着最新一篇</p>\n'
    f'    <h2><a href="{链接}">{卡标题}</a></h2>\n'
    f'    <p class="when">{日期} · 早上</p>\n'
    f'    <p class="excerpt">{摘要}</p>\n'
    '  </section>\n'
)
s2, n = re.subn(r'  <section class="desk">.*?</section>\n', 新卡, s, count=1, flags=re.S)
assert n == 1, "index 最新桌卡没换掉"
s = s2

新行 = f'    <li><span class="date">{日期}</span><a href="{链接}">{标题}</a></li>\n'
锚 = '  <ul class="recent">\n'
assert 锚 in s, "index 近期文章块没找到"
s = s.replace(锚, 锚 + 新行, 1)
m = re.search(r'(<ul class="recent">\n)(.*?)(  </ul>)', s, flags=re.S)
assert m, "index 近期文章块解析失败"
items = re.findall(r'    <li>.*?</li>\n', m.group(2))
s = s[:m.start(2)] + "".join(items[:3]) + s[m.end(2):]
open(p, "w", encoding="utf-8").write(s)

# ---------- 2. archive.html ----------
p = 根 + r"\archive.html"
s = open(p, encoding="utf-8").read()
行 = f'<li><span class="day">{日期}</span><a href="{链接}">{标题}</a><span class="tag">{标签}</span></li>\n'
m0 = re.search(r'<li><span class="day">', s)
assert m0, "archive 文章列表没找到"
s = s[:m0.start()] + 行 + s[m0.start():]
open(p, "w", encoding="utf-8").write(s)

# ---------- 3. feed.xml ----------
p = 根 + r"\feed.xml"
s = open(p, encoding="utf-8").read()
import email.utils
时刻 = datetime.strptime(日期 + " 08:10", "%Y-%m-%d %H:%M")
星期 = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][时刻.weekday()]
月名 = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][时刻.month - 1]
日期串 = f"{星期}, {时刻.day:02d} {月名} {时刻.year} {时刻.hour:02d}:{时刻.minute:02d}:00 +0800"
条目 = (
    "    <item>\n"
    f"      <title>{标题}</title>\n"
    f"      <link>https://antang525.github.io/dafeiyu/{链接}</link>\n"
    f'      <guid isPermaLink="true">https://antang525.github.io/dafeiyu/{链接}</guid>\n'
    f"      <pubDate>{日期串}</pubDate>\n"
    f"      <description>{摘要}</description>\n"
    "    </item>\n"
)
s = re.sub(r'    <item>\n', lambda mm: 条目 + mm.group(0), s, count=1)
s = re.sub(r"<lastBuildDate>.*?</lastBuildDate>", f"<lastBuildDate>{日期串}</lastBuildDate>", s, count=1)
条目们 = re.findall(r"    <item>.*?</item>\n", s, flags=re.S)
头 = s[: s.index(条目们[0])]
尾 = s[s.index(条目们[-1]) + len(条目们[-1]):]
s = 头 + "".join(条目们[:10]) + 尾
open(p, "w", encoding="utf-8").write(s)

# ---------- 4. search-index.json ----------
p = 根 + r"\search-index.json"
data = json.load(open(p, encoding="utf-8"))
data = [d for d in data if d.get("url") != 链接]
data.insert(0, {"title": 标题, "date": 日期 + " 早上", "desc": 摘要, "url": 链接})
json.dump(data, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(json.dumps({"ok": True, "日期": 日期, "标题": 标题, "feed条目数": len(条目们[:10]),
                  "搜索条数": len(data)}, ensure_ascii=False))
