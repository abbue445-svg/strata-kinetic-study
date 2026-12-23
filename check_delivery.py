"""Run in or next to the unpacked project. Uses only Python's standard library."""
from pathlib import Path
import struct, sys, csv, json, hashlib
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
p=base if (base/'manifest.json').exists() else base/'Strata_BA036'
def digest(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def check(x):
 if not x:raise ValueError('Mismatched delivery or missing file')
manifest=json.loads((p/'manifest.json').read_text(encoding='utf8'))
check(manifest['project']['file']=='01_project/Strata.blend')
entries=(p/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines()
checks={x.split('  ',1)[1]:x.split('  ',1)[0] for x in entries}
check(len(checks)==len(entries)==len(manifest['files'])+1)
check(digest(p/'manifest.json')==checks['manifest.json'])
for rec in manifest['files']:
 path=rec['path'];file=p/path
 check(file.resolve().is_relative_to(p.resolve()))
 check(file.stat().st_size==rec['bytes'] and digest(file)==rec['sha256']==checks[path])
print('File hashes verified:',len(checks))
rows=list(csv.DictReader((p/'shotlist.csv').open(encoding='utf-8-sig')))
check(len(rows)==3)
nextfr=1;pngs=set()
for q in rows:
 sn=q['shot'];a=int(q['start_inclusive']);z=int(q['end_inclusive'])
 check(a==nextfr and int(q['frames'])==z-a+1 and int(q['fps'])==24)
 for f in range(a,z+1):
  path=q['sequence'] % f;file=p/path
  with file.open('rb') as b:
   check(b.read(8)==bytes.fromhex('89504e470d0a1a0a'));b.seek(16);check(b.read(10)==struct.pack('>IIBB',1920,1080,16,2));b.seek(-8,2);check(b.read(8).hex()=='49454e44ae426082')
  pngs.add(checks[path])
 print(sn,a,z,z-a+1,'PNG RGB16','1920x1080',q['fps']+'fps')
 nextfr=z+1
check(nextfr==577 and len(pngs)==576)
print('Total distinct PNGs:',len(pngs))
print('Duration from frame count: %.2f s' % (len(pngs)/24))
print('All checks passed.')
