"""Studio direction, continuity, and transparent editorial metrics."""
from collections import Counter
from copy import deepcopy
import json

CAMERAS=('push','pan','track','steady')
CUES=('rise','impact','tick','pulse','air','quiet')
MOODS=('wonder','tension','playful','calm')
DEFAULTS={'op40':'tick','op41':'air','op44':'impact','op76':'pulse','op93':'rise'}


def direction(scene,key):
    def choice(field,choices,default):
        value=scene.get(field,default)
        if value not in choices:
            raise ValueError('invalid '+field)
        return value
    actor=scene.get('actor','')
    if not isinstance(actor,str) or len(actor)>48:
        raise ValueError('invalid actor')
    actor=actor.strip().casefold()
    return dict(camera=choice('camera',CAMERAS,'push'),cue=choice('cue',CUES,DEFAULTS[key]),
                mood=choice('mood',MOODS,'wonder'),actor='' if actor in ('none','-') else actor)


def continuity(rows):
    """The first named sprite defines its silhouette, base colour and aspect."""
    sprites={}
    for i in sorted(rows):
        row=rows[i]
        if not row['actor'] or not row['layers']:
            continue
        part=row['layers'][0]
        original=sprites.setdefault(row['actor'],deepcopy(part))
        part['shape']=original['shape']
        part['color']=original['color']
        factor=min(part['w']/original['w'],part['h']/original['h'])
        part['w'],part['h']=original['w']*factor,original['h']*factor


def signature(row):
    if 'subject' in row:
        return (row['subject'],row['habitat'],json.dumps(row['drawing']))
    if 'hero' in row:
        return (row['hero'],row['companion'],row['backdrop'],row['action'],json.dumps(row['drawing'],sort_keys=True))
    if row.get('kind'):
        return (row['kind'],row['value'],row['unit'])
    if row.get('gridSide'):
        return ('grid',row['gridSide'])
    if row.get('view','vector')!='vector':
        return (row['view'],row.get('fieldMetres'))
    return (row.get('mode'),tuple(row.get('signal',[])),row.get('ratio'),
            json.dumps(row['layers'],sort_keys=True))


def repeated(rows):
    seen=set()
    duplicates=[]
    for i in sorted(rows):
        sig=signature(rows[i])
        if sig in seen:
            duplicates.append(i)
        seen.add(sig)
    return duplicates


def repair(program,replacement):
    original=program['design']['rows']
    for i,row in replacement['design']['rows'].items():
        original[i]=row
    continuity(original)


def track(programs,shots):
    if not programs or any('design' not in p for p in programs):
        return []
    rows={int(k):v for p in programs for k,v in p['design']['rows'].items()}
    return [rows[s['index']] for s in shots]


def report(programs,shots,cuts=None,*,music=True,effects=True):
    rows=track(programs,shots)
    if not rows:
        return None
    risks={i for p in programs for i in p.get('risks',[])}
    hook=programs[0].get('hook')
    if hook is None:
        return None
    timeline=[]
    for i,row in enumerate(rows):
        duration=round(cuts[i+1]-cuts[i],2) if cuts is not None else None
        if duration is not None and (duration>8 or duration<.7):
            risks.add(i)
        camera=row['camera'] if 'hero' in row or 'subject' in row else 'grid' if row.get('gridSide') else 'zoom' if row.get('view','vector')!='vector' else row['camera']
        timeline.append(dict(label=row['title'],camera=camera,cue=row['cue'] if effects else None,
                             seconds=duration,at=round(cuts[i],2) if duration is not None else None))
    # A completed visual review is mandatory. Other categories measure the opening,
    # scene pacing and variation independently of the number of repair attempts.
    n=len(rows)
    distinct=len(set(signature(r) for r in rows))
    # Distinct pictures alone do not guarantee a varied cut. Reward camera and
    # arrangement changes, with dedicated layouts counted as different treatments.
    treatments={(r.get('gridSide') or r.get('view') or r.get('mode'),t['camera'],
                 tuple(part['shape'][:1] if part['shape'].startswith(('M','m')) else part['shape']
                       for part in r['layers'][:3])) for r,t in zip(rows,timeline)}
    variation=round(12*distinct/n+8*min(1,len(treatments)/min(4,n)))
    scores=dict(visual=35,hook=20 if hook else 0,pace=round(25*(1-len(risks)/n)),
                variety=variation)
    return dict(score=sum(scores.values()),scores=scores,timeline=timeline,risks=sorted(risks),
                mood=Counter(r['mood'] for r in rows).most_common(1)[0][0] if music else None,
                repairs=sum(p.get('repairs',0) for p in programs))
