"""Accept an encrypted local render only as a private, separate library entry."""
import hashlib,subprocess,tempfile,time,uuid
from pathlib import Path
from animation import film,previews
from orbit import read_upload

SOURCE='c82c3c6c-a4a1-4490-b7bc-7b69a985323b'

def split_source(data):
    # Legacy Saturn uses the MP4 directly. Only accept the five fixed narration IDs.
    if not data.startswith(b'QVP2'):
        return SOURCE,data
    import json
    size=int.from_bytes(data[4:8],'big')
    if not 0<size<=2048:raise ValueError('Invalid render header')
    meta=json.loads(data[8:8+size])
    if 'stage' in meta:
        n=meta.get('frames')
        if (not isinstance(meta['stage'],str) or not 1<=len(meta['stage'])<=100 or
                type(n)!=int or not 30<=n<=86400):raise ValueError('Invalid stage')
        return meta,data[8+size:]
    number=meta['expedition']
    if type(number)!=int or not 1<=number<=5:raise ValueError('Unknown expedition')
    return str(uuid.uuid5(uuid.NAMESPACE_URL,f'quvonchstudio/expeditions/2026/v1/{number}')),data[8+size:]

def finish(store,worker,uid):
    if str(uuid.UUID(uid))!=uid:raise ValueError('Invalid ID')
    state=store.load()
    if uid in state['jobs'] or any(r['id']==uid for r in state['rows']):return
    source,data=split_source(read_upload(store,worker,uid))
    stage=isinstance(source,dict)
    n=source['frames'] if stage else 7200
    seconds=n/24
    ratio='16:9'
    if stage:
        from animation.library import category
        title=source['stage']
        src=dict(title=title,uz=title,script='',description=title,tags='3D, Blender',category=category('',dict(Title=title,Tags='')),language='en',ratio=ratio,seconds=seconds)
    else:src=next(r for r in state['rows'] if r['id']==source)
    if len(data)>60000000:raise ValueError('Size')
    with tempfile.TemporaryDirectory() as d:
        video=Path(d)/'video.mp4'
        video.write_bytes(data)
        info=film.probe(video)
        v,a=info['streams']
        if stage and v['height']>v['width']:ratio=src['ratio']='9:16'
        w,h=(720,1280) if ratio=='9:16' else (1280,720)
        if (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']),a['codec_name'])!=('h264',w,h,'24/1',n,'aac') or any(abs(float(x['duration'])-seconds)>.1 for x in (v,a)):
            raise ValueError('Expected a complete 3D master')
        subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(video),'-f','null','-'],check=True)
        poster=subprocess.check_output(['ffmpeg','-v','error','-ss','1','-i',str(video),'-frames:v','1','-f','image2pipe','-c:v','mjpeg','-'])
        for prefix,content in [('',data),('view/',previews.render(video))]:
            store.write(prefix+uid+'.mp4',content)
            store.write(prefix+uid+'.jpg',poster)
    created=int(time.time()*1000)
    row={k:src[k] for k in ('title','uz','tags','script','description','category','language','ratio','seconds')}
    row.update(id=uid,title=row['title']+(' | 3D Cinema' if stage else ' | 3D'),src='films/'+uid+'.mp4',poster='films/'+uid+'.jpg',created=created,
               group=uid,pack=0,style='cinema' if stage else 'blender' if source!=SOURCE else 'saturn',publishMode='library',eligible=False,bytes=len(data),digest=hashlib.sha256(data).hexdigest())
    state['rows'].insert(0,row)
    state['jobs'][uid]=dict(id=uid,title=row['title'],created=created,changed=created,group=uid,status='ready',stage='Blender · Tayyor',
                            progress=100,version='saturn:'+uid,settings=dict(style='cinema' if stage else 'blender' if source!=SOURCE else 'saturn',language='en',seconds=seconds,ratio=ratio,fps=24,quality=720,publish='library'))
    store.save(state)
