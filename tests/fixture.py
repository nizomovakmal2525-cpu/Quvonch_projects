"""A disposable account to test the deployed browser code without real credentials."""
from pathlib import Path
import json, secrets, tempfile, sys
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from animation import vault

def account():
    password=secrets.token_hex(24)
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)
        source=root/'source'
        source.mkdir()
        rows=[]
        for i in range(3):
            name=f'test{i}.mp4'
            (source/name).write_bytes(b'fixture')
            (source/'image.jpg').write_bytes(b'fixture')
            rows.append(dict(src=name,poster='image.jpg',title=name,language='en',pack=1,
                             category=dict(name='Kosmos va sayyoralar' if i<2 else 'Hayvonlar olami',
                                           icon='orbit' if i<2 else 'paw-print', color='#6743da'),
                             seconds=54,bytes=7,description='Demo',tags='Demo',uz=''))
        with patch.multiple(vault,SOURCE=source,VAULT=root/'vault',ACCOUNT=root/'account.json'), \
                patch('builtins.input',return_value='fixture'),patch('getpass.getpass',return_value=password):
            vault.initialize()
            vault.add_viewer('fixture',password,'guest',password+'-viewer')
            with patch('animation.previews.render',return_value=b'preview'):
                vault.publish(rows)
        files={f.relative_to(root).as_posix(): f.read_bytes() for f in root.rglob('*') if f.is_file()}
    return password,files
