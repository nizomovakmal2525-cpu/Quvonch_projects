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
