#!/usr/bin/env python3
"""R-Omega v0.1 offline reader. All source documents stay on this host."""
import argparse,csv,hashlib,io,json,os,pathlib,re,shutil,subprocess,sys,tempfile,time,wave,zipfile
import xml.etree.ElementTree as ET

ROOT=pathlib.Path(__file__).resolve().parents[1]
CORE_SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
MODEL_SHA="529c5b5797d64b126065cd55f2bb4c7fd7b15790798091b1ff259941a829330b"
MAX_INPUT=16*1024*1024
MAX_PAGES=16
MAX_PIXELS=16000000
MAX_TEXT=40000
MAX_TTS=4000
MAX_SEGMENTS=64
DEADLINE=None
class Blocked(ValueError):pass
def check(b,m):
    if not b:raise Blocked(m)
def digest(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(65536),b""):h.update(chunk)
    return h.hexdigest()
def jsonout(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def command(argv,timeout=30,input=None):
    if DEADLINE is not None:
        timeout=min(timeout,DEADLINE-time.monotonic())
        check(timeout>0,"local total deadline exhausted")
    try:return subprocess.check_output([str(x) for x in argv],input=input,stderr=subprocess.PIPE,timeout=timeout)
    except (OSError,subprocess.SubprocessError) as e:raise Blocked("bounded engine failure: "+str(argv[0])) from e
def verify_core():
    p=ROOT/"core/G-Omega.sh";b=p.read_bytes()
    check(len(b)==1317 and digest(b)==CORE_SHA,"canonical G mismatch")
    check(hashlib.sha1(b"blob 1317\0"+b).hexdigest()=="592fe64bd5be2d785df035249272f3e1dc52dad5","canonical blob mismatch")
    check(command(["sh",p,"quine"],5)==b,"G quine mismatch")
    return p
def gate(uncertain,accept):
    p=verify_core()
    r=[[0,0,2,0,0],[0,1,1,1,1],[1,0,3,0,0],[1,1,2,1,0]]
    data=[0,0,[int(uncertain),int(accept)],r,4]
    q,h,t,halt=json.loads(command(["sh",p,"run",json.dumps(data,separators=(",",":"))],5))
    check(halt and q in (2,3),"G gate invalid");return q==2
def model_dir(args):
    if args.tessdata:
        p=pathlib.Path(args.tessdata).resolve()
        if args.lang=="zh-TW":check((p/"chi_tra.traineddata").is_file() and file_sha(p/"chi_tra.traineddata")==MODEL_SHA,"pinned Traditional Chinese OCR model missing/mismatch")
        return ["--tessdata-dir",str(p)]
    return []
def ocr(image,work,index,args):
    try:
        from PIL import Image
    except ImportError as e:raise Blocked("Pillow required to validate image bounds") from e
    Image.MAX_IMAGE_PIXELS=MAX_PIXELS
    with Image.open(image) as im:
        check(im.width*im.height<=MAX_PIXELS and getattr(im,"n_frames",1)==1,"image pixel/frame cap")
        im.verify()
    lang="chi_tra" if args.lang=="zh-TW" else "eng"
    base=work/f"ocr-{index}"
    command(["tesseract",image,base,*model_dir(args),"-l",lang,"--oem","1","--psm","6","-c","tessedit_create_txt=1","-c","tessedit_create_tsv=1"],45)
    text=base.with_suffix(".txt").read_text(encoding="utf-8")
    spans=[]
    with base.with_suffix(".tsv").open(encoding="utf-8",newline="") as f:
        for row in csv.DictReader(f,delimiter="\t"):
            if row.get("level")!="5" or not row.get("text"):continue
            c=float(row["conf"])
            spans.append({"text":row["text"],"confidence":c,"bbox":[int(row[k]) for k in ("left","top","width","height")],"uncertain":c<60})
    return {"page":index,"method":"OCR","text":text,"spans":spans,"uncertain":not text.strip() or not spans or any(s["uncertain"] for s in spans),"model":lang,"tesseract_version":command(["tesseract","--version"],5).decode().splitlines()[0],"pinned_model_sha256":MODEL_SHA if args.tessdata and args.lang=="zh-TW" else None}
def docx_text(p):
    # No extraction onto disk. Reject excessive compression/size and ambiguous duplicate names.
    with zipfile.ZipFile(p) as z:
        info=z.infolist()
        check(len(info)<=1024 and sum(x.file_size for x in info)<=32*1024*1024,"DOCX expanded-size cap")
        check(len({x.filename for x in info})==len(info),"duplicate DOCX members")
        x=z.getinfo("word/document.xml");check(x.file_size<=4*1024*1024,"DOCX XML cap")
        b=z.read(x).decode("utf-8-sig")
        check("<!DOCTYPE" not in b.upper() and "<!ENTITY" not in b.upper(),"XML declarations forbidden")
    root=ET.fromstring(b);ns="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    lines=[]
    for node in root.iter(ns+"p"):
        line=[]
        for child in node.iter():
            if child.tag==ns+"t":line.append(child.text or "")
            elif child.tag==ns+"tab":line.append("\t")
            elif child.tag in (ns+"br",ns+"cr"):line.append("\n")
        lines.append("".join(line))
    return "\n".join(lines)+("\n" if lines else "")
def parse(p,work,args):
    ext=p.suffix.lower()
    if ext in (".txt",".md"):
        return [{"page":1,"method":"UTF8_BYTES","text":p.read_bytes().decode("utf-8"),"spans":[],"uncertain":False}]
    if ext==".docx":
        return [{"page":None,"method":"DOCX_BODY","text":docx_text(p),"spans":[],"uncertain":False}]
    if ext in (".png",".jpg",".jpeg",".tif",".tiff"):
        return [ocr(p,work,1,args)]
    if ext==".pdf":
        info=command(["pdfinfo",p],15).decode("utf-8","replace")
        m=re.search(r"^Pages:\s+(\d+)",info,re.M);check(m is not None and 1<=int(m[1])<=MAX_PAGES,"PDF page cap or invalid PDF")
        out=[]
        for i in range(1,int(m[1])+1):
            raw=command(["pdftotext","-f",i,"-l",i,"-layout","-enc","UTF-8",p,"-"],20).decode("utf-8")
            raw=raw[:-1] if raw.endswith("\f") else raw
            if raw.strip() and not args.ocr:
                out.append({"page":i,"method":"PDF_TEXT_LAYER","text":raw,"spans":[],"uncertain":False})
            else:
                base=work/f"page-{i}"
                candidates=[]
                # Bounded alternate rendering if confidence is low. Reference is not used in selection.
                for scale in (1400,2500):
                    command(["pdftoppm","-f",i,"-l",i,"-scale-to",scale,"-png","-singlefile",p,base],30)
                    c=ocr(base.with_suffix(".png"),work,i,args);c["render_scale"]=scale
                    n=sum(len(x["text"]) for x in c["spans"])
                    c["weighted_confidence"]=sum(len(x["text"])*x["confidence"] for x in c["spans"])/max(n,1)
                    candidates.append(c)
                    if not c["uncertain"]:break
                chosen=max(candidates,key=lambda x:x["weighted_confidence"])
                result=dict(chosen)
                disagreement=len({"".join(c["text"].split()) for c in candidates})>1
                result["alternatives"]=candidates
                result["render_disagreement"]=disagreement
                result["uncertain"]=result["uncertain"] or disagreement
                out.append(result)
        return out
    raise Blocked("unsupported extension; no silent conversion")
def cer(ref,actual):
    # For evaluation only. Preserve Unicode punctuation, ignore layout whitespace.
    a="".join(ref.split());b="".join(actual.split())
    check(bool(a) and len(a)<=4096 and len(b)<=4096,"CER reference length")
    row=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        nxt=[i]
        for j,d in enumerate(b,1):nxt.append(min(nxt[-1]+1,row[j]+1,row[j-1]+(c!=d)))
        row=nxt
    return {"reference_characters":len(a),"edits":row[-1],"cer":row[-1]/len(a),"normalization":"whitespace only; punctuation retained"}
def segments(pages):
    out=[]
    for p in pages:
        for line in p["text"].splitlines():
            if not line.strip():continue
            for i in range(0,len(line),160):out.append(line[i:i+160])
    check(0<len(out)<=MAX_SEGMENTS and sum(map(len,out))<=MAX_TTS,"TTS text/segment cap")
    return out
def timestamp(n,rate):
    ms=n*1000//rate
    h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
def speak(pages,out,work,args):
    check(args.tts_engine in ("espeak-ng","melo-onnx"),"explicit --tts-engine required")
    lines=segments(pages);parts=[];cues=[];total=0;fmt=None;neural=None
    if args.tts_engine=="melo-onnx":
        check(args.lang=="zh-TW" and args.melo_model,"explicit Mandarin pinned model directory required")
        neural=json.loads(command([sys.executable,ROOT/"engine/melo.py",pathlib.Path(args.melo_model).resolve(),work],120,input=json.dumps(lines,ensure_ascii=False).encode("utf-8")))
        version=neural["engine"];voice=neural["voice"]
    else:
        exe=os.environ.get("R_OMEGA_ESPEAK","espeak-ng")
        voice="cmn" if args.lang=="zh-TW" else "en"
        version=command([exe,"--version"],5).decode("utf-8","replace").strip()
    for i,line in enumerate(lines):
        p=work/f"speech-{i}.wav"
        if neural is None:command([exe,"-v",voice,"-s","145","-w",p,"--stdin"],20,input=line.encode("utf-8"))
        with wave.open(str(p),"rb") as f:
            k=(f.getnchannels(),f.getsampwidth(),f.getframerate());n=f.getnframes()
            check(k[0]==1 and k[1]==2 and 8000<=k[2]<=48000 and 0<n<=k[2]*60,"speech segment WAV bound")
            if fmt is None:fmt=k
            check(k==fmt,"inconsistent WAV format")
            data=f.readframes(n);check(len(data)==n*2 and any(data),"speech PCM empty/silent")
            parts.append(data)
            cues.append(f"{i+1}\n{timestamp(total,k[2])} --> {timestamp(total+n,k[2])}\n{line}\n")
            total+=n;check(total<=k[2]*600,"speech total duration cap")
    with wave.open(str(out/"reading.wav"),"wb") as f:
        f.setnchannels(fmt[0]);f.setsampwidth(fmt[1]);f.setframerate(fmt[2]);f.writeframes(b"".join(parts))
    (out/"reading.srt").write_text("\n".join(cues),encoding="utf-8")
    command(["ffmpeg","-nostdin","-v","error","-i",out/"reading.wav","-codec:a","libmp3lame","-b:a","128k",out/"reading.mp3"],60)
    command(["ffmpeg","-nostdin","-v","error","-i",out/"reading.mp3","-f","null","-"],60)
    probe=json.loads(command(["ffprobe","-v","error","-show_streams","-show_format","-of","json",out/"reading.mp3"],15))
    check(probe["streams"][0]["codec_name"]=="mp3" and abs(float(probe["format"]["duration"])-total/fmt[2])<0.15,"MP3 audio timing/format")
    return {"engine":version,"voice":voice,"voice_note":neural["voice_note"] if neural else ("Mandarin; not a validated Taiwanese-accent or natural-voice claim" if voice=="cmn" else "English"),"neural_model":neural,"sample_rate":fmt[2],"wav_samples":total,"wav_duration":total/fmt[2],"mp3_duration":float(probe["format"]["duration"]),"segments":len(lines),"subtitle_timing":"actual synthesized segment sample counts, not word alignment","mp3_full_decode":True}
def main(argv=None):
    global DEADLINE
    DEADLINE=time.monotonic()+180
    p=argparse.ArgumentParser(description="R-Omega offline reader; no network or public upload")
    p.add_argument("file");p.add_argument("--ocr",action="store_true");p.add_argument("--mp3",action="store_true");p.add_argument("--all",action="store_true");p.add_argument("--lang",choices=["zh-TW","en"],default="zh-TW");p.add_argument("--local",action="store_true");p.add_argument("--tessdata");p.add_argument("--tts-engine",choices=["espeak-ng","melo-onnx"]);p.add_argument("--melo-model");p.add_argument("--accept-uncertain",action="store_true");p.add_argument("--reference");p.add_argument("--out")
    args=p.parse_args(argv);verify_core()
    src=pathlib.Path(args.file).expanduser().resolve()
    check(src.is_file() and 0<src.stat().st_size<=MAX_INPUT,"input file size")
    target=pathlib.Path(args.out).expanduser().absolute() if args.out else src.parent/(src.stem+".r-omega")
    check(not target.exists() and not target.is_symlink() and target.parent.is_dir(),"output must be a new directory")
    with tempfile.TemporaryDirectory(prefix=".r-omega-",dir=target.parent) as td:
        work=pathlib.Path(td);out=work/"result";out.mkdir(mode=0o700);snap=work/("input"+src.suffix.lower())
        with src.open("rb") as f:b=f.read(MAX_INPUT+1)
        check(0<len(b)<=MAX_INPUT,"source size");snap.write_bytes(b)
        pages=parse(snap,work,args)
        text="\f".join(x["text"] for x in pages);check(len(text)<=MAX_TEXT,"extracted text cap")
        (out/"reading.txt").write_bytes(text.encode("utf-8"))
        uncertain=any(x["uncertain"] for x in pages)
        report={"schema":1,"source_sha256":digest(b),"source_bytes":len(b),"core_sha256":CORE_SHA,"privacy":"LOCAL_ONLY_NO_UPLOAD","pages":pages,"ocr_uncertain":uncertain,"ocr_accuracy":"UNKNOWN_WITHOUT_REFERENCE","g_read_gate":gate(uncertain,args.accept_uncertain),"audio":None}
        if args.reference:
            ref=pathlib.Path(args.reference);check(ref.is_file() and ref.stat().st_size<=16384,"reference bound")
            report["evaluation"]=cer(ref.read_text(encoding="utf-8"),text)
            report["ocr_accuracy"]="MEASURED_ON_SUPPLIED_REFERENCE_ONLY"
            if report["evaluation"]["edits"]>0:
                uncertain=True;report["ocr_uncertain"]=True
                report["g_read_gate"]=gate(True,args.accept_uncertain)
                report["reference_mismatch"]=True
        if args.mp3 or args.all:
            if report["g_read_gate"]:
                try:report["audio"]=speak(pages,out,work,args)
                except (Blocked,OSError,wave.Error,ValueError) as e:
                    # Retain successful OCR; partial audio exists only in private staging.
                    for name in ("reading.wav","reading.mp3","reading.srt"):
                        (out/name).unlink(missing_ok=True)
                    report["audio"]={"status":"BLOCKED_TTS","reason":str(e)}
            else:report["audio"]={"status":"BLOCKED_UNCERTAIN_OCR","reason":"review marked OCR spans; only explicit --accept-uncertain may proceed"}
        jsonout(out/"report.json",report)
        (out/"SHA256SUMS").write_text("".join(f"{file_sha(x)}  {x.name}\n" for x in sorted(out.iterdir())),encoding="ascii")
        # Never overwrite existing output. Local directory only.
        check(not target.exists() and not target.is_symlink(),"destination appeared")
        # Exclusive directory creation ensures existing data is not replaced.
        target.mkdir(mode=0o700)
        for f in sorted(out.iterdir(),key=lambda x:x.name=="SHA256SUMS"):
            with f.open("rb") as srcfile,(target/f.name).open("xb") as dstfile:
                shutil.copyfileobj(srcfile,dstfile,65536)
    print(json.dumps({"output":str(target),"source_sha256":report["source_sha256"],"uncertain":uncertain,"audio_created":(target/"reading.mp3").is_file()},ensure_ascii=False))
if __name__=="__main__":
    try:main()
    except (Blocked,UnicodeError,zipfile.BadZipFile,ET.ParseError,KeyError,OSError,ValueError) as e:sys.exit("BLOCKED: "+str(e))
