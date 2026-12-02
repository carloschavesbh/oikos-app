import glob, re

for fpath in glob.glob("*.py"):
    with open(fpath, "r", encoding="utf-8") as f:
        text = f.read()
    alters = re.findall(r"(ALTER TABLE [^\n;\"\']+)", text, flags=re.IGNORECASE)
    creates = re.findall(r"(CREATE TABLE IF NOT EXISTS [^\n;\"\']+)", text, flags=re.IGNORECASE)
    if alters or creates:
        print(f"=== {fpath} ===")
        for a in set(alters):
            print("  ALTER:", a.strip())
        for c in set(creates):
            print("  CREATE:", c.strip())

