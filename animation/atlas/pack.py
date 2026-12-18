"""Create downloadable sets with captions for YouTube Studio and an offline index."""
from pathlib import Path
from html import escape
import re, io, zipfile, csv, json, subprocess, sys

root=Path(__file__).parent
docs=root.parents[1]/'.studio'
docs.mkdir(exist_ok=True)
out=Path('/tmp/atlas/out')
questions=(root/'questions.txt').read_text().splitlines()
collections=['G‘ayrioddiy qobiliyatlar','Kosmos bo‘ylab sayohat','Hayvonlar olami','Matematik jumboqlar','Ob-havo va tabiat','Shahar va texnologiya','Kundalik ilm-fan','Kelajakdan xabar']
table=['Filename','Title','Description','Tags','Uzbek title','Duration (s)']
def csvfile(rows):
    f=io.StringIO()
    w=csv.writer(f,lineterminator="\n")
    w.writerow(table)
    w.writerows(rows)
    return f.getvalue().encode('utf-8-sig')

def headline(s):
    s=s.replace('forty two','42').replace('WiFi','Wi-Fi').replace('a hundred light years','100 Light-Years').replace('a billion','a Billion')
    return 'What If '+' '.join(w if w in 'and the a to an in at of but for on from with as'.split() else w[:1].upper()+w[1:] for w in s.split())+'?'

def probe(path):
    doc=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,duration:format=duration','-of','json',str(path)]))
    v,a=doc['streams']
    sec=float(doc['format']['duration'])
    assert v['codec_name']=='h264' and a['codec_name']=='aac' and (v['width'],v['height'])==(720,1280)
    assert 50<=sec<=59 and abs(float(v['duration'])-float(a['duration']))<.08
    return f'{sec:.2f}'

def publish(number):
    base=f'Quvonch-{number:02}-What-If'
    rows=[]
    tracks=[]
    for row in (root/f'{number}.txt').read_text().splitlines():
        num,title,uz,topics,icons,*scenes=row.split('|')
        assert len(scenes)==5
        en=headline(title)
        uz='Agar '+uz+'-chi?'
        terms=topics.split(',')
        hashtag='#'+''.join(w.capitalize() for w in re.findall('[A-Za-z0-9]+',terms[0]))
        tags=', '.join(terms+[title,'what if','animated short','2D animation','Quvonch Studio'])
        question=questions[int(num)-1].capitalize()
        description=scenes[0]+'\n\n'+question+'\n\n#WhatIf '+hashtag+' #Shorts'
        assert en.startswith('What If ') and len(en)<=100 and len(tags)<450 and len(set(tags.split(', ')))==10
        path=out/(num+'.mp4')
        name=num+'-'+re.sub('[^a-z0-9]+','-',terms[0].lower()).strip('-')
        rows.append([name+'.mp4',en,description,tags,uz,probe(path)])
        tracks.append(path)
    assert len(rows)==(1 if number in (12,15) else 7)
    with zipfile.ZipFile(docs/(base+'.zip'),'w') as z:
        for (file,en,desc,tags,uz,d),track in zip(rows,tracks):
            z.write(track,file)
            z.writestr(file[:-4]+'.txt',f'{file}\n\nTITLE\n{en}\n\nDESCRIPTION\n{desc}\n\nTAGS\n{tags}\n\nO‘ZBEKCHA SARLAVHA\n{uz}\n')
        z.writestr('YouTube.csv',csvfile(rows))
    with zipfile.ZipFile(docs/(base+'.zip')) as z:
        assert z.testzip() is None and len(z.namelist())==2*len(rows)+1
        for row,track in zip(rows,tracks):
            assert z.read(row[0])==track.read_bytes()
            assert all(x in z.read(row[0][:-4]+'.txt').decode() for x in row[1:5])
    print(base,len(rows),sum(x.stat().st_size for x in tracks),flush=True)
    return rows

def index():
    template=(docs/'Quvonch-01-YouTube.html').read_text()
    page=template.split('<h1>')[0].replace('YouTube Shorts · 01','What If · 50 Shorts')
    page+='<h1>What If <b>·</b> 50 Shorts</h1><p>05–12-to‘plamlar. ZIP ichida MP4 videolar, har biri uchun TXT fayl va YouTube jadvali bor. Tavsifga hashtaglar qo‘shilgan.</p><p><a download href="Quvonch-50-YouTube.csv">↓ 50 ta video uchun umumiy CSV</a></p>'
    page+='<p><a href="index.html#english">← Avvalgi videolar</a></p><nav style="display:flex;gap:18px;flex-wrap:wrap;margin:24px 0">'+''.join(f'<a href="#p{n}">{n:02}</a>' for n in range(5,13))+'</nav>'
    allrows=[]
    for n in range(5,13):
        f=docs/f'Quvonch-{n:02}-What-If.zip'
        with zipfile.ZipFile(f) as z:
            rows=list(csv.reader(io.StringIO(z.read('YouTube.csv').decode('utf-8-sig'))))[1:]
        allrows.extend(rows)
        page+=f'<section id="p{n}"><h2>{n:02} · {collections[n-5]}</h2><a download href="{f.name}">↓ ZIP · {len(rows)} ta video · {f.stat().st_size/1e6:.1f} MB</a>'
        for name,en,desc,tags,uz,d in rows:
            page+=f'<article><small>{name} · {d} s</small>'
            for k,val,lang in [('YouTube nomi',en,'en'),('O‘zbekcha nomi',uz,'uz'),('Tavsif',desc,'en'),('Teglar',tags,'en')]:
                page+=f'<div><b>{k}</b><button type="button">Nusxalash</button></div><p lang="{lang}">{escape(val)}</p>'
            page+='</article>'
        page+='</section><a href="#">↑ Yuqoriga</a>'
    page+='<script>'+template.split('<script>')[1]
    assert len(allrows)==len(set(row[1] for row in allrows))==50 and page.count('<button')==200
    (docs/'Quvonch-50-YouTube.csv').write_bytes(csvfile(allrows))
    (docs/'Quvonch-50.html').write_text(page)
    d=[float(r[-1]) for r in allrows]
    print(min(d),max(d),sum(d))

if __name__=='__main__':
    for param in sys.argv[1:]:
        if param=='index':index()
        else:publish(int(param))
    if sys.argv[1:]:
        subprocess.run([sys.executable,str(root.parent/'library.py')],check=True)
