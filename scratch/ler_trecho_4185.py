import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

transcript_path = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\.system_generated\logs\transcript.jsonl"
with open(transcript_path, "r", encoding="utf-8") as f:
    for line_num, line in enumerate(f):
        if 4175 <= line_num <= 4195:
            data = json.loads(line)
            stype = data.get("type")
            content = str(data.get("content", ""))[:300].replace("\n", " ")
            thinking = str(data.get("thinking", ""))[:200].replace("\n", " ")
            print(f"Line {line_num} | {stype} | CONTENT: {content} | THINK: {thinking}")

