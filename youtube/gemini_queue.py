"""Open the existing worker envelope locally and pass only its pairing code via stdin."""
import json
import os
from pathlib import Path
import subprocess

from daily import SealedBox, recipient, TRANSPORT


def main():
    credentials = os.environ.pop('YOUTUBE_OAUTH_JSON', '')
    if not credentials:
        raise SystemExit('::error::Missing worker envelope credential')
    try:
        auth = json.loads(credentials)
        packet = Path('youtube/worker.sealed').read_bytes()
        worker = json.loads(SealedBox(recipient(auth['refresh_token'], TRANSPORT)).decrypt(packet))
        sync = worker['sync']
        if not sync:
            raise ValueError()
    except Exception as error:
        raise SystemExit('::error::Worker envelope failed '+type(error).__name__) from None
    print('::notice::Studio queue identity ready',flush=True)
    result = subprocess.run(['node','youtube/gemini.mjs'],input=sync,text=True)
    raise SystemExit(result.returncode)


if __name__=='__main__':
    main()
