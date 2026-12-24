"""Package explicitly approved firmware artifacts. Never flash or publish."""
import hashlib,json,re,subprocess,sys,zipfile
from pathlib import Path
if len(sys.argv)!=5: sys.exit('usage: pack_fw.py fw-vX.Y.Z[-rc.N] hardware input-dir output-dir')
v,h,src,dest=sys.argv[1:]; src=Path(src);dest=Path(dest)
def check(ok,why):
    if not ok: sys.exit(why)
check(re.fullmatch(r'fw-v\d+\.\d+\.\d+(-rc\.\d+)?',v) and re.fullmatch(r'[a-zA-Z0-9_-]+',h),'bad version or board')
m=json.loads((src/'manifest.json').read_text());sha=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
check((m['version'],m['hardware'],m['commit'])==(v,h,sha) and m.get('bench_passed') is True,'manifest mismatch or bench not passed')
check(not subprocess.check_output(['git','status','--porcelain']),'working tree not clean; keep staging outside repository')
files=m['files'];check(isinstance(files,list) and len(set(files))==len(files) and any(i.endswith('.bin') for i in files),'missing image or duplicate name')
check(all(re.fullmatch(r'[a-zA-Z0-9_-][a-zA-Z0-9_.-]*\.(bin|csv|json)',i) and i!='manifest.json' for i in files),'bad artifact name')
names=files+['manifest.json','NOTES.md'];check(all(not (src/i).is_symlink() and (src/i).is_file() and (src/i).stat().st_size for i in names),'invalid or empty artifact')
dest.mkdir(exist_ok=True,parents=True);out=dest/f'sesame-x-{h}-{v}.zip'
with zipfile.ZipFile(out,'x',8) as z:
    for i in names:z.write(src/i,i)
with zipfile.ZipFile(out) as z:check(not z.testzip(),'ZIP damaged')
Path(str(out)+'.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name+'\n');print(out)
