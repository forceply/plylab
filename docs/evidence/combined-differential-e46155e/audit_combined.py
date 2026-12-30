from pathlib import Path
import hashlib,json,gzip,zipfile,shutil,sys
root=Path(sys.argv[1]); downloads=Path(sys.argv[2]); output=Path(sys.argv[3]); sha="e46155ebfe5fbe20e40306c585f78490c1f524fc"
output.mkdir(exist_ok=False)
def digest(b):return hashlib.sha256(b).hexdigest()
def verify(d):
    assert (d/'environment.txt').read_text().splitlines()[0]==sha
    entries={}
    for l in (d/'SHA256SUMS').read_text().splitlines():
        h,n=l.split();raw=(d/n).read_bytes();assert digest(raw)==h,(d.name,n);entries[n]=h
    return entries
def preserve(d,files):
    p=output/d.name;p.mkdir()
    for n in ["SHA256SUMS","environment.txt",*files]:shutil.copyfile(d/n,p/n)
receipt={"source":sha,"lanes":{}}
# Original raw evidence from independent prior lane receipts. No result substituted for current runs.
for lane,source,names,run,job in [
("partial-room","partial-room-7af9d27",["identity.json","native.json","wasm.json","oracle.json"],52781672948,None),
("opening-transpositions","opening-transpositions-a4759dd",["identity.json","generation.json","native.json","expected.json","oracle.json"],52781673466,None),
]:
    d=downloads/lane;orig=root/'docs/evidence'/source;entries=verify(d);comp={}
    for n in names:
        prev=(orig/n).read_bytes() if (orig/n).is_file() else gzip.decompress((orig/(n+".gz")).read_bytes())
        curr=(d/n).read_bytes()
        assert json.loads(curr)==json.loads(prev),(lane,n)
        comp[n]={"sha256":digest(curr),"prior_sha256":digest(prev),"byte_identical":curr==prev,"semantically_equal":True}
    assert (d/'result.txt').read_text()=="PASS\n"
    preserve(d,[n for n in names if n not in ("native.json","wasm.json","expected.json")]+["result.txt"])
    receipt["lanes"][lane]={"run":run,"all_payload_hashes_verified":True,"original_receipt":source,"comparison":comp}
orig=root/'docs/evidence/chess960-a88a3fc'
sem=json.loads((orig/'cross-architecture.json').read_text())["exact_bytes_equal"]
for arch in ("ubuntu-24.04","ubuntu-24.04-arm"):
    d=downloads/f"chess960-{arch}";entries=verify(d);comp={}
    with zipfile.ZipFile(orig/f"chess960-{arch}.zip") as z:
        for x in sem:
            n=x["file"];new=(d/n).read_bytes();old=z.read(n)
            assert digest(new)==x["sha256"]==digest(old) and new==old,(arch,n)
            comp[n]={"sha256":digest(new),"byte_identical":True}
        n="current-identity.json";assert json.loads((d/n).read_text())==json.loads(z.read(n))
        comp[n]={"sha256":digest((d/n).read_bytes()),"semantically_equal":True}
    # Re-run complete deep equality native vs JS, not just comparing old hashes.
    assert json.loads((d/'rules-native.json').read_text())==json.loads((d/'rules-js.json').read_text())
    preserve(d,["current-identity.json","generation.json","js-result.json","oracle.json"])
    receipt["lanes"][f"chess960-{arch}"]={"run":52781673041,"all_payload_hashes_verified":True,"original_receipt":"chess960-a88a3fc","comparison":comp,"native_js_deep_equal":True}
(output/'comparison.json').write_text(json.dumps(receipt,indent=2)+"\n")
print(json.dumps({"source":sha,"lanes":list(receipt["lanes"]),"all_payload_sha":True,"prior_semantics_equal":True}))
