"""Only transport encrypted tracks through the repository."""
from pathlib import Path
from animation.vault import ser,seal
key=ser.load_pem_public_key(Path(__file__).with_name('audio.pem').read_bytes())
for track in Path('tracks').glob('*.mp3'):
    track.with_suffix('.sealed').write_bytes(seal(track.read_bytes(),track.name,key))
