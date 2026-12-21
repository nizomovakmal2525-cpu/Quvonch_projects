"""Independent daily Telegram digest. Only scheduled runs may deliver it."""
import json
import os
import time
from datetime import datetime
from pathlib import Path

import requests
from analytics import SealedBox, TRANSPORT, access, client, recipient, recent_views, add_subscribers
from autopilot import TZ, views_message
from film_store import Films

FILE = 'evening.bin'


def delay(now):
    local = now.astimezone(TZ)
    return (local.replace(hour=21, minute=0, second=0, microsecond=0) - local).total_seconds()


def prepare(state, now, rows, older):
    text, counts = views_message(dict(updated=now.timestamp(), reportedViews=state.get('counts',{}),
                                      viewsSnapshot=dict(at=now.isoformat(),rows=rows)))
    pending=[]
    updates=[]
    for row in older+rows:
        if 'published' not in row:
            continue
        if row in older and row.get('subscribers') is not None:
            title=' '.join(row['title'].split())[:75]
            line=f"👤 {row['subscribers']} · {title}"
            header="Avvalgi videolar · yangi obunachilar"
            if not updates and row.get('subscriberThrough'):
                header+=' ('+row['subscriberThrough']+' gacha)'
            candidate=text+('\n\n'+header if not updates else '')+'\n'+line
            if len(candidate.encode('utf-16-le'))<=8100:
                updates.append(row['id'])
                text=candidate
                continue
        if row in older or row.get('subscribers') is None:
            pending.append({k:row[k] for k in ('id','title','published')})
    return text, counts, pending[-100:]


def deliver(store, state, now, rows, token, chat, older=None):
    day = now.astimezone(TZ).date().isoformat()
    if delay(now)>0 or state.get('day')==day:
        return
    text, counts, pending = prepare(state,now,rows,older or [])
    if not token or not chat.isdecimal() or int(chat)<=0:
        raise ValueError('Invalid Telegram settings')
    # Reserve before POST. A lost response must not cause a second message.
    def save(data):
        store.write(FILE,json.dumps(data).encode())
    save(dict(state,day=day,status='pending'))
    result = requests.post('https://api.telegram.org/bot'+token+'/sendMessage',
        json=dict(chat_id=chat,text=text,disable_web_page_preview=True),timeout=20,allow_redirects=False)
    if result.status_code in (400,401,403,429):
        save(state)
        raise RuntimeError('Rejected')
    data=result.json()
    message=data['result']
    if not (data['ok'] and message['message_id']>0 and str(message['chat']['id'])==chat
            and message['chat']['type']=='private' and message['text']==text):
        raise RuntimeError('Receipt')
    save(dict(day=day,status='sent',counts=counts,waiting=pending))
    print('::notice::Telegram confirmed daily views report')


def main():
    scheduled=os.environ.get('GITHUB_EVENT_NAME')=='schedule'
    now=datetime.now(TZ)
    wait=delay(now)
    if scheduled:
        if wait>600:
            return
        if wait>0:
            time.sleep(wait)
    auth=json.loads(os.environ.pop('YOUTUBE_OAUTH_JSON'))
    worker=json.loads(SealedBox(recipient(auth['refresh_token'],TRANSPORT)).decrypt(
        Path('youtube/worker.sealed').read_bytes()))
    store=Films(worker['sync'])
    state=json.loads(store.read(FILE,True) or b'{}')
    if scheduled and state.get('day')==now.date().isoformat():
        if state.get('status')=='pending':
            raise RuntimeError('Unconfirmed Telegram receipt')
        return
    config=store.load()['pilot']['config']
    if not config['telegram']:
        print('::notice::Telegram is disabled in Studio')
        return
    get=client(access(json.loads(os.environ.pop('ANALYTICS_JSON'))))
    info=get('channels',part='contentDetails',mine='true')['items']
    if len(info)!=1 or info[0]['id']!=worker['channel']:
        raise ValueError('Channel mismatch')
    rows=recent_views(get,worker['channel'],info[0]['contentDetails']['relatedPlaylists']['uploads'])
    if not rows or not any(r['views'] is not None for r in rows):
        raise ValueError('No data')
    current={r['id'] for r in rows}
    older=[dict(r) for r in state.get('waiting',[]) if r['id'] not in current]
    add_subscribers(get,rows+older,datetime.now(TZ))
    now=datetime.now(TZ)
    if scheduled:
        deliver(store,state,now,rows,os.environ['TOKEN'].strip(),os.environ['CHAT'].strip(),older)
    else:
        text,counts,pending=prepare(state,now,rows,older)
        print(f'::notice::Waiting for delayed subscriber data on {len(pending)} videos')
        if len(text.encode('utf-16-le'))>8192:
            raise ValueError('Length')
        for metric in ('likes','comments','subscribers','subscriberThrough'):
            available=sum(row.get(metric) is not None for row in rows)
            print(f'::notice::{metric} available for {available}/{len(rows)} videos')
        print(f'::notice::Telegram enabled. 21:00 Tashkent preview OK for {len(counts)} videos. No message sent.')


if __name__=='__main__':
    try:
        main()
    except Exception as exc:
        raise SystemExit('::error::Evening report failed. '+type(exc).__name__) from None
