# -*- coding: utf-8 -*-
"""Modrinth markdown eats `~` as subscript markup. Replace range tildes:
EN section -> en dash, ZH section -> full-width tilde. Inline-code spans restored."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "MODRINTH.md")

content = open(path, encoding="utf-8").read()
en_start = content.index("## ✦ English")
zh_start = content.index("## ✦ 中文")
head, en, zh = content[:en_start], content[en_start:zh_start], content[zh_start:]

en = en.replace(" ~ ", " – ").replace("~", "–")
zh = zh.replace(" ~ ", " ～ ").replace("~", "～")

# restore command ranges inside inline code (renders literally, no markdown issue)
en = en.replace("<0–99>", "<0~99>")
zh = zh.replace("<0～99>", "<0~99>")

open(path, "w", encoding="utf-8", newline="\n").write(head + en + zh)
print("done")
