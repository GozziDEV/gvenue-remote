"""Firma una entrega para el botón «Actualizar» y sube gvr-update.json + .sig a su Release.

Uso:  python firmar.py gvr-1.5.3-4 <carpeta-de-trabajo>
La clave privada vive en kvm (/opt/rustdesk/update-key/) y no sale de ahí: allá solo viaja lo que se firma.
Token de GitHub: el que ya tiene git (git credential fill).
"""
import base64, datetime, hashlib, json, pathlib, re, subprocess, sys, urllib.request

REPO = 'GozziDEV/gvenue-remote'
KEY = '/opt/rustdesk/update-key/gvr-update.pem'
KEY_ID = 'gvenue-2026'
CONTEXT = b'RustDesk update metadata v1\n'   # lo exige src/update_metadata.rs

tag, work = sys.argv[1], pathlib.Path(sys.argv[2])
m = re.fullmatch(r'gvr-(\d+\.\d+\.\d+-\d+)', tag)
if not m:
    sys.exit('tag esperado: gvr-X.Y.Z-N')
version = m.group(1)
work.mkdir(parents=True, exist_ok=True)

cred = subprocess.run(['git', 'credential', 'fill'], input='protocol=https\nhost=github.com\n\n',
                      capture_output=True, text=True, check=True).stdout
token = re.search(r'^password=(.*)$', cred, re.M).group(1)


def api(url, data=None, method=None, ctype='application/json', accept='application/vnd.github+json'):
    req = urllib.request.Request(url, data=data, method=method, headers={
        'Authorization': 'Bearer ' + token, 'Accept': accept, 'Content-Type': ctype, 'User-Agent': 'gvr-firmar'})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


release = json.loads(api(f'https://api.github.com/repos/{REPO}/releases/tags/{tag}'))
assets = {a['name']: a for a in release['assets']}
exe = next(n for n in assets if n.endswith('.exe'))
url = f'https://github.com/{REPO}/releases/download/{tag}/{exe}'
with urllib.request.urlopen(url, timeout=600) as r:
    binary = r.read()
digest = hashlib.sha256(binary).hexdigest()
with urllib.request.urlopen(f'https://github.com/{REPO}/releases/download/{tag}/SHA256SUMS.txt', timeout=60) as r:
    if digest not in r.read().decode():
        sys.exit('el exe no coincide con SHA256SUMS.txt')
(work / f'{tag}.exe').write_bytes(binary)

metadata = json.dumps({
    'schema_version': 1, 'app': 'rustdesk', 'package_id': 'rustdesk', 'version': version, 'release_id': tag,
    'published_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    'signature_key_id': KEY_ID,
    'artifacts': [{'platform': 'windows', 'arch': 'x86_64', 'format': 'exe', 'url': url, 'file_name': exe,
                   'size': len(binary), 'sha256': digest}],
}, indent=1).encode()


def kvm(script, payload):
    return subprocess.run(['ssh', 'kvm', script], input=payload, capture_output=True, check=True).stdout


sig = kvm(f'f=$(mktemp); cat > "$f"; sudo openssl pkeyutl -sign -inkey {KEY} -rawin -in "$f"; r=$?; rm -f "$f"; exit $r',
          CONTEXT + metadata)
if len(sig) != 64:
    sys.exit(f'firma de {len(sig)} bytes (esperaba 64)')

# Control: la firma tiene que validar con la clave PÚBLICA que está escrita en el código del programa.
src = (pathlib.Path(__file__).resolve().parent.parent / 'src' / 'update_metadata.rs').read_text(encoding='utf-8')
block = re.search(r'const TRUSTED_UPDATE_KEYS.*?public_key: \[(.*?)\]', src, re.S).group(1)
public = bytes(int(x) for x in re.findall(r'\d+', block))
der = bytes.fromhex('302a300506032b6570032100') + public
check = kvm('d=$(mktemp -d); cat > "$d/all"; head -c 44 "$d/all" > "$d/pub"; head -c 108 "$d/all" | tail -c 64 > "$d/sig"; '
            'tail -c +109 "$d/all" > "$d/msg"; openssl pkeyutl -verify -pubin -keyform DER -inkey "$d/pub" -rawin '
            '-in "$d/msg" -sigfile "$d/sig"; r=$?; rm -rf "$d"; exit $r', der + sig + CONTEXT + metadata)
print(check.decode().strip())

signature = json.dumps({'schema_version': 1, 'algorithm': 'ed25519', 'key_id': KEY_ID,
                        'signature': base64.b64encode(sig).decode()}).encode()
upload = release['upload_url'].split('{')[0]
for name, body in (('gvr-update.json', metadata), ('gvr-update.json.sig', signature)):
    (work / f'{tag}-{name}').write_bytes(body)
    if name in assets:
        api(assets[name]['url'], method='DELETE')
    api(f'{upload}?name={name}', data=body, ctype='application/octet-stream')
    print('subido', tag, name)
print(exe, len(binary), digest)
