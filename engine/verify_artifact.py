"""Strict local verification of fixed-fixture artifacts, no execution."""
import hashlib,json,pathlib,re,sys
def verify(path):
    p=pathlib.Path(path)
    expected={"reading.txt","reading.wav","reading.mp3","reading.srt","report.json","SHA256SUMS"}
    if {f.name for f in p.iterdir()}!=expected:raise ValueError("unexpected artifact files")
    if any(f.is_symlink() or not f.is_file() for f in p.iterdir()):raise ValueError("nonregular artifact")
    if sum(f.stat().st_size for f in p.iterdir())>2*1024*1024:raise ValueError("artifact size")
    lines=(p/"SHA256SUMS").read_text().splitlines();names=set()
    for line in lines:
        m=re.fullmatch(r"([0-9a-f]{64})  (reading\.(?:txt|wav|mp3|srt)|report\.json)",line)
        if not m or m[2] in names:raise ValueError("manifest path")
        names.add(m[2])
        if hashlib.sha256((p/m[2]).read_bytes()).hexdigest()!=m[1]:raise ValueError("artifact digest")
    if names!=expected-{"SHA256SUMS"}:raise ValueError("manifest incomplete")
    r=json.loads((p/"report.json").read_text())
    if r["source_sha256"]!="6168079b959757cd1efebcbafb604c058cc38d546598dc96de40093fb005e997":raise ValueError("not authorized original fixture")
    if r["core_sha256"]!="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a" or r["evaluation"]["edits"]!=0 or r["audio"]["mp3_full_decode"] is not True:raise ValueError("fixture acceptance")
    return True
if __name__=="__main__":print("Fixture manifest verified:",verify(sys.argv[1]))
