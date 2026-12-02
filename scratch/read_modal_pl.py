with open('templates/pagaleve.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i, line in enumerate(lines):
    if 'id="modal-nova-pagaleve"' in line:
        for j in range(i - 2, min(len(lines), i + 130)):
            print(f"{j+1}: {lines[j].rstrip()}")
        break

