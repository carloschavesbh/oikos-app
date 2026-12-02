with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(564, 588):
    print(f"{i+1}: {repr(lines[i])}")

