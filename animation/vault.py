"""Seal library additions offline with the public key. No login secret needed to publish."""
import os, json, base64, hashlib, getpass, zipfile, struct, io
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'docs'
VAULT=SITE/'vault'
SOURCE=ROOT/'.studio'
ACCOUNT=SITE/'account.json'
oaep=padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=None)

def b64(x):
    return base64.b64encode(x).decode()

def initialize():
    if ACCOUNT.exists():
        raise ValueError('Account already configured')
    login=input('Login: ').strip()
    password=getpass.getpass('Password: ')
    assert login and password
    ACCOUNT.write_text(json.dumps(make_account(login,password))+'\n')

def make_account(login,password,**permissions):
    private=rsa.generate_private_key(public_exponent=65537,key_size=3072)
    public=private.public_key().public_bytes(ser.Encoding.PEM,ser.PublicFormat.SubjectPublicKeyInfo)
    inner=dict(pk=b64(private.private_bytes(ser.Encoding.DER,ser.PrivateFormat.PKCS8,ser.NoEncryption())),
               sync=b64(os.urandom(32)),**permissions)
    salt,iv=os.urandom(24),os.urandom(12)
    rounds=1200000
    key=hashlib.pbkdf2_hmac('sha256',(login+'\0'+password).encode(),salt,rounds,32)
    wrapped=AESGCM(key).encrypt(iv,json.dumps(inner).encode(),b'studio-v1')
    return dict(salt=b64(salt),iv=b64(iv),rounds=rounds,wrapped=b64(wrapped),public=public.decode())

def viewer_access(sync):
    from cryptography.hazmat.primitives.asymmetric import ec
    def derive(prefix):
        return hashlib.sha256((prefix+sync).encode()).digest()
    def public(prefix):
        signer=ec.derive_private_key(int.from_bytes(derive(prefix),'big'),ec.SECP256K1())
        return signer.public_key().public_numbers().x.to_bytes(32,'big').hex()
    # Independent read keys. Neither signing seed is shared with viewers.
    return dict(pubkey=public('sign:'),aes=b64(derive('encrypt:')),
                control=public('youtube-control-sign:'),controlKey=b64(derive('youtube-control-key:')),
                calendar=b64(derive('youtube-panel:')))


def add_viewer(owner, password, viewer, viewer_password):
    account=json.loads(ACCOUNT.read_text())
    if not viewer or not viewer_password or viewer==owner or 'viewer' in account:
        raise ValueError('Invalid or existing viewer')
    key=hashlib.pbkdf2_hmac('sha256',(owner+'\0'+password).encode(),base64.b64decode(account['salt']),account['rounds'],32)
    inner=json.loads(AESGCM(key).decrypt(base64.b64decode(account['iv']),base64.b64decode(account['wrapped']),b'studio-v1'))
    account['viewer']=make_account(viewer,viewer_password,reader=viewer_access(inner['sync']))
    ACCOUNT.write_text(json.dumps(account)+'\n')

def seal(data,name,public,worker=None):
    nonce=os.urandom(12)
    key=os.urandom(32)
    if worker:
        pub,keys=worker
        keys[hashlib.sha256(name.encode()).hexdigest()]=b64(pub.encrypt(key,oaep))
    return public.encrypt(key,oaep)+nonce+AESGCM(key).encrypt(nonce,data,name.encode())

def compact_archive(name, data, sources):
    """Keep all ZIP headers, TXT, CSV and offsets intact. Reuse the sealed MP4 files."""
    pieces=[]
    offset=0
    with zipfile.ZipFile(io.BytesIO(data)) as bundle:
        for entry in sorted(bundle.infolist(),key=lambda item:item.header_offset):
            if not entry.filename.endswith('.mp4'):
                continue
            if entry.compress_type!=zipfile.ZIP_STORED:
                return data
            src=sources[(name,entry.filename)]
            n,extra=struct.unpack_from('<HH',data,entry.header_offset+26)
            start=entry.header_offset+30+n+extra
            end=start+entry.file_size
            if data[start:end]!=(SOURCE/src).read_bytes():
                raise ValueError(src)
            pieces.extend([b64(data[offset:start]),src])
            offset=end
    pieces.append(b64(data[offset:]))
    return b'QZIP1'+json.dumps(pieces).encode()


def publish(rows):
    account=json.loads(ACCOUNT.read_text())
    publish_to(rows,VAULT,account)
    if 'viewer' in account:
        publish_to(rows,VAULT/'view',account['viewer'],viewer=True)

def publish_to(rows,folder,account,viewer=False):
    folder.mkdir(exist_ok=True)
    public=ser.load_pem_public_key(account['public'].encode())
    processed=set()
    manifest=folder/'index.json'
    index=json.loads(manifest.read_text()) if manifest.exists() else {}
    worker=None
    envelopes=ROOT/'youtube/media-keys.json'
    if not viewer and folder==ROOT/'docs/vault' and envelopes.exists():
        worker=(ser.load_pem_public_key(envelopes.with_name('media.pem').read_bytes()),
                json.loads(envelopes.read_text()))
    def put(name,data):
        ident=hashlib.sha256(name.encode()).hexdigest()
        digest=hashlib.sha256(data).hexdigest()
        path=folder/(ident+'.bin')
        if index.get(ident)==digest and path.exists():
            return
        temp=path.with_suffix('.tmp')
        eligible=name.startswith('catalog/') or name.lower().endswith('.mp4')
        temp.write_bytes(seal(data,name,public,worker if eligible else None))
        temp.replace(path)
        index[ident]=digest
    # A separate encrypted catalog per batch allows appending without decrypting older entries.
    sources={(r.get('archive'),Path(r['src']).name):r['src'] for r in rows}
    if viewer:
        if __package__:
            from .previews import publish_previews
        else:
            from previews import publish_previews
        publish_previews(rows,SOURCE,index,put,folder)
        rows=[{k:v for k,v in r.items() if k!='archive'} for r in rows]
    for row in rows:
        for field in (('poster',) if viewer else ('src','poster','archive')):
            name=row.get(field)
            if name and name not in processed:
                data=(SOURCE/name).read_bytes()
                if field=='archive' and row['pack']>=16:
                    data=compact_archive(name,data,sources)
                put(name,data)
                processed.add(name)
    batches={}
    for row in rows:
        group=str(row['pack']) if row['pack'] else hashlib.sha256(row['src'].encode()).hexdigest()
        batches.setdefault('catalog/'+group,[]).append(row)
    groups=index.setdefault('groups',[])
    for ident,batch in reversed(list(batches.items())):
        put(ident,json.dumps(batch,ensure_ascii=False).encode())
        if ident not in groups: groups.insert(0,ident)
    for name in ['library/index.html','index.html']:
        if (ROOT/'web'/name).exists():
            put(name,(ROOT/'web'/name).read_bytes())
    for path in ([] if viewer else SOURCE.glob('Quvonch-*')):
        if path.name not in processed:
            put(path.name,path.read_bytes())
    if worker:
        envelopes.write_text(json.dumps(worker[1],indent=1)+'\n')
    manifest.write_text(json.dumps(index,indent=1)+'\n')

if __name__=='__main__':
    initialize()
