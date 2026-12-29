"""Studio orbital laboratory. One cached narration, immutable private exports."""
import json, os, tempfile, uuid, time
from pathlib import Path
from animation import film, methods
from animation.vibi import Vibi
from animation.vibi_secret import api_key

KEY=str(uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/orbit/v1'))
TITLE='What If You Jumped on Six Different Worlds?'
LINES=[
    'Jump at three meters per second. On Earth, you rise just forty-six centimeters.',
    'On Mars, that same jump clears a meter.',
    'On the Moon, you soar nearly three meters, hanging there for seconds.',
    'At Jupiter’s cloud tops, imagine a platform. Barely eighteen centimeters!',
    'On Titan, ignoring air resistance, you could clear a basketball hoop.',
    'And on a tiny asteroid? One jump could launch you into space forever.']
G=[9.81,3.71,1.62,24.79,1.35,.001]
NAMES=['Earth','Mars','Moon','Jupiter','Titan','Asteroid']
SCRIPT='\n'.join(LINES)
SETTINGS=dict(style='orbit',language='en',quality=720,ratio='9:16',fps=24,seconds=30,
              sampleShort=True,music=False,effects=True,soundProfile='cinema',subtitles=True,
              captionStyle='dynamic',publish='library')
SCENES=[dict(label=n,cueWord=w,sound=f) for n,w,f in zip(NAMES,
        ['Earth','Mars','soar','eighteen','hoop','launch'],['air','tick','rise','impact','pulse','air'])]


def track(folder,raw):
    source=folder/'voice.mp3'
    source.write_bytes(raw)
    s=SETTINGS.copy()
    starts,cuts=film.soundtrack(folder,source,s,SCRIPT,SCENES)
    words=SCRIPT.split()
    edges=[0,*film.word_boundaries(SCRIPT,6),len(words)]
    clock=film.word_sync.Clock(words,starts,cuts,edges,SCENES,s)
    clock.report['sound']=s['_sound']
    return s,clock


def prepare(store,state):
    from production import voice
    bank=state.setdefault('orbit',{})
    j=bank.setdefault('voice',dict(id=KEY,settings=SETTINGS,plan=dict(script=SCRIPT),
        estimate=len(SCRIPT)*state.get('rate',1)))
    os.environ['VIBI_API_KEY']=api_key()
    raw=voice(store,state,j,Vibi())
    with tempfile.TemporaryDirectory() as tmp:
        s,clock=track(Path(tmp),raw)
    camera=['right','left','crane','low','right','left']
    schema=dict(type='OBJECT',properties=dict(moves=dict(type='ARRAY',
        items=dict(type='STRING',enum=['left','right','low','crane']))),required=['moves'])
    try:
        moves=json.loads(methods.ask('Direct these six vertical 3D shots of a jumping robot. '
            'Choose six varied camera moves in narration order. '+SCRIPT,schema=schema))['moves']
        if len(moves)==6 and len(set(moves))>=3 and set(moves)<=set(camera):
            camera=moves
            print('::notice::Gemini camera direction OK')
    except Exception:
        print('::warning::Using authored cameras')
    shots=[]
    for i,(a,end) in enumerate(zip(clock.boundaries,clock.boundaries[1:])):
        cue=clock.frames[clock.focus[i]]
        duration=(end-a)/24
        launch=max(.36,min((cue-a)/24-.16,duration-min(6/G[i],duration*.73)-.15))
        orbit,lift={'right':(.69,.8),'left':(-.72,1.6),'low':(.48,-.6),'crane':(-.5,2.7)}[camera[i]]
        shots.append(dict(start=a,end=end,g=G[i],body=i,launch=round(launch,3),orbit=orbit,lift=lift))
    bank['shots']=shots
    store.save(state)
    print('::notice::RenderPlan '+json.dumps(shots,separators=(',',':')))
    print('::notice::Bella credits',j.get('cost'),'matched',s['_alignment'].get('matched'))


def read_upload(store,worker,uid):
    import base64
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from animation.vault import oaep
    path='inbox/'+uid+'.bin'
    data=store.request(path,raw=True)
    private=serialization.load_der_private_key(base64.b64decode(worker['pk']),None)
    n=private.key_size//8
    key=private.decrypt(data[:n],oaep)
    return AESGCM(key).decrypt(data[n:n+12],data[n+12:],path.encode())


def meters(folder,shots,w,h):
    from animation.dynamic_captions import stamp
    with (folder/'words.ass').open('a',encoding='utf8') as out:
        for i,shot in enumerate(shots):
            a,end=shot['start'],shot['end']
            def draw(start,stop,y,size,color,text):
                tags=(rf'{{\pos({int(w*.47)},{int(h*y)})\fs{int(w*size)}\bord{w*.004:.1f}'
                      rf'\1c&H{color}&\fad(70,60)}}')
                out.write(f'Dialogue: 1,{stamp(start,24)},{stamp(stop,24)},Words,,0,0,0,,{tags}{text}\n')
            draw(a,end,.104,.038,'FFFA68',f'G R A V I T Y    /    0{i+1}')
            draw(a,end,.148,.078,'FFFFFF',NAMES[i].upper())
            jump=a+round(24*shot['launch'])
            draw(a,jump,.204,.045,'FFFFFF','3 m/s  ↑')
            draw(jump,end,.204,.052,'45DFFF',f'{4.5/G[i]:.2f} m' if i!=5 else 'ESCAPE!')


def unpack(raw):
    if not raw.startswith(b'QVP2'):return None,raw
    size=int.from_bytes(raw[4:8],'big')
    if not 0<size<=4096:raise ValueError('Report size')
    data=json.loads(raw[8:8+size])
    if data['engine'] not in ('legacy','cached','batch','adaptive','eevee','sequence') or data['codec'] not in ('x264','nvenc'):
        raise ValueError('Invalid render mode')
    if data['profile'] not in ('pro','ultra','turbo','balanced','rtx'):raise ValueError('Invalid profile')
    if not isinstance(data['peaks'],dict) or not isinstance(data['shots'],list) or len(data['shots'])!=6:
        raise ValueError('Invalid report')
    for n in [data.get('benchmarkSeconds',0),data['seconds'],data['encode'],data['measured'],data['reused'],data.get('switch') or 0,
              data.get('median') or 0,*data['peaks'].values(),*data['shots']]:
        if type(n) not in (int,float) or not 0<=n<1e7:raise ValueError('Invalid measurement')
    return data,raw[8+size:]


def render_message(data):
    seconds=round(data['seconds'])
    label='Oxirgi urinish' if data.get('resumed') else 'Render'
    peak=data['peaks']
    lines=['🎬 Gravity Lab · 720/720 · 30 s',f"{label} · {seconds//60} min {seconds%60} s · {data['profile']}",
           f"{data['engine']} / {data['codec']} · Kodlash {data['encode']} s",
           f"GPU maksimum · {peak.get('temp','—')} °C · {peak.get('mhz','—')} MHz · {peak.get('watts','—')} W"]
    if data['profile']=='rtx':
        lines[-2]=f"{data['engine']} / {data['codec']} · Renderdan keyin {data['encode']} s"
        lines.append(f"Jami {round(data['seconds']+data['encode'],1)} s · "+('Parallel MP4' if data.get('parallel') else 'Oddiy MP4'))
    if data.get('benchmarkSeconds'):
        lines.append(f"Avtomatik sinov · {data['benchmarkSeconds']} s")
    if data.get('switch'):lines.append(f"Ultra rejimiga qaytdi · {data['switch']} kadrdan so‘ng")
    if data.get('slow') and not data.get('switch'):lines.append('Tezlik pasayishi aniqlandi')
    if data.get('reused'):lines.append(f"Sinovdan olindi · {data['reused']} kadr")
    return '\n'.join(lines)


def finish(store,state,worker,uid,cloud=False):
    import hashlib, subprocess
    from animation import dynamic_captions, frame_quality, previews
    from animation.library import category
    if str(uuid.UUID(uid))!=uid or uid==KEY:
        raise ValueError('Invalid import ID')
    if uid in state['jobs'] or any(r['id']==uid for r in state['rows']):
        return
    telemetry=None
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        if cloud:
            from renderlab.render import render
            src=render(folder,False,os.environ.get('ORBIT_COLOR','amber'))
        else:
            src=folder/'input.mp4'
            telemetry,raw=unpack(read_upload(store,worker,uid))
            src.write_bytes(raw)
        info=film.probe(src)
        video=info['streams'][0]
        if (len(info['streams'])!=1 or video['codec_name']!='h264' or
            (video['width'],video['height']) not in [(720,1280),(1080,1920)] or
            video['avg_frame_rate']!='24/1' or int(video['nb_frames'])!=720):
            raise ValueError('Expected 30s Blender footage')
        w,h=video['width'],video['height']
        s,clock=track(folder,store.read('audio/'+KEY+'.bin'))
        s['quality']=w
        shots=json.loads(Path('renderlab/shots.json').read_text())
        if clock.boundaries!=[0]+[r['end'] for r in shots]:
            raise ValueError('Timing changed')
        out=folder/'final.mp4'
        cmd=['ffmpeg','-nostdin','-v','error','-i',str(src),'-i',str(folder/'mix.wav'),
            '-map','0:v','-map','1:a','-map_metadata','-1','-c:v','libx264','-crf','17',
            '-maxrate','4800k','-bufsize','6400k','-pix_fmt','yuv420p','-c:a','aac',
            '-b:a','160k','-movflags','+faststart',str(out)]
        dynamic_captions.attach(cmd,folder,s,SCRIPT.split(),clock,w,h)
        meters(folder,shots,w,h)
        subprocess.run(cmd,check=True)
        poster=film.verify(out,s,poster_at=.5).read_bytes()
        report=clock.report
        qc=frame_quality.scan(out,s,report)
        if qc['held']:
            raise ValueError('Frame QC')
        data=out.read_bytes()
        for prefix,content in [('',data),('view/',previews.render(out))]:
            store.write(prefix+uid+'.mp4',content)
            store.write(prefix+uid+'.jpg',poster)
    src='films/'+uid+'.mp4'
    created=int(time.time()*1000)
    tags='gravity, space, science, jumping, Moon, Jupiter, Titan, Mars, physics, 3D animation, What If'
    row=dict(id=uid,src=src,poster='films/'+uid+'.jpg',title=TITLE,
        uz='Oltita osmon jismida bir xil tezlikda sakrasangiz nima bo‘ladi?',
        description='The same robot takes off at 3 m/s on six worlds. How high can it go? '
        'This model ignores drag and assumes a floating platform at Jupiter’s cloud tops. '
        'On a small enough asteroid, 3 m/s can exceed escape velocity.\n#Shorts #Gravity #Space',
        script=SCRIPT,tags=tags,category=category(src,dict(Title=TITLE,Tags=tags)),pack=0,
        group=KEY,style='orbit',ratio='9:16',language='en',seconds=30,bytes=len(data),
        digest=hashlib.sha256(data).hexdigest(),created=created,quality=qc,wordSync=report,
        eligible=False,publishMode='library')
    if telemetry:row['renderStats']=telemetry
    state['rows'].insert(0,row)
    state['jobs'][uid]=dict(id=uid,group=KEY,title=TITLE,created=created,changed=created,
        version='orbit:'+uid,settings=SETTINGS,status='ready',stage='Blender · Tayyor',progress=100)
    if telemetry:
        state['jobs'][uid]['renderMessage']=render_message(telemetry)
    store.save(state)
    if telemetry:
        import autopilot
        try:
            if autopilot.settings(store.sync)['telegram']:
                autopilot.send_render(state,uid)
                store.save(state)
        except Exception:
            print('::warning::Render report pending')
    print('::notice::Private Studio render ready',uid)
