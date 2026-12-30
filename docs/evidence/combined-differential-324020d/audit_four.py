from pathlib import Path
import hashlib,json,gzip,zipfile,shutil,sys
root=Path(sys.argv[1]); downloads=Path(sys.argv[2]); output=Path(sys.argv[3]); sha="324020d5d5afc2629ec03979bac71131a7e6cae9"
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
("partial-room","partial-room-7af9d27",["identity.json","native.json","wasm.json","oracle.json"],52786988830,None),
("opening-transpositions","opening-transpositions-a4759dd",["identity.json","generation.json","native.json","expected.json","oracle.json"],52786988889,None),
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
    receipt["lanes"][f"chess960-{arch}"]={"run":52786988768,"all_payload_hashes_verified":True,"original_receipt":"chess960-a88a3fc","comparison":comp,"native_js_deep_equal":True}
# Official Scid is rebuilt from exact pinned source; do not assume build binary or container metadata is byte-reproducible.
d=downloads/"scid-cross-format";entries=verify(d)
orig=root/"docs/evidence/scid-cross-format-eedc0e8/raw"
semantic=["generation.json","native.json","oracle.json","source.pgn","official-si4.pgn","official-si5.pgn","official-scid-revision.txt"]
comp={}
for n in semantic:
    old=(orig/n).read_bytes();new=(d/n).read_bytes()
    assert new==old,("scid-cross-format",n)
    comp[n]={"sha256":digest(new),"byte_identical":True}
assert json.loads((d/"current-identity.json").read_text())==json.loads((orig/"current-identity.json").read_text())
assert (d/"official-si4.pgn").read_bytes()==(d/"official-si5.pgn").read_bytes()
def hashes(file):
    return {n.split(".")[-1]:h for h,n in [line.split() for line in file.read_text().splitlines()]}
a=hashes(d/"official-si4-source.sha256");b=hashes(d/"official-si5-source.sha256")
assert a["sg4"]==b["sg5"]
for n in ["official-scid-executable.sha256","official-si4-source.sha256","official-si5-source.sha256"]:
    new=(d/n).read_bytes();old=(orig/n).read_bytes()
    comp[n]={"sha256":digest(new),"prior_sha256":digest(old),"byte_identical":new==old,"scope":"build/physical-format receipt, not semantic gate"}
preserve(d,["current-identity.json","generation.json","oracle.json","official-scid-revision.txt","official-scid-executable.sha256","official-si4-source.sha256","official-si5-source.sha256","official-si4-create.txt","official-si4-export.txt","official-si5-create.txt","official-si5-export.txt"])
receipt["lanes"]["scid-cross-format"]={"run":52786988661,"all_payload_hashes_verified":True,"original_receipt":"scid-cross-format-eedc0e8","comparison":comp,"official_export_exact_both":True,"physical_game_stream_sha256_equal":a["sg4"]}
(output/'comparison.json').write_text(json.dumps(receipt,indent=2)+"\n")
print(json.dumps({"source":sha,"lanes":list(receipt["lanes"]),"all_payload_sha":True,"prior_semantics_equal":True}))
