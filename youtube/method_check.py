"""Exercise new topics in the actual offline renderer, without Vibi or library access."""
import os
import subprocess
import tempfile
from pathlib import Path

from animation import methods, film

TOPICS={
 'op12':['A cyclist crosses the old town at sunrise.',
         'The market awnings open in the square.',
         'A flower stall fills with fresh blooms.',
         'A bird flies across the canal.',
         'A boat drifts home at sunset.'],
 'op11':['A crescent moon hangs over the mountain pass.',
         'The stars emerge in the dark sky.',
         'A blanket of snow falls on the mountains.',
         'A warm cabin glows at the foot of the hills.',
         'Dawn lights the ridge.'],
 'op10':['A raindrop lands high on a mountain.',
         'Runoff joins a narrow river below.',
         'The river feeds a quiet lake.',
         'Small fish shelter near the shore.',
         'A bird flies above the still water.'],
 'op09':['A tiny red kite wanted to meet the clouds.',
         'A little bird showed it how to ride the wind.',
         'The sun drew a warm circle around its tail.',
         'Suddenly a shower drenched the little kite.',
         'A rainbow carried it safely home.'],
 'op08':['What if a message to Mars needed an instant reply?',
         'Radio signals race through space at the speed of light.',
         'At closest approach the one way trip takes about three minutes.',
         'A reply has to cross the same distance all over again.',
         'Even in this best case you wait about six minutes for an answer.'],
 'op40':['A square garden starts with a single blue tile.',
         'Double each side and four tiles fit in the same pattern.',
         'Triple both sides and nine tiles fill the new square.'],
 'op41':['From orbit a hurricane looks like a pinwheel above the ocean.',
         'Zoom into its swirling arms and a calm circular eye appears.',
         'Deep inside the eye a tiny research plane flies between two cloud walls.'],
 'op44':['A bicycle pedal turns the large front chainring.',
         'The chain pulls a smaller sprocket around at the rear.',
         'Spokes carry the rotation out to the rim of the wheel.'],
 'op76':['A tuning fork vibrates at a low frequency.',
         'The next fork vibrates twice as fast, one octave higher.',
         'Strike both together and their vibrations combine in the air.'],
 'op93':['A mug of hot tea leaves a warm ring on a cold table.',
         'Lift the mug and heat spreads outward from the ring.',
         'The last warm patch fades as the table cools.'],
}


def check(key,lines,folder):
    s=dict(style=key,ratio='9:16',quality=720,seconds=25 if key in ("op08","op09","op10","op11","op12") else 15,language='en',fps=24,
           subtitles=True,music=True,effects=True)
    plan=dict(script='\n'.join(lines),scenes=[dict(label=x.split()[0]) for x in lines])
    programs=methods.prepare(plan,s)
    assert programs[0]['design']['style']==key
    src=folder/'test.wav'
    subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i',f'sine=frequency=440:duration={22 if key in ("op08","op09","op10","op11","op12") else 7}',str(src)],check=True)
    out=methods.render(folder,src,s,plan,programs,lambda i:None)
    film.verify(out,s)
    report=plan['director']
    assert 0<=report['score']<=100 and len(report['timeline'])==len(lines)
    assert all(row['seconds']>0 for row in report['timeline'])
    print(f"::notice::{key} Director {report['score']}/100 · repairs {report['repairs']}",flush=True)
    if key=='op08':
        assert report['srt'].startswith('1\n00:00:')
    rate='1/3' if key in ('op08','op09','op10','op11','op12') else '1'
    subprocess.run(['ffmpeg','-loglevel','error','-i',str(out),'-vf',f'fps={rate},scale=270:-2,tile=4x2',
                    '-frames:v','1','style-check/'+key+'.jpg'],check=True)


if __name__=='__main__':
    methods.build()
    os.environ['METHOD_TEST']='1'
    Path('style-check').mkdir(exist_ok=True)
    errors=0
    selected={k.strip() for k in os.getenv('STYLE_IDS','').split(',') if k.strip()}
    if selected-set(TOPICS):
        raise SystemExit('Unknown Studio style')
    if not selected:
        selected={'op40','op41'} if os.getenv('STYLE_PAIR')=='true' else set(TOPICS)
    for key,lines in TOPICS.items():
        if key not in selected:
            continue
        try:
            with tempfile.TemporaryDirectory() as tmp:
                check(key,lines,Path(tmp))
            print(f'::notice::{key} new topic passed visual audit and MP4 verification',flush=True)
        except Exception as exc:
            errors+=1
            reason=str(exc) if isinstance(exc,methods.Rejected) else type(exc).__name__
            print(f'::error::{key} {reason}',flush=True)
    raise SystemExit(errors)
