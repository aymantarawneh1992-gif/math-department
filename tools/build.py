"""Build the encrypted data layer of the math department portal.
usage: python3 build.py <private_dir> <site_dir>
private_dir (NEVER committed): passwords.json, keys_raw.json, terms.json,
  terms/<term>/public.json, terms/<term>/teachers/<key>.json, terms/<term>/img/<key>/*.jpg
site_dir/data gets: keys.json, terms.json, <term>/public.json, <term>/<key>.enc, <term>/img/<key>/<name>.enc
"""
import sys, os, json, base64, secrets, hashlib, shutil, string
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
ITER = 210000
TEACHERS = [('ayman','Ayman AL-Tarawneh','10G3 · 10G4 · 11A1'),('samir','Samir Mohammed','9G1 · 9G2 · 9G3 · 9G4'),('ahmedk','Ahmed Abdelkader','9A1 · 9G5 · 9G6'),('ahmada','Ahmad Alommari','11G1 · 9G7 · 9G8 · 9G9'),('sakkaf','Mohammed Alsakkaf','10G1 · 10G2 · 10G8 · 10G9'),('hamdoni','Mohammad Hamdoni','10A1 · 10G5 · 10G6 · 10G7'),('raman','Raman Khatwal','11G2 · 11G3 · 11G4 · 11G5'),('medhat','Medhat Sayed','12A1 · 12A2 · 12G1'),('mina','Mina Fali Kirolos','12G2 · 12G3 · 12G4')]
b64 = lambda b: base64.b64encode(b).decode()
def kdf(pw, salt):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw.encode())
def wrap(secret: bytes, pw: str):
    salt, iv = secrets.token_bytes(16), secrets.token_bytes(12)
    return {'salt': b64(salt), 'iv': b64(iv), 'ct': b64(AESGCM(kdf(pw, salt)).encrypt(iv, secret, None))}
def enc(key: bytes, data: bytes) -> bytes:
    iv = secrets.token_bytes(12); return iv + AESGCM(key).encrypt(iv, data, None)
def pw_gen():
    a = string.ascii_letters + string.digits
    a = ''.join(c for c in a if c not in 'O0Il1')
    return ''.join(secrets.choice(a) for _ in range(10))
def main(P, S):
    os.makedirs(P, exist_ok=True)
    pp = os.path.join(P, 'passwords.json'); kp = os.path.join(P, 'keys_raw.json')
    pws = json.load(open(pp, encoding='utf-8')) if os.path.exists(pp) else {}
    keys = json.load(open(kp)) if os.path.exists(kp) else {}
    for k, *_ in TEACHERS:
        pws.setdefault(k, pw_gen()); keys.setdefault(k, b64(secrets.token_bytes(32)))
    pws.setdefault('leads', pw_gen())
    json.dump(pws, open(pp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(keys, open(kp, 'w'), indent=1)
    D = os.path.join(S, 'data'); os.makedirs(D, exist_ok=True)
    kr = {'v': 1, 'iter': ITER, 'teachers': {}, 'leads': None}
    # keyring: deterministic re-wrap only when password changed (avoid churn): keep previous if same
    prev = {}
    pk = os.path.join(D, 'keys.json')
    if os.path.exists(pk):
        try: prev = json.load(open(pk))
        except Exception: prev = {}
    fp = lambda s: hashlib.sha256(s.encode()).hexdigest()[:16]
    meta = json.load(open(os.path.join(P,'keyring_meta.json'))) if os.path.exists(os.path.join(P,'keyring_meta.json')) else {}
    newmeta = {}
    for k, name, sec in TEACHERS:
        sig = fp(pws[k] + keys[k])
        if meta.get(k) == sig and prev.get('teachers', {}).get(k):
            kr['teachers'][k] = prev['teachers'][k]
        else:
            kr['teachers'][k] = {'name': name, 'w': wrap(base64.b64decode(keys[k]), pws[k])}
        newmeta[k] = sig
    allkeys = json.dumps(keys).encode(); sig = fp(pws['leads'] + allkeys.decode())
    kr['leads'] = prev['leads'] if meta.get('leads') == sig and prev.get('leads') else wrap(allkeys, pws['leads'])
    newmeta['leads'] = sig
    json.dump(newmeta, open(os.path.join(P,'keyring_meta.json'),'w'))
    json.dump(kr, open(pk, 'w'), separators=(',', ':'))
    terms = json.load(open(os.path.join(P, 'terms.json'), encoding='utf-8'))
    json.dump(terms, open(os.path.join(D, 'terms.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for t in terms['terms']:
        tid = t['id']; TP = os.path.join(P, 'terms', tid); TD = os.path.join(D, tid)
        if os.path.isdir(TD): shutil.rmtree(TD)
        os.makedirs(TD, exist_ok=True)
        pub = os.path.join(TP, 'public.json')
        json.dump(json.load(open(pub, encoding='utf-8')) if os.path.exists(pub) else {}, open(os.path.join(TD, 'public.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        for k, name, sec in TEACHERS:
            key = base64.b64decode(keys[k])
            src = os.path.join(TP, 'teachers', k + '.json')
            d = json.load(open(src, encoding='utf-8')) if os.path.exists(src) else {}
            d.setdefault('key', k); d.setdefault('name', name); d.setdefault('sections', sec); d.setdefault('weeks', []); d.setdefault('evidence', [])
            # images
            imgdir = os.path.join(TP, 'img', k); out_img = os.path.join(TD, 'img', k)
            for ev in d['evidence']:
                f = ev.get('file')
                if f and os.path.exists(os.path.join(imgdir, f)):
                    os.makedirs(out_img, exist_ok=True)
                    nm = hashlib.sha256((k + f).encode()).hexdigest()[:12] + '.enc'
                    open(os.path.join(out_img, nm), 'wb').write(enc(key, open(os.path.join(imgdir, f), 'rb').read()))
                    ev['img'] = f'data/{tid}/img/{k}/{nm}'
                ev.pop('file', None)
            open(os.path.join(TD, k + '.enc'), 'wb').write(enc(key, json.dumps(d, ensure_ascii=False).encode()))
    print('built', [t['id'] for t in terms['terms']])
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
