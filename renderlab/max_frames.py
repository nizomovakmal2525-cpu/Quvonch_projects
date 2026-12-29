"""Resume and A/B selection. No deletion or replacement of completed frames."""
import json
import statistics
import time
from pathlib import Path

def jpeg(path):
    try:
        with path.open('rb') as f:
            if f.read(2)!=b'\xff\xd8' or f.seek(0,2)<1024:return False
            f.seek(-2,2)
            return f.read()==b'\xff\xd9'
    except FileNotFoundError:return False

def inventory(folder,n):
    ready=set()
    for i in range(n):
        path=folder/f'{i:04}.jpg'
        if jpeg(path):ready.add(i)
        elif path.exists():
            # Retain interrupted output for inspection. Another process must not own the folder.
            path.rename(folder/f'{i:04}.partial-{time.time_ns()}.jpg')
    return ready

def gaps(ready,n):
    first=None
    for i in range(n+1):
        if i==n or i in ready:
            if first is not None:
                yield first,i-1
                first=None
        elif first is None:first=i

def choose(trials):
    baseline=trials[0]
    winner=baseline
    for row in trials[1:]:
        if (row['identical'] and row['normal'] and baseline['normal']
                and row['median']<=baseline['median']*.97
                and row['mean']<=baseline['mean']*.97
                and row['mean']<winner['mean']):
            winner=row
    return winner['mode']

def summary(mode,rows,same):
    elapsed=[r['seconds'] for r in rows[2:]]
    return dict(mode=mode,identical=same,normal=all(r['state']=='normal' for r in rows),
                median=statistics.median(elapsed),mean=statistics.mean(elapsed),
                poseMs=round(statistics.mean(r['poseMs'] for r in rows),3))

def save(path,data):
    temp=path.with_suffix('.new')
    temp.write_text(json.dumps(data,indent=2))
    temp.replace(path)

def image_bytes(path):
    """Ignore JPEG COM records only, retaining tables, color profiles and scan data."""
    data=path.read_bytes()
    if not data.startswith(b'\xff\xd8'):raise ValueError('JPEG required')
    i=2
    segments=[]
    while i+4<=len(data) and data[i]==255:
        marker=data[i+1]
        if marker==218:return b''.join(segments)+data[i:]
        length=int.from_bytes(data[i+2:i+4],'big')
        if length<2:break
        if marker!=254:segments.append(data[i:i+length+2])
        i+=length+2
    raise ValueError('Incomplete JPEG header')
