# -*- coding: utf-8 -*-
with open("web_app.py", "r", encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        if "/pagaleve" in line:
            print(f"{i}: {line.strip()}")

