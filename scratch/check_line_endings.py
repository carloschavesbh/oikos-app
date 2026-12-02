with open('web_app.py', 'rb') as f:
    content = f.read()

target = b"from fastapi import FastAPI, Request, HTTPException, Form, Query\r\nfrom fastapi.responses import HTMLResponse, JSONResponse, FileResponse, RedirectResponse\r\nfrom fastapi.staticfiles import StaticFiles\r\nfrom fastapi.templating import Jinja2Templates\r\n\r\nimport saldo_service\r\nimport planejamento_service"

if target in content:
    print("Found CRLF!")
else:
    target_lf = target.replace(b'\r\n', b'\n')
    if target_lf in content:
        print("Found LF!")
    else:
        print("Not found either!")

