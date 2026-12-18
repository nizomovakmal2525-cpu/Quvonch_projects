"""Create the Pages library from published archives, MP4s and optional upload sidecars."""
import csv
import hashlib
import io
import json
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parent / '.studio'


TOPICS = json.loads((ROOT/'topics.json').read_text())
ASSIGNED = {key:name for name,topic in TOPICS.items() for key in topic['files']}


def category(src, row):
    # Exact editorial assignments stay stable even if a title changes.
    name = row.get('Category') or ASSIGNED.get(hashlib.sha256(src.encode()).hexdigest()[:16])
    if not name:
        title = set(re.findall(r'\w+', row['Title'].lower()))
        tags = set(re.findall(r'\w+', row['Tags'].lower()))
        def score(topic):
            keys = set(TOPICS[topic]['keywords'].split())
            return 3*len(title & keys) + len(tags & keys)
        best = max(TOPICS, key=score)
        name = best if score(best) else 'Boshqa mavzular'
    theme = TOPICS.get(name, {})
    return dict(name=name, icon=theme.get('icon','layout-grid'), color=theme.get('color','#6743da'))


def write(path, content):
    if not path.exists() or path.read_bytes() != content:
        path.write_bytes(content)


def probe(video):
    return round(float(subprocess.check_output([
        'ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(video)
    ])), 2)


def build(docs=DOCS):
    base = docs/'library'
    base.mkdir(parents=True,exist_ok=True)
    catalog = base/'catalog.json'
    old = {v['src']:v for v in json.loads(catalog.read_text())} if catalog.exists() else {}
    items = {}
    translations = json.loads((ROOT/'uz-titles.json').read_text())

    def add(file, row, pack=0, archive=None):
        src = file.relative_to(docs).as_posix()
        meta = file.with_suffix('.youtube.json')
        if meta.exists():
            row = {**row, **json.loads(meta.read_text())}
        size = file.stat().st_size
        prev = old.get(src,{})
        duration = prev['seconds'] if prev.get('bytes')==size else probe(file)
        poster = file.with_suffix('.jpg')
        if not poster.exists() or (prev and prev['bytes']!=size and file.parent!=docs):
            subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',str(min(2,duration/3)),
                            '-i',str(file),'-frames:v','1','-vf','scale=360:-2','-q:v','2',str(poster)],check=True)
        assert poster.exists(), src
        items[src]=dict(src=src, poster=poster.relative_to(docs).as_posix(), pack=pack,
                        archive=archive, seconds=duration, bytes=size, language=row.get('Language','en'),
                        title=row['Title'], uz=row.get('Uzbek title',''), description=row['Description'],
                        tags=row['Tags'], category=category(src,row))

    for z in sorted(docs.glob('Quvonch-*-*.zip'),key=lambda f:int(f.name.split('-')[1]) if f.name.split('-')[1].isdigit() else -1):
        match=re.fullmatch(r'Quvonch-(\d+)-(What-If|YouTube)\.zip',z.name)
        if not match:
            continue
        number=int(match[1])
        with zipfile.ZipFile(z) as bundle:
            csvname=next(f for f in bundle.namelist() if f.endswith('.csv'))
            uz={}
            if 'Sarlavhalar-UZ.txt' in bundle.namelist():
                uz=dict(s.splitlines() for s in bundle.read('Sarlavhalar-UZ.txt').decode('utf-8-sig').strip().split('\n\n'))
            for row in csv.DictReader(io.StringIO(bundle.read(csvname).decode('utf-8-sig'))):
                name=row['Filename']
                if name!=Path(name).name or not name.endswith('.mp4'):
                    raise ValueError(name)
                if match[2]=='What-If':
                    folder=base/'media'/match[1]
                    folder.mkdir(parents=True,exist_ok=True)
                    video=folder/name
                    write(video,bundle.read(name))
                    archive=z.name
                else:
                    video=docs/name
                    archive=next(docs.glob(f'Quvonch-{match[1]}-English-*.zip')).name
                    row.setdefault('Uzbek title',uz.get(name,''))
                add(video,row,number,archive)

    data=list(reversed(items.values()))
    for path in sorted(docs.glob('*.mp4')):
        if path.name in items:
            continue
        if path.stem in translations:
            title,body,tags=translations[path.stem]
            add(path,dict(Title=title,Description=body+'\n\n#Agar #Animatsiya #Shorts',Tags=tags,Language='uz'))
        else:
            add(path,dict(Title=path.stem.replace('-',' '),Description='',Tags=''))
        data.append(items[path.name])
    # Preserve publication order across rebuilds, putting new entries first.
    positions={v:i for i,v in enumerate(old)}
    data.sort(key=lambda x:positions.get(x['src'],-1))
    assert len(data)==len(items)
    write(catalog,(json.dumps(data,ensure_ascii=False,indent=1)+'\n').encode())
    print('Library:',len(data),'videos')
    if docs==DOCS:
        if __package__:
            from .vault import publish
        else:
            from vault import publish
        publish(data)
    return data


def register(video, script):
    sidecar=video.with_suffix('.youtube.json')
    catalog=DOCS/'library/catalog.json'
    known=catalog.exists() and any(v['src']==video.name for v in json.loads(catalog.read_text()))
    if 'youtube' in script or (not known and not sidecar.exists()):
        _, heading, hook=script['scenes'][0]
        language=script['voice'].split('-')[0]
        tags='animatsiya, shorts' if language=='uz' else '2D animation, shorts'
        row=dict(Title=heading.title(), Language=language,
                 Description=hook+'\n\n#Shorts', Tags=heading.lower()+', '+tags)
        if sidecar.exists():
            row.update(json.loads(sidecar.read_text()))
        row.update(script.get('youtube',{}))
        write(sidecar,(json.dumps(row,ensure_ascii=False,indent=2)+'\n').encode())
    build()


if __name__=='__main__':
    build()
