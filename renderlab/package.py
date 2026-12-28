from pathlib import Path
import zipfile
root=Path(__file__).resolve().parent
with zipfile.ZipFile(root/'Quvonch-Render.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in ('agent.py','gravity.py','render.py','shots.json','media.pem','Start.cmd','README.md'):
        z.write(root/name,name)
    z.writestr('QuvonchGravity.lua',(root/'RobloxStudio.lua').read_text().replace('__SHOTS__',(root/'shots.json').read_text()))
