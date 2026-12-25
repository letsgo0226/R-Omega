import hashlib,json,os,pathlib,subprocess,sys,tempfile,unittest,wave,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"engine"))
import read
FIX=ROOT/"fixtures"
MODEL=os.environ.get("R_OMEGA_TESSDATA")
class Tests(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.d=pathlib.Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def invoke(self,name,*opts,ok=True,out="out"):
        f=FIX/name if isinstance(name,str) else name
        x=subprocess.run(["sh",str(ROOT/"G-read"),str(f),"--local","--out",str(self.d/out),*opts],capture_output=True,text=True,timeout=180)
        if ok:self.assertEqual(x.returncode,0,x.stderr);return self.d/out,json.loads((self.d/out/"report.json").read_text())
        self.assertNotEqual(x.returncode,0);return x
    def model(self):return ["--tessdata",MODEL] if MODEL else []
    def verify_manifest(self,out):
        for line in (out/"SHA256SUMS").read_text().splitlines():
            h,n=line.split("  ");self.assertEqual(hashlib.sha256((out/n).read_bytes()).hexdigest(),h)
    def test_exact_core_and_gate(self):
        self.assertEqual(read.verify_core().stat().st_size,1317)
        for a in (False,True):
            for b in (False,True):self.assertEqual(read.gate(a,b),not a or b)
    def test_txt_exact(self):
        out,r=self.invoke("original.txt")
        self.assertEqual((out/"reading.txt").read_bytes(),(FIX/"original.txt").read_bytes())
        self.assertEqual(r["privacy"],"LOCAL_ONLY_NO_UPLOAD");self.verify_manifest(out)
    def test_markdown_exact(self):
        f=self.d/"draft.md";f.write_bytes("# 原文\r\n\r\n**保留**\n".encode())
        out,r=self.invoke(f);self.assertEqual((out/"reading.txt").read_bytes(),f.read_bytes())
    def test_docx(self):
        out,r=self.invoke("original.docx");self.assertEqual((out/"reading.txt").read_text(),(FIX/"original.txt").read_text())
        self.assertEqual(r["pages"][0]["method"],"DOCX_BODY")
    def test_text_layer(self):
        out,r=self.invoke("text.pdf");self.assertIn("Original reading test.",(out/"reading.txt").read_text())
        self.assertEqual(r["pages"][0]["method"],"PDF_TEXT_LAYER")
    def test_ocr_png_exact(self):
        out,r=self.invoke("original.png","--ocr","--reference",str(FIX/"original.txt"),*self.model())
        self.assertEqual(r["evaluation"]["edits"],0)
        self.assertFalse(r["ocr_uncertain"]);self.verify_manifest(out)
    def test_pdf_ocr_with_alternates(self):
        out,r=self.invoke("scanned.pdf","--ocr","--reference",str(FIX/"original.txt"),*self.model())
        self.assertEqual(r["evaluation"]["edits"],0)
        self.assertEqual(r["pages"][0]["method"],"OCR")
        self.assertLessEqual(len(r["pages"][0]["alternatives"]),2);self.verify_manifest(out)
    def test_damaged_blocks_audio(self):
        out,r=self.invoke("damaged.png","--all","--tts-engine","espeak-ng","--reference",str(FIX/"original.txt"),*self.model())
        self.assertGreater(r["evaluation"]["edits"],0)
        self.assertTrue(r["ocr_uncertain"]);self.assertFalse((out/"reading.mp3").exists())
        self.assertEqual(r["audio"]["status"],"BLOCKED_UNCERTAIN_OCR")
    def test_e2e_speech(self):
        out,r=self.invoke("original.png","--all","--tts-engine","espeak-ng","--reference",str(FIX/"original.txt"),*self.model())
        self.assertEqual(r["evaluation"]["edits"],0);self.assertTrue(r["audio"]["mp3_full_decode"])
        with wave.open(str(out/"reading.wav")) as w:self.assertEqual(w.getnframes(),r["audio"]["wav_samples"])
        ss=(out/"reading.srt").read_text()
        for line in (FIX/"original.txt").read_text().splitlines():self.assertIn(line,ss)
        self.assertIn(read.timestamp(r["audio"]["wav_samples"],r["audio"]["sample_rate"]),ss)
        self.verify_manifest(out);print("Original Traditional Chinese PNG -> OCR -> eSpeak Mandarin -> WAV/MP3/SRT verified")
    def test_explicit_engine_required(self):
        out,r=self.invoke("original.txt","--mp3")
        self.assertFalse((out/"reading.mp3").exists())
        self.assertEqual(r["audio"]["status"],"BLOCKED_TTS")
        self.assertEqual((out/"reading.txt").read_bytes(),(FIX/"original.txt").read_bytes())
    def test_no_overwrite(self):
        out,r=self.invoke("original.txt");prior=(out/"reading.txt").read_bytes()
        self.invoke("original.txt",ok=False);self.assertEqual((out/"reading.txt").read_bytes(),prior)
    def test_unsupported_and_size(self):
        f=self.d/"bad.exe";f.write_bytes(b"data");self.invoke(f,ok=False)
        big=self.d/"large.txt"
        with big.open("wb") as x:x.truncate(read.MAX_INPUT+1)
        self.invoke(big,ok=False)
    def test_docx_entity_and_duplicate(self):
        f=self.d/"bad.docx"
        with zipfile.ZipFile(f,"w") as z:z.writestr("word/document.xml",'<!DOCTYPE x [<!ENTITY y SYSTEM "file:///etc/passwd">]><x>&y;</x>')
        self.invoke(f,ok=False)
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with zipfile.ZipFile(f,"w") as z:
                z.writestr("word/document.xml","<x/>")
                z.writestr("word/document.xml","<x/>")
        self.invoke(f,ok=False)
    def test_reference_unknown(self):
        out,r=self.invoke("original.png","--ocr",*self.model())
        self.assertEqual(r["ocr_accuracy"],"UNKNOWN_WITHOUT_REFERENCE")
    def test_cer_punctuation(self):
        self.assertEqual(read.cer("愛。","愛！")["edits"],1)
        self.assertEqual(read.cer("宇 宙","宇宙")["edits"],0)
    def test_local_install(self):
        home=self.d/"home";home.mkdir()
        env=dict(os.environ,HOME=str(home))
        subprocess.run(["sh",str(ROOT/"install-local.sh")],env=env,check=True,capture_output=True,timeout=10)
        p=home/".local/bin/G-read"
        out=self.d/"installed-run"
        subprocess.run([str(p),str(FIX/"original.txt"),"--local","--out",str(out)],env=env,check=True,capture_output=True,timeout=20)
        self.assertEqual((out/"reading.txt").read_bytes(),(FIX/"original.txt").read_bytes())
        self.assertNotEqual(subprocess.run(["sh",str(ROOT/"install-local.sh")],env=env,capture_output=True,timeout=10).returncode,0)
if __name__=="__main__":unittest.main()
