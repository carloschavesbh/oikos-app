import subprocess

cmd = 'powershell -Command "Get-CimInstance Win32_Process -Filter \\"Name=\'python.exe\'\\" | Select-Object ProcessId, CommandLine"'
out = subprocess.check_output(cmd, shell=True, text=True)
print(out)

