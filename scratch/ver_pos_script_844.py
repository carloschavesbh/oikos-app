with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(840, min(865, len(lines))):
    print(f"{i+1}: {lines[i].rstrip()}")

