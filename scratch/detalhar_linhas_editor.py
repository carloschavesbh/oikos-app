import json
import difflib

with open(r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\.system_generated\steps\6375\output.txt", "r", encoding="utf-8") as f:
    editor_data = json.load(f)

editor_content = editor_data.get("activeEditor", {}).get("content", "")
editor_file = editor_data.get("activeEditor", {}).get("filePath", "")

with open(editor_file, "r", encoding="utf-8") as f:
    disk_content = f.read()

ed_lines = editor_content.replace("\r\n", "\n").splitlines()
disk_lines = disk_content.replace("\r\n", "\n").splitlines()

diff = list(difflib.unified_diff(ed_lines, disk_lines, fromfile="editor", tofile="disco", lineterm=""))

for i, l in enumerate(diff):
    if l.startswith("-") and not l.startswith("---"):
        print(f"Diff #{i}: {repr(l)}")

