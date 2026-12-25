import hashlib,json,os,pathlib,subprocess,sys,tempfile,unittest,wave,shutil
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"engine"))
import melo
MODEL=os.environ.get("R_OMEGA_MELO_MODEL")
TESS=os.environ.get("R_OMEGA_TESSDATA")
@unittest.skipUnless(MODEL,"explicit pinned Melo model required")
class NaturalTests(unittest.TestCase):
    def test_model_hashes(self):self.assertEqual(melo.load_model(pathlib.Path(MODEL)),pathlib.Path(MODEL).resolve())
    def test_unsupported_symbols(self):
        self.assertFalse(melo.permitted("閱讀🦄",{"閱","讀"}))
        self.assertFalse(melo.permitted("閱讀",{"閱"}))
        self.assertTrue(melo.permitted("閱讀。",{"閱","讀"}))
    def test_untrusted_model(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):melo.load_model(pathlib.Path(d))
    def test_e2e_ocr_neural(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"out"
            args=[str(ROOT/"G-read"),str(ROOT/"fixtures/original.png"),"--all","--local","--lang","zh-TW","--tts-engine","melo-onnx","--melo-model",MODEL,"--reference",str(ROOT/"fixtures/original.txt"),"--out",str(p)]
            if TESS:args+=["--tessdata",TESS]
            subprocess.run(args,check=True,timeout=180,capture_output=True)
            r=json.loads((p/"report.json").read_text());self.assertEqual(r["evaluation"]["edits"],0)
            self.assertEqual(r["audio"]["sample_rate"],44100)
            self.assertTrue(r["audio"]["mp3_full_decode"])
            self.assertEqual(r["audio"]["segments"],4)
            self.assertEqual(r["audio"]["neural_model"]["model_sha256"],melo.MANIFEST["files"]["model.onnx"])
            for text in (ROOT/"fixtures/original.txt").read_text().splitlines():self.assertIn(text,(p/"reading.srt").read_text())
            with wave.open(str(p/"reading.wav")) as w:self.assertEqual(w.getnframes(),r["audio"]["wav_samples"])
            subprocess.run([sys.executable,str(ROOT/"engine/verify_artifact.py"),str(p)],check=True,timeout=10,capture_output=True)
            print("Actual OCR to MeloTTS CPU female Mandarin, WAV/MP3/SRT and manifest verified")
if __name__=="__main__":unittest.main()
