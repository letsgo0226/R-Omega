# Engine and platform sources
- Tesseract fast models, official Apache-2.0 data license and compatibility: https://github.com/tesseract-ocr/tessdata_fast
- Pinned chi_tra model: https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/4.1.0/chi_tra.traineddata ; SHA-256 529c5b5797d64b126065cd55f2bb4c7fd7b15790798091b1ff259941a829330b.
- eSpeak NG GPL-3.0-or-later candidate; official language list https://github.com/espeak-ng/espeak-ng/blob/master/docs/languages.md ; cmn Mandarin. Local isolated official Debian packages, no binaries redistributed: https://deb.debian.org/debian/pool/main/e/espeak-ng/ ; https://deb.debian.org/debian/pool/main/s/sonic/ ; https://deb.debian.org/debian/pool/main/p/pcaudiolib/. Package hashes in evidence. The version message may show compile-time system data location; actual isolated invocation explicitly supplied --path and LD_LIBRARY_PATH.
- GitHub Actions billing: https://docs.github.com/en/actions/concepts/billing-and-usage (public standard runners free; private quotas vary).
- Artifacts download/read access: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts
- Manual workflow default-branch requirement: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow
- Official iSH repository maintainer guidance for Files mount: https://github.com/ish-app/ish/issues/2361
- Alpine x86 package examples: https://pkgs.alpinelinux.org/package/v3.23/community/x86/tesseract-ocr ; https://pkgs.alpinelinux.org/package/v3.23/main/x86/poppler-utils ; https://pkgs.alpinelinux.org/package/v3.23/community/x86/py3-pillow ; https://pkgs.alpinelinux.org/packages?branch=v3.23&name=espeak-ng
- Candidate workflow checkout pinned 11bd71901bbe5b1630ceea73d27597364c9af683; upload-artifact v4.6.2 pinned ea165f8d65b6e75b540449e92b4886f43607fa02 (verified official tag). OS dependency versions will vary by runner and must be recorded when actual CI runs.
