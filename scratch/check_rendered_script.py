import urllib.request
import subprocess

res = urllib.request.urlopen("http://127.0.0.1:8000/lancamentos")
html = res.read().decode("utf-8")

pos = html.find("function abrirModalTransacaoGlobal")
start_script = html.rfind("<script", 0, pos)
end_script = html.find("</script>", pos)

print(f"Script tag de {start_script} a {end_script}")
# pega o conteúdo interno
inner = html[html.find(">", start_script)+1:end_script]

with open("scratch/rendered_script.js", "w", encoding="utf-8") as f:
    f.write(inner)

proc = subprocess.run(["node", "--check", "scratch/rendered_script.js"], capture_output=True, text=True)
print("Node returncode:", proc.returncode)
print("Node stdout:", proc.stdout)
print("Node stderr:", proc.stderr)

