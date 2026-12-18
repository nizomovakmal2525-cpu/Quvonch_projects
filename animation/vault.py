"""Seal library additions offline with the public key. No login secret needed to publish."""
import os, json, base64, hashlib, getpass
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
    private=rsa.generate_private_key(public_exponent=65537,key_size=3072)
    public=private.public_key().public_bytes(ser.Encoding.PEM,ser.PublicFormat.SubjectPublicKeyInfo)
    inner=dict(pk=b64(private.private_bytes(ser.Encoding.DER,ser.PrivateFormat.PKCS8,ser.NoEncryption())),
               sync=b64(os.urandom(32)))
    salt,iv=os.urandom(24),os.urandom(12)
    rounds=1200000
    key=hashlib.pbkdf2_hmac('sha256',(login+'\0'+password).encode(),salt,rounds,32)
    wrapped=AESGCM(key).encrypt(iv,json.dumps(inner).encode(),b'studio-v1')
    ACCOUNT.write_text(json.dumps(dict(salt=b64(salt),iv=b64(iv),rounds=rounds,wrapped=b64(wrapped),public=public.decode()))+'\n')

def seal(data,name,public):
    nonce=os.urandom(12)
    key=os.urandom(32)
    return public.encrypt(key,oaep)+nonce+AESGCM(key).encrypt(nonce,data,name.encode())

def publish(rows):
    VAULT.mkdir(exist_ok=True)
    public=ser.load_pem_public_key(json.loads(ACCOUNT.read_text())['public'].encode())
    processed=set()
    manifest=VAULT/'index.json'
    index=json.loads(manifest.read_text()) if manifest.exists() else {}
    def put(name,data):
        ident=hashlib.sha256(name.encode()).hexdigest()
        digest=hashlib.sha256(data).hexdigest()
        path=VAULT/(ident+'.bin')
        if index.get(ident)==digest and path.exists():
            return
        temp=path.with_suffix('.tmp')
        temp.write_bytes(seal(data,name,public))
        temp.replace(path)
        index[ident]=digest
    # A separate encrypted catalog per batch allows appending without decrypting older entries.
    for row in rows:
        for field in ('src','poster','archive'):
            name=row.get(field)
            if name and name not in processed:
                put(name,(SOURCE/name).read_bytes())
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
    for path in SOURCE.glob('Quvonch-*'):
        if path.name not in processed:
            put(path.name,path.read_bytes())
    manifest.write_text(json.dumps(index,indent=1)+'\n')

if __name__=='__main__':
    initialize()
