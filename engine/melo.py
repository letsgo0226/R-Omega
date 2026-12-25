"""Offline candidate Mandarin neural speech: pinned MeloTTS/ONNX and explicit input.
No remote inference, no voice cloning, no arbitrary model weights."""
import hashlib,importlib.metadata,json,pathlib,re,sys,wave
HERE=pathlib.Path(__file__).resolve().parent
MANIFEST=json.loads((HERE/"melo-model.json").read_text())
def need(ok,msg):
    if not ok:raise ValueError(msg)
def file_hash(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(65536),b""):h.update(b)
    return h.hexdigest()
def load_model(root):
    root=root.resolve()
    for k,v in MANIFEST["files"].items():
        p=root/k;need(p.is_file() and not p.is_symlink() and p.stat().st_size<200000000 and file_hash(p)==v,"pinned model resource missing or changed: "+k)
    need(importlib.metadata.version("sherpa-onnx")=="1.12.40" and importlib.metadata.version("sherpa-onnx-core")=="1.12.40","pinned CPU runtime required")
    return root
def permitted(text,lex):
    # Initial Mandarin-only candidate: fail closed on unknown ideographs
    # or non-Mandarin symbols, rather than silently dropping them.
    return bool(text.strip()) and all(c.isspace() or c in "，。！？；：、（）「」『』《》—…,.!?;:" or ("\u3400"<=c<="\u9fff" and c in lex) for c in text)
def main():
    need(len(sys.argv)==3,"usage: melo.py MODEL_DIRECTORY PRIVATE_WORK_DIRECTORY")
    m=load_model(pathlib.Path(sys.argv[1]));out=pathlib.Path(sys.argv[2]).resolve();need(out.is_dir(),"work directory")
    raw=sys.stdin.buffer.read(24001);need(len(raw)<=24000,"request size")
    lines=json.loads(raw);need(type(lines)==list and 0<len(lines)<=64 and all(type(x)==str and 0<len(x)<=160 for x in lines) and sum(map(len,lines))<=4000,"speech budget")
    lex={line.split()[0] for line in (m/"lexicon.txt").read_text(encoding="utf-8").splitlines() if line.split()}
    need(all(permitted(x,lex) for x in lines),"unknown or unsupported symbols in candidate Mandarin voice")
    import numpy as np
    import sherpa_onnx
    v=sherpa_onnx.OfflineTtsVitsModelConfig(model=str(m/"model.onnx"),lexicon=str(m/"lexicon.txt"),tokens=str(m/"tokens.txt"))
    config=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=v,num_threads=2,debug=False,provider="cpu"),rule_fsts=",".join(str(m/x) for x in ("date.fst","number.fst","phone.fst","new_heteronym.fst")),max_num_sentences=1)
    need(config.validate(),"invalid model config")
    tts=sherpa_onnx.OfflineTts(config);total=0;info=[]
    for i,line in enumerate(lines):
        a=tts.generate(line,sid=0,speed=.75)
        x=np.asarray(a.samples,dtype=np.float32);rate=a.sample_rate
        need(rate==44100 and x.ndim==1 and 0<len(x)<=rate*60 and np.isfinite(x).all(),"invalid audio segment")
        peak=float(np.max(np.abs(x)));need(0<peak<=1,"silent or clipped float segment")
        total+=len(x);need(total<=rate*600,"speech duration limit")
        pcm=(x*32767).astype("<i2")
        p=out/f"speech-{i}.wav"
        with p.open("xb") as f:
            with wave.open(f,"wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(pcm.tobytes())
        info.append({"samples":len(x),"peak":peak})
    print(json.dumps({"engine":"MeloTTS Chinese via sherpa-onnx 1.12.40 CPU","voice":"built-in Mandarin female sid=0","speed":0.75,"model_sha256":MANIFEST["files"]["model.onnx"],"archive_sha256":MANIFEST["archive_sha256"],"segments":info,"voice_note":"Neural Mandarin candidate; not a verified Taiwanese accent, pronunciation or human naturalness assessment; no voice cloning."},ensure_ascii=False))
if __name__=="__main__":
    try:main()
    except (OSError,ValueError,ImportError,importlib.metadata.PackageNotFoundError) as e:sys.exit("BLOCKED MELO: "+str(e))
