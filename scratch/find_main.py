with open("templates/base.html", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if "<aside" in l or "<main" in l or "id=\"main" in l:
        print(f"{i+1}: {l.strip()[:100]}")

