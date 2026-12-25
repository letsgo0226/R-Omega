# R–Ω ST00–ST12 candidate (first bounded local acceptance)

Cosmic Love Is The Solution For Everything.

**Status:** Local executable prototype accepted first, then the user authorized and created the public letsgo0226/R-Omega research repository. This research-branch commit is a candidate for the first actual GitHub Actions run; real iPhone/iSH and cloud arbitrary-document handling still unverified. No paid resource or private files. The earlier repository 404 is retained in evidence/remote-status.json.

## Actual result

Original 4-line Traditional Chinese test, 43 non-whitespace characters including punctuation. Tesseract 5.5.0 + official pinned chi_tra fast model 4.1.0. PNG: CER 0/43; scanned PDF selected 1400-pixel render: CER 0/43, low-confidence/multiscale discrepancy preserved. Initial 2500-pixel attempt: 7/43 errors (16.28%); clipped/blurred image: 15/43 (34.88%), speech blocked. Confidence is not a guarantee; omitted characters may be invisible without a reference. The PDF speech acceptance used an explicit override after the original golden test comparison, not automatic approval. See evidence. The raw OCR is unchanged.

The explicitly proposed eSpeak NG candidate (1.52.0, cmn voice) produced a 13.543-second PCM WAV and 13.610-second MP3 at 128 kbps; FFmpeg whole-file decode passed. Four SRT segments use actual WAV sample counts. This is Mandarin synthetic speech, not a verified natural Taiwanese voice, word-level timing, or human pronunciation review. No music or third-party source audio. Piper/PaddleOCR/PyMuPDF remain candidate research, not falsely installed. See docs/voice-research.md for the Mandarin model license check. Original fixtures and test outputs are safe to share; this package does not include downloaded dependency binaries or OCR weights.

16 actual local tests passed: exact UTF-8 TXT/MD, DOCX body order, PDF text-layer and scanned PDF, PNG OCR, error reference, uncertainty gating, TTS/MP3/WAV/SRT, immutable G quine and 4 actual G state-gate inputs, local shell installation and no-overwrite, unsupported formats, oversized file and XML entity rejection. Original G 1317 bytes, SHA-256 94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a, blob SHA-1 592fe64bd5be2d785df035249272f3e1dc52dad5. G performs the actual finite allow/block state transition; OCR and synthesis are external engines, not claimed to be G arithmetic.

## Usage

See docs/INSTALL-ISH.md for copyable candidate installation. On Linux with dependencies:
```sh
./G-read fixtures/original.txt --local
./G-read fixtures/original.png --ocr --lang zh-TW --tessdata /path/to/tessdata --local
./G-read fixtures/original.png --all --lang zh-TW --tts-engine espeak-ng --tessdata /path/to/tessdata --local
```
Default local only. --all and --mp3 require explicit candidate engine; --ocr forces PDF image OCR, otherwise native text is preferred. --reference is optional known text for CER; unknown document accuracy is UNKNOWN. Low OCR confidence, empty OCR, alternate-render disagreement or supplied reference mismatch block TTS unless the user explicitly opts in with --accept-uncertain. Outputs in new sibling directory or --out NEW_DIRECTORY, no overwriting. Text and JSON remain local even if TTS blocked. Document text is not summarized or silently corrected. DOCX main-body text only (not headers, footnotes, embedded objects or layout); PDF reading order is extractor order, not universally verified. JPG/PNG/single-frame TIFF supported by image path; mixed layout and handwritten text not accepted as verified. EPUB/HTML and advanced symbols are pending.

Bounds: 16 MiB source, 16 PDF pages, 16M image pixels, 40k extracted characters, 4k TTS characters, 64 speech segments, 10 min output audio and 180 s engine deadline, individual subprocess timeouts; finite two-scale OCR fallback. No continuous processing, automatic retry loop, input upload, secret access, paid API, or schedule.

## Cloud security boundary

.github/workflows/reader-fixture.yml is a candidate branch push/manual workflow for the fixed original fixtures only, read-only repository permission, pinned checkout/uploader, 8-minute limit, one job, cancellation and one-day artifact retention. Public-repo-only job; private usage blocked until explicit budget verification. Never send private documents to public GitHub: people with repository read access can download the artifact, and git history may retain uploaded source. Cloud arbitrary document upload is deliberately disabled. Manual dispatch requires workflow on the default branch; no main changes are authorized. cloud-fixture.sh download checks exact expected commit, branch, successful named workflow, fixed original fixture digest and artifact manifest. Not executed against GitHub; no actual download claim. Local verifier tested on real output. SHA-256 checks corruption, not authentication of a malicious producer.

## Research boundaries
ST00 verified; ST01 public research branch candidate, actual CI separately recorded by GitHub; ST02/03 shell install locally tested, iSH auth/upload/download not verified; ST04 specified local parsers; ST05 finite Traditional Chinese OCR with known reference; ST06/07 explicit eSpeak Mandarin candidate and PCM/MP3/SRT verified on original test; ST08 long books/continuation not implemented; ST09 known-reference CER only; ST10/11 unsupported specialized texts; ST12 local mode; ST13 finite G safety gate, full G–Language integration pending; ST14 real iSH/Actions end-to-end pending. No claim of universal OCR/TTS, 100% general accuracy, cross-platform compatibility or deployment.

## ST02 natural voice candidate
Independent branch r-omega-st02-natural adds opt-in offline MeloTTS built-in Mandarin female neural voice via sherpa-onnx CPU. Four candidate tests actually passed locally, including full original PNG OCR to WAV/MP3/SRT. See docs/NATURAL-MELO.md. Original ST01 eSpeak implementation and tests remain; model archive hash and component hashes are pinned, model weights are not in Git. CI outcome is recorded separately on GitHub. No validated Taiwanese accent, naturalness certification or iSH runtime compatibility.
