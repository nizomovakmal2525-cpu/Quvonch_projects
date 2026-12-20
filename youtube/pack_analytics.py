"""Package a Windows connector without any credentials."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).parent
src = root/'connect'
with ZipFile(root/'Quvonch-Analytics.zip','w',ZIP_DEFLATED) as z:
    cmd = (src/'Boshlash.cmd').read_text()
    cmd = cmd.replace('echo Google', 'if not exist "connect.py" (\n echo ZIP faylni avval toliq oching.\n pause\n exit /b 1\n)\necho Google')
    cmd = cmd.replace('-I connect.py','-I connect.py --analytics')
    z.writestr('Boshlash.cmd',cmd.replace('\n','\r\n'))
    z.write(src/'connect.py','connect.py')
    z.writestr('README.txt',"""Quvonch Studio - YouTube Analytics
1. Enable YouTube Analytics API and YouTube Data API v3 in quvonch-studio.
2. Create a separate Desktop app OAuth client. Keep its JSON private.
3. Extract all files. Run Boshlash.cmd on Windows with Python 3 and GitHub CLI.
4. Select the JSON and the same channel as for uploads. Review both read permissions.
5. Confirm storing YOUTUBE_ANALYTICS_JSON in GitHub Actions secrets for
nizomovakmal2525-cpu/Quvonch_projects. The existing uploader is unchanged.
6. Wait for the YouTube Analytics workflow and open Statistika in the owner account.
To stop updates remove YOUTUBE_ANALYTICS_JSON from Actions secrets.
""")
