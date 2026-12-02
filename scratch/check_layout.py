with open("templates/base.html", "r", encoding="utf-8") as f:
    text = f.read()

for i, l in enumerate(text.splitlines()[:250]):
    if "sidebar" in l or "<aside" in l or "<main" in l or "id=\"content\"" in l or "md:ml-" in l or "lg:ml-" in l:
        print(f"{i+1}: {l.strip()[:100]}")

