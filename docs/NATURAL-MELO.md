# ST02 natural Mandarin candidate — MeloTTS
The user requested open-source natural speech. The selected candidate is built-in Mandarin female voice (sid 0) of MyShell MeloTTS-Chinese, converted by the sherpa-onnx maintainers. Original model card MIT: https://huggingface.co/myshell-ai/MeloTTS-Chinese ; source https://github.com/myshell-ai/MeloTTS ; conversion and Traditional Chinese support https://k2-fsa.github.io/sherpa/onnx/tts/pretrained_models/vits.html . The downloaded archive contains the MyShell MIT license, with the exact archive and resource hashes pinned in engine/melo-model.json. The runtime is sherpa-onnx 1.12.40 CPU. Training-corpus details are not exhaustively independently verified; no claim of Taiwanese accent, voice identity, consent beyond published rights, or naturalness certification. No cloning or reference audio. Piper Huayan remained blocked due uncertain dataset licenses. 
User selects model explicitly. No remote inference, paid API, automatic model download or fallback. The model archive is ~160 MiB, not committed; a one-time explicit download is necessary. Model data is never executed as shell code. The adapter verifies resource hashes, rejects unsupported vocabulary/symbols, fixes sid 0/speed 0.75, two CPU threads, bounded input and time. It uses real PCM sample counts for per-line SRT; no fabricated word alignment. Voice samples are generated from the original test text only. Measured format and decode are not perceptual quality metrics; stochastic synthesis need not yield identical PCM across machines/runs.

## Candidate Linux setup
```sh
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
python3 -m pip install --no-cache-dir sherpa-onnx==1.12.40 numpy==2.2.6
sh fetch-melo-model.sh "$HOME/.local/share/r-omega/melo"
./G-read fixtures/original.txt --all --local --lang zh-TW --tts-engine melo-onnx --melo-model "$HOME/.local/share/r-omega/melo"
```
The optional neural runtime is not verified in iSH x86 musl. The existing eSpeak path and local privacy remain available. CI branch uses original fixtures only; no user files or model weights published, no main change, no schedule, no paid service.
