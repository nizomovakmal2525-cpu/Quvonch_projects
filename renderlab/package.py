from pathlib import Path
import zipfile
root=Path(__file__).resolve().parent
def package(suffix):
    with zipfile.ZipFile(root/f'Quvonch-Render{suffix}.zip','w',zipfile.ZIP_DEFLATED) as z:
        if suffix:
            z.writestr('D-drive.txt',r'D:\QuvonchRender\Agent')
        for name in ('agent.py','pro.py','gravity.py','render.py','shots.json','media.pem','Start.cmd','README.md'):
            if name.endswith('.cmd'):
                z.writestr(name,(root/name).read_text().replace('\n','\r\n'))
            else:
                z.write(root/name,name)
        z.writestr('QuvonchGravity.lua',(root/'RobloxStudio.lua').read_text().replace('__SHOTS__',(root/'shots.json').read_text()))

package('')
package('-D')
