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
    if not 0<size<=128:raise ValueError('Invalid render header')
    number=json.loads(data[8:8+size])['expedition']
    if type(number)!=int or not 1<=number<=5:raise ValueError('Unknown expedition')
    return str(uuid.uuid5(uuid.NAMESPACE_URL,f'quvonchstudio/expeditions/2026/v1/{number}')),data[8+size:]

def finish(store,worker,uid):
    if str(uuid.UUID(uid))!=uid:raise ValueError('Invalid ID')
    state=store.load()
    if uid in state['jobs'] or any(r['id']==uid for r in state['rows']):return
    source,data=split_source(read_upload(store,worker,uid))
    src=next(r for r in state['rows'] if r['id']==source)
    if len(data)>60000000:raise ValueError('Size')
    with tempfile.TemporaryDirectory() as d:
        video=Path(d)/'video.mp4'
        video.write_bytes(data)
        info=film.probe(video)
        v,a=info['streams']
        if (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']),a['codec_name'])!=('h264',1280,720,'24/1',7200,'aac') or any(abs(float(x['duration'])-300)>.1 for x in (v,a)):
            raise ValueError('Expected a complete 3D master')
        subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(video),'-f','null','-'],check=True)
        poster=subprocess.check_output(['ffmpeg','-v','error','-ss','1','-i',str(video),'-frames:v','1','-f','image2pipe','-c:v','mjpeg','-'])
        for prefix,content in [('',data),('view/',previews.render(video))]:
            store.write(prefix+uid+'.mp4',content)
            store.write(prefix+uid+'.jpg',poster)
    created=int(time.time()*1000)
    row={k:src[k] for k in ('title','uz','tags','script','description','category','language','ratio','seconds')}
    row.update(id=uid,title=row['title']+' | 3D',src='films/'+uid+'.mp4',poster='films/'+uid+'.jpg',created=created,
               group=uid,pack=0,style='saturn',publishMode='library',eligible=False,bytes=len(data),digest=hashlib.sha256(data).hexdigest())
    state['rows'].insert(0,row)
    state['jobs'][uid]=dict(id=uid,title=row['title'],created=created,changed=created,group=uid,status='ready',stage='Blender · Tayyor',
                            progress=100,version='saturn:'+uid,settings=dict(style='saturn',language='en',seconds=300,ratio='16:9',fps=24,quality=720,publish='library'))
    store.save(state)
