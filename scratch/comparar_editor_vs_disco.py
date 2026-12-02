import json
import difflib

# Lê o JSON retornado por get_active_editor_context
with open(r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\.system_generated\steps\6375\output.txt", "r", encoding="utf-8") as f:
    editor_data = json.load(f)

editor_content = editor_data.get("activeEditor", {}).get("content", "")
editor_file = editor_data.get("activeEditor", {}).get("filePath", "")

print(f"Arquivo ativo no editor: {editor_file}")
print(f"Tamanho do conteúdo no editor: {len(editor_content)} caracteres ({len(editor_content.splitlines())} linhas)")

# Lê o arquivo no disco
with open(editor_file, "r", encoding="utf-8") as f:
    disk_content = f.read()

print(f"Tamanho do conteúdo no disco: {len(disk_content)} caracteres ({len(disk_content.splitlines())} linhas)")

# Normalizar quebras de linha para comparação
ed_lines = editor_content.replace("\r\n", "\n").splitlines()
disk_lines = disk_content.replace("\r\n", "\n").splitlines()

# Diferenças
diff = list(difflib.unified_diff(ed_lines, disk_lines, fromfile="editor", tofile="disco", lineterm=""))
print(f"\nTotal de linhas de diferença: {len(diff)}")

# Mostrar resumo das diferenças
adicionadas_disco = [l for l in diff if l.startswith("+") and not l.startswith("+++")]
removidas_editor = [l for l in diff if l.startswith("-") and not l.startswith("---")]

print(f"Linhas no disco que NÃO estão no editor: {len(adicionadas_disco)}")
print(f"Linhas no editor que NÃO estão no disco: {len(removidas_editor)}")

if len(removidas_editor) > 0:
    print("\n--- Linhas presentes APENAS no editor (possível edição manual do usuário): ---")
    for l in removidas_editor[:20]:
        print("  ", l)
else:
    print("\nO editor NÃO possui NENHUMA linha exclusiva! Todas as linhas do editor já estão no disco ou foram atualizadas.")

