"""One idempotent Studio showcase batch. Never enters the release queue."""
import json
import os
import time
from pathlib import Path
import production as prod
from animation.showcase import DATA, order


def main():
    auth=json.loads(os.environ.pop('YOUTUBE_OAUTH_JSON'))
    worker=json.loads(prod.SealedBox(prod.recipient(auth['refresh_token'],prod.TRANSPORT)).decrypt(
        Path('youtube/worker.sealed').read_bytes()))
    store=prod.Films(worker['sync'])
    state=store.load()
    os.environ['VIBI_API_KEY']=prod.api_key()
    v=prod.Vibi()
    rendering=os.getenv('MODE')=='samples'
    titles=[r['title'] for r in prod.Library(worker).rows]
    errors=0
    for style in DATA:
        c,plan=order(style,int(time.time()*1000))
        if c['id'] not in state['jobs']:
            prod.reconcile(state,c)
            state['jobs'][c['id']].update(sample=True,plan=plan)
        j=state['jobs'][c['id']]
        if j['status']=='ready':
            continue
        if j['plan']!=plan or j['settings']['publish']!='library':
            raise ValueError('Sample changed')
        if prod.normalized(plan['title']) in {prod.normalized(t) for t in titles}:
            raise ValueError('Duplicate')
        try:
            if rendering:
                if not j.get('cached'):
                    raise ValueError('Audio missing')
                prod.process(store,state,j,c,v,titles)
            else:
                j.update(stage='Bella',estimate=round(len(plan['script'])*state.get('rate',1),2))
                prod.voice(store,state,j,v)
                j.update(status='paused',stage='Ovoz tayyor',progress=30)
            store.save(state)
            print('::notice::'+style+' '+j['status'],flush=True)
        except Exception as exc:
            import traceback
            errors+=1
            label=str(exc) if isinstance(exc,prod.Hold) else type(exc).__name__
            print('::error::'+style+' '+label+' '+','.join(Path(f.filename).name+'@'+str(f.lineno)
                  for f in traceback.extract_tb(exc.__traceback__)[:5]),flush=True)
            j.update(status='error',stage=label)
            store.save(state)
    return errors

if __name__=='__main__':
    raise SystemExit(main())
