#!/usr/bin/env python3
"""各回のページの「今日のリンク」欄を links.json から生成する。

学生が Moodle を探しにいかなくて済むように、提出先・小テスト・ノートブック・
配布データへのリンクを、各回のページの先頭に置く。

使い方:
    python3 build_links.py          # docs/weekNN.md のマーカー間を書き換える
マーカー:
    <!-- LINKS:START --> ... <!-- LINKS:END -->
"""
from __future__ import annotations
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).parent
DOCS = HERE / "docs"
CFG = json.loads((HERE / "links.json").read_text(encoding="utf-8"))

LABELS = [
    # ── 授業サイト側（できるだけこちらに集約する）──
    # 🔴 AIのリンクはクラス別（ai_gC / ai_sB）。第6〜11回は回ごとにクラスで条件が逆になるため、
    #    共通の1欄にすると、素のCopilotのクラスにもガイド付きのリンクが見えてしまう。
    ("notebook",  "📓 ノートブックを開く（Colab）"),
    ("sample",    "🧩 授業で作る見本（デモで使ったノートブック）"),
    ("data",      "📊 練習用データの説明"),
    ("material",  "📄 今日の資料"),
    # 🔴 2026-12-14：発表資料の置き場（OneDrive）のリンクはサイトに出さない。
    #    サイトは学外からも見えるため、Moodleの各コースに置いた。drive は空のままにする。
    ("drive",     "📂 発表資料の置き場（OneDrive・班ごとのフォルダ）"),
    ("material2", "📊 同じ課題をExcelでやると（手数の比較）"),
    ("excel",     "📊 同じ概念をExcelではどう扱うか（補習・成績には入りません）"),
    ("video_simpson", "🎬 動画：シンプソンのパラドックス（1分31秒）"),
    ("video_process", "🎬 動画：過程を残す作業が、別の仕事になる（1分20秒）"),
    ("drill",     "🎯 ドリル"),
    ("format",    "🧾 課題の書式"),
    ("form",      "🗳 フォームに入力する"),
    ("ai_gC",     "🤖 今日使うAI（木3・グC）"),
    ("ai_sB",     "🤖 今日使うAI（金3・社B）"),
    # ── Moodle側（提出と測定だけ。資料は置かない）──
    ("pre_gC",    "⏱ 冒頭テスト（木3・グC）"),
    ("pre_sB",    "⏱ 冒頭テスト（金3・社B）"),
    ("submit_gC", "📝 課題を提出する（木3・グC）"),
    ("submit_sB", "📝 課題を提出する（金3・社B）"),
    ("quiz_gC",   "✅ ふりかえりテスト（木3・グC）"),
    ("quiz_sB",   "✅ ふりかえりテスト（金3・社B）"),
]

# 🔴 冒頭テスト・ふりかえりテストは成績に入らない（添付7「これは授業？研究？」／IRB 16-(c)）。
#    リンクの横に書いておかないと、学生は小テストを成績だと思う。
NOTES = {
    "drive":   "**ここに置いたものが、1/7・1/8の発表で開かれます**",
    "sample":  "**写すためのものではありません。**自分のデータで書いてください",
    "pre_gC":  "**成績には入りません**",
    "pre_sB":  "**成績には入りません**",
    "quiz_gC": "**成績には入りません**",
    "quiz_sB": "**成績には入りません**",
}

# 🔴 回ごとにラベルを差し替える。第11回は新しいノートブックを作らない
#    （第10回に作った自分のコピーを開き直す）ので、「ノートブックを開く」では誤解される。
LABEL_OVERRIDES = {
    "11": {"notebook": "📓 第10回のノートブック（仕上げが途中の人だけ）"},
}

def block(week: str) -> str:
    w = CFG["weeks"].get(week, {})
    ov = LABEL_OVERRIDES.get(week, {})
    rows = []
    for key, label in LABELS:
        label = ov.get(key, label)
        url = (w.get(key) or "").strip()
        if url:
            note = NOTES.get(key)
            rows.append(f"- [{label}]({url})" + (f" … {note}" if note else ""))
        elif key in ("submit_gC", "submit_sB") and week != "14":
            rows.append(f"- {label} … 準備中")
    if not rows:
        return ""
    return "!!! info \"今日のリンク\"\n" + "\n".join("    " + r for r in rows)

def main() -> int:
    changed = 0
    for path in sorted(DOCS.glob("week*.md")):
        m = re.search(r"week(\d+)\.md$", path.name)
        if not m:
            continue
        week = str(int(m.group(1)))
        text = path.read_text(encoding="utf-8")
        if "<!-- LINKS:START -->" not in text:
            print(f"  マーカーなし: {path.name}")
            continue
        new = re.sub(
            r"<!-- LINKS:START -->.*?<!-- LINKS:END -->",
            "<!-- LINKS:START -->\n" + block(week) + "\n<!-- LINKS:END -->",
            text, flags=re.S)
        if new != text:
            path.write_text(new, encoding="utf-8")
            changed += 1
    print(f"✅ 「今日のリンク」を更新: {changed} ページ")
    return 0

if __name__ == "__main__":
    sys.exit(main())
