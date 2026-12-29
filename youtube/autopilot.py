"""Tashkent production limits and private Studio reports. No uploads here."""
import base64
import gzip
import hashlib
import json
import math
import os
import re
import subprocess
import uuid
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

TZ = ZoneInfo('Asia/Tashkent')
DEFAULT = dict(enabled=False, count=10, start='01:00', target=50, daily=8000,
               monthly=50000, reserve=500, mode='random', manual=[], telegram=False)


def settings(sync):
    result = subprocess.run(['node','youtube/pilot_commands.mjs'],input=sync,text=True,
        capture_output=True,timeout=35,check=True,env={'PATH':os.environ['PATH']})
    c=json.loads(result.stdout) or DEFAULT
    for key,limit in [('count',20),('target',500),('daily',10000000),('monthly',50000),('reserve',10000000)]:
        if type(c[key]) is not int or not (0 if key=='reserve' else 1)<=c[key]<=limit:
            raise ValueError(key)
    if (c.get('engine','auto') not in ('auto','opAuto') or c.get('format','short') not in ('short','long','mix') or c['mode'] not in ('smart','manual','random') or type(c['enabled']) is not bool
        or type(c['telegram']) is not bool or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',c['start'])
        or not isinstance(c['manual'],list) or not all(isinstance(x,str) for x in c['manual'])):
        raise ValueError('settings')
    return c


def category(row):
    return (row.get('category') or {}).get('name','Boshqa')


def words(title):
    return set(re.findall(r'\w+',title.lower()))-set('what if the a an to of and you your could were was in on'.split())


def learn(rows,stats,rivals):
    names={' '.join(sorted(words(r['title']))):category(r) for r in rows}
    best=[]
    weights=Counter()
    for v in stats.get('periods',{}).get('28',{}).get('videos',[]):
        title=stats.get('meta',{}).get(v['video'],{}).get('title','')
        if not title:
            continue
        score=math.log1p(v['views'])*(1+v.get('averageViewDuration',0)/55)+3*(v.get('subscribersGained',0)-v.get('subscribersLost',0))
        best.append((score,title))
        cat=names.get(' '.join(sorted(words(title))))
        if cat:
            weights[cat]+=score
    trends=[r['title'] for r in sorted(rivals.get('videos',{}).values(),key=lambda r:-r['score'])
            if r['channel']!=rivals.get('own')][:15]
    return dict(best=[title for _,title in sorted(best,reverse=True)[:10]],trends=trends,weights=dict(weights))


def shelf(row):
    return 'long' if float(row.get('seconds') or 0)>120 else 'short'


def prioritize(rows,pilot):
    cfg=pilot.get('config',DEFAULT)

    order={src:i for i,src in enumerate(cfg['manual'])}
    signals=pilot.get('signals',{})
    for row in rows:
        row.pop('_rank',None)
        if cfg['mode']=='manual':
            row['_rank']=order.get(row['src'])
        elif cfg.get('enabled') and cfg.get('format','short') not in ('mix',shelf(row)):
            row['_rank']=None
        elif cfg['mode']=='smart':
            tokens=words(row['title'])
            related=sum(len(tokens & words(t)) for t in signals.get('best',[])+signals.get('trends',[]))
            row['_rank']=-signals.get('weights',{}).get(category(row),0)-related


def date(ms):
    return datetime.fromtimestamp(ms/1000,TZ).date().isoformat()


def spending(state,day):
    total=month=0
    for j in state['jobs'].values():
        if j.get('requested'):
            stamp=date(j.get('requestedAt',j['created']))
            amount=float(j.get('cost') or j.get('reserved') or j.get('estimate',0))
            if not math.isfinite(amount) or amount<0:
                raise ValueError('Invalid cost')
            if stamp==day:
                total+=amount
            if stamp[:7]==day[:7]:
                month+=amount
    return math.ceil(total*100)/100,math.ceil(month*100)/100


def budget(state,c,amount,day):
    daily,monthly=spending(state,day)
    if amount>state['balance']-c['reserve']:
        return 'Vibi zaxirasi kam'
    if daily+amount>c['daily']:
        return 'Kunlik limit'
    if monthly+amount>min(50000,c['monthly']):
        return 'Oylik limit'
    return ''


def inventory(rows,ledger,checked,kind="mix"):
    taken={r['digest'] for r in ledger.values()}
    taken.update(r['digest'] for r in rows if r['src'] in checked)
    return len({r['digest'] for r in rows if kind in ('mix',shelf(r)) and r['src'] not in ledger and r['digest'] not in taken})


def reason(state,now):
    p=state['pilot']
    c=p['config']
    day=now.date().isoformat()
    if not c['enabled']:
        return 'Yaratish o‘chiq'
    if now.strftime('%H:%M')<c['start']:
        return 'Boshlanish vaqti kutilmoqda'
    if p['stock']+p['pending']>=c['target']:
        return 'Zaxira yetarli'
    if sum(j.get('pilotDay')==day for j in state['jobs'].values())>=c['count']:
        return 'Kunlik buyurtmalar tugadi'
    return budget(state,c,math.ceil(680*max(1,state.get('rate',1))*1.1),day) or 'Yaratishga tayyor'


def plan(state,now):
    p=state['pilot']
    day=now.date().isoformat()
    if reason(state,now)!='Yaratishga tayyor':
        return
    slot=1+sum(j.get('pilotDay')==day for j in state['jobs'].values())
    group=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch:pilot:'+day)
    uid=str(uuid.uuid5(group,str(slot)))
    stamp=int(now.timestamp()*1000)
    signals=p['signals']
    trends=signals['trends']
    top=signals['best']
    cues=[xs[(slot-1)%len(xs)] for xs in (trends,top) if xs]
    mode=p['config'].get('format','short')
    wide=mode=='long' or (mode=='mix' and slot%2==0)
    return dict(id=uid,group=str(group),created=stamp,priority=stamp,changed=stamp,version='pilot:'+uid,
        action='start',mode='auto',pilotDay=day,topic='Original science mystery',variation=f'{day}/{slot}',
        signals=cues,settings=dict(style=p['config'].get('engine','auto'),quality=1080,fps=30,seconds=180 if wide else 55,ratio='16:9' if wide else '9:16',review=False,
            subtitles=True,music=True,effects=True,publish='auto',language='en'))


def style_stats(rows,ledger,stats):
    # Prefer exact channel video IDs. Allow unique title matches for manual uploads.
    ids={}
    titles={}
    for row in rows:
        vid=ledger.get(row['src'],{}).get('id')
        style=row.get('methods') or [row.get('style','classic')]
        if vid:
            ids[vid]=style
        key=row['title'].casefold().strip()
        titles[key]=style if key not in titles else None
    totals={}
    for item in stats.get('periods',{}).get('28',{}).get('videos',[]):
        vid=item['video']
        name=stats.get('meta',{}).get(vid,{}).get('title','').casefold().strip()
        style=ids.get(vid) or titles.get(name)
        if not style:
            continue
        for method in set(style):
            t=totals.setdefault(method,dict(n=0,views=0,gained=0))
            t['n']+=1
            t['views']+=item['views']
            t['gained']+=item.get('subscribersGained',0)
    return totals


def recount(state,rows,ledger,checked):
    p=state['pilot']
    c=p['config']
    mode=c.get('format','short')
    p['stocks']={k:inventory(rows,ledger,checked,k) for k in ('short','long')}
    p['stock']=inventory(rows,ledger,checked,mode)
    p['pending']=sum(j['status'] in ('working','queued','review','paused')
                     and not j.get('pilotDay') and j['settings'].get('publish')=='auto'
                     and mode in ('mix',shelf(j['settings'])) for j in state['jobs'].values())


def snapshot(store,state,rows,ledger,checked):
    p=state.setdefault('pilot',{})
    c=settings(store.sync)
    old=p.get('config',DEFAULT)
    if c['telegram'] and not old['telegram']:
        p['notifyFrom']=c['changed']
    if (c.get('changed',0),c.get('version',''))<(old.get('changed',0),old.get('version','')):
        raise ValueError('stale')
    p['config']=c
    recount(state,rows,ledger.state,checked)
    try:
        raw=base64.b64decode(ledger.request('?ref=youtube-state',file='analytics.bin')['content'])
        key=hashlib.sha256(('youtube-analytics:'+store.sync).encode()).digest()
        stats=json.loads(AESGCM(key).decrypt(raw[:12],raw[12:],None))
    except Exception:
        stats={}
        print('::warning::Analytics unavailable')
    raw=store.read('rivals.bin',True)
    if stats.get('recent') is not None:
        p['viewsSnapshot']=dict(at=stats['updated'],rows=stats['recent'])
    styles=style_stats(rows+[r for r in state['rows'] if not r.get('eligible')],ledger.state,stats)
    p['styleStats']=styles
    p['styleRanking']=sorted((k for k in styles if k!='classic' and styles[k]['n']>=2),
                             key=lambda k:-styles[k]['views']/styles[k]['n'])
    p['signals']=learn(rows,stats,json.loads(gzip.decompress(raw)) if raw else {})
    p['blocked']=[s for s in ledger.state]
    p['connected']=bool(os.getenv('TELEGRAM_BOT_TOKEN') and os.getenv('TELEGRAM_CHAT_ID'))


def report(state,ledger,now):
    p=state['pilot']
    day=now.date().isoformat()
    cost,month=spending(state,day)
    created=sum(date(r['created'])==day for r in state['rows'])
    uploaded=sum(date(r['timestamp'])==day for r in ledger.values() if r.get('timestamp'))
    p.update(day=day,spent=cost,month=month,created=created,uploaded=uploaded,
        updated=int(now.timestamp()),status=reason(state,now),best=p['signals']['best'][:3],
        remaining=int(state['balance']/max(1,state.get('rate',1)*680)))
    history=p.setdefault('history',{})
    history[day]=dict(created=created,uploaded=uploaded,stock=p['stock'],spent=cost)
    p['history']=dict(sorted(history.items())[-30:])


def public(p):
    return {**{k:p[k] for k in ('stock','pending','created','uploaded','updated','day','best')},
        'stocks':p.get('stocks',{}),
        'config':{**{k:p['config'].get(k,'short') for k in ('enabled','count','start','target','mode','format')},
                  'engine':p['config'].get('engine','auto')},
        'history':{d:{k:v[k] for k in ('stock','created','uploaded')} for d,v in p['history'].items()}}


def views_message(p):
    snapshot=p.get('viewsSnapshot')
    if not snapshot or not snapshot['rows']:
        return None
    at=datetime.fromisoformat(snapshot['at']).astimezone(TZ)
    if not 0 <= p['updated']-int(at.timestamp()) <= 12*3600:
        return None
    rows=sorted(snapshot['rows'],key=lambda r: r['views'] if r['views'] is not None else -1,reverse=True)
    previous=p.get('reportedViews',{})
    def number(value):
        return '—' if value is None else f'{value:,}'.replace(',', ' ')
    counts={r['id']:r['views'] for r in rows if r['views'] is not None}
    lines=['📊 Quvonch Studio  •  YouTube',at.strftime('%d.%m.%Y  ·  %H:%M  ·  Toshkent'),
           '',f'Oxirgi {len(rows)} ta ochiq video']
    if counts:
        scope='Jami' if len(counts)==len(rows) else f'Ma’lum {len(counts)} ta videoda'
        lines.append(f'{scope} · {number(sum(counts.values()))} ta ko‘rish')
    lines+=['','🏆 Ko‘rishlar bo‘yicha reyting' if counts else 'Videolar']
    for i,row in enumerate(rows,1):
        title=' '.join(row['title'].split())[:100]
        count=row['views']
        rank=['🥇','🥈','🥉'][i-1] if i<=3 and count is not None else f'{i}.'
        lines.append(f'{rank} {title}')
        label=f'    👁 {number(count)}'
        if count is not None and row['id'] in previous:
            delta=count-previous[row['id']]
            label+='   ·   '+('+' if delta>0 else '')+number(delta)
        elif previous:
            label+='   ·   Yangi'
        lines.append(label)
        lines.append(f"    👍 {number(row.get('likes'))}   💬 {number(row.get('comments'))}   👤 {number(row.get('subscribers'))}")
    lines+=['','👁 Ko‘rishlar · 👍 Layklar · 💬 Izohlar', '👤 Video orqali yangi obunachilar']
    cutoff=rows[0].get('subscriberThrough')
    if cutoff:
        lines.append('Obunalar '+datetime.fromisoformat(cutoff).strftime('%d.%m.%Y')+' gacha (YouTube vaqti).')
    if any(r.get(k) is None for r in rows for k in ('views','likes','comments','subscribers')):
        lines.append('— YouTube ma’lumot bermagan yoki hali yangilamagan.')
    if previous:
        lines+=['+ / −  Avvalgi hisobotdan beri ko‘rishlar o‘zgarishi.',
                'Yangi — avvalgi ro‘yxatda bo‘lmagan video.']
    return '\n'.join(lines), counts


def send_render(state,uid):
    sent=state.setdefault('pilot',{}).setdefault('sent',[])
    key=uid+'ready'
    if key not in sent:
        deliver_events(sent,{key:state['jobs'][uid]['renderMessage']})


def notify(state,ledger):
    p=state['pilot']
    if not p['config']['telegram'] or not p['connected']:
        return
    events={}
    since=p.get('notifyFrom',p['config']['changed'])
    for src,r in ledger.items():
        if r.get('timestamp',0)>=since:
            events[src]='YouTube · '+r['status']+' · '+str(r.get('id',''))
    for j in state['jobs'].values():
        if j['created']>=since and j['status'] in ('ready','error'):
            events[j['id']+j['status']]=j.get('renderMessage') or j['stage']+' · '+j['title']
    if state['balance']<p['config']['reserve']+680*state.get('rate',1):
        events['low'+p['day']]='Vibi krediti kam'
    for day,h in p['history'].items():
        if date(since)<=day<p['day']:
            events[day]=f"{day} · Tayyor {h['created']} · YouTube {h['uploaded']} · Zaxira {h['stock']} · Kredit {h['spent']}"
    deliver_events(p.setdefault('sent',[]),events)


def deliver_events(sent,events):
    import requests
    keys=[]
    lines=['Quvonch Studio']
    for key,value in events.items():
        if key in sent:
            continue
        line=value[:350]
        if len(keys)==12 or len(('\n'.join(lines+[line])).encode('utf-16-le'))>8000:
            break
        keys.append(key)
        lines.append(line)
    if not keys:
        return
    try:
        r=requests.post('https://api.telegram.org/bot'+os.environ['TELEGRAM_BOT_TOKEN']+'/sendMessage',
            json=dict(chat_id=os.environ['TELEGRAM_CHAT_ID'],text='\n'.join(lines),disable_web_page_preview=True),
            timeout=10,allow_redirects=False)
        if r.ok and r.json().get('ok'):
            sent.extend(keys)
            return
    except Exception:
        pass
    print('::warning::Telegram delivery failed')
