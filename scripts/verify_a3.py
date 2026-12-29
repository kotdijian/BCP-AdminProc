"""Replay all A3 logs against an unmodified 1a8e287 directory. Run at A3 close."""
from pathlib import Path
import csv,json,sys,shutil,subprocess,tempfile
base=Path(sys.argv[1])
D=Path("SourceMetadata/recheck_517")
batches=sorted(D.glob("A3-20261230-??"))
assert len(batches)==16
def tasks(root):
    return list(csv.DictReader((root/"TASKS.csv").open(encoding="utf8",newline="")))
target=sorted(t["uid"] for t in tasks(base) if t["group"]=="A3" and t["status"]=="pending")
assert len(target)==len(set(target))==153
files=[Path("TASKS.csv"),*[D.parent/(x+".csv") for x in ("observations","sources","source_roles")],
       *[next(Path("TextExamples").glob(k+"_*.json")) for k in sorted({u[:2] for u in target})]]
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)/"work"
    prev=Path(tmp)/"prev"
    for f in files:
        (work/f).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(base/f,work/f)
    shutil.copytree(D,work/D)
    for i,b in enumerate(batches):
        q=json.loads((b/"plan.json").read_text())["queries"]
        assert sorted(q)==target[10*i:10*i+10]
        for f in files:
            (prev/f).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(work/f,prev/f)
        for script,arg in (("recheck517.py","apply"),("verify517.py",str(prev))):
            subprocess.run([sys.executable,str(Path("scripts",script).resolve()),arg,b.name],
                           cwd=work,check=True,stdout=subprocess.DEVNULL)
    assert all((work/f).read_bytes()==f.read_bytes() for f in files)
    a=[t for t in tasks(work) if t["group"]=="A3"]
    assert all(t["status"]=="done" for t in a)
    print(len(batches),"batches",len(a),"municipalities",sum(t["outcome"]=="collected" for t in a),"collected",len(files),"files OK")
