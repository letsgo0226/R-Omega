# iSH 安裝候選（尚未在 iPhone 實機驗證）

先把附件 ZIP 儲存至 iPhone 檔案 App，解壓縮到自選資料夾。資料夾必須是你願意讓 iSH 讀取的內容。於 iSH 執行：

```sh
mkdir -p "$HOME/reading-files"
mount -t ios . "$HOME/reading-files"
cd "$HOME/reading-files"
ls
```

iSH 開啟資料夾選擇器後選擇包含解壓縮檔案的資料夾；若 ZIP 解成子資料夾，先 cd 進去。不要選整個含機密資料的資料夾。以下為 Alpine 套件候選，實際可用性取決於 iSH 的 Alpine 版本及 x86 套件庫。不要自行切換至未知鏡像；若套件不在現有庫，停止並回報。

```sh
cat /etc/alpine-release
apk update
apk add python3 py3-pillow tesseract-ocr poppler-utils ffmpeg espeak-ng curl coreutils
sh install-local.sh
export PATH="$HOME/.local/bin:$PATH"
sh fetch-ocr-model.sh "$HOME/.local/share/r-omega/tessdata"
```

下載模型只連到 Tesseract 官方公開來源，固定 SHA-256，不傳輸任何文件內容。若已裝過，安裝器不覆蓋。測試：

```sh
G-read "fixtures/original.png" --all --local --lang zh-TW --tts-engine espeak-ng --tessdata "$HOME/.local/share/r-omega/tessdata" --reference "fixtures/original.txt"
```

正式閱讀自己有權處理的文件（本機、不上傳）：

```sh
G-read "document.pdf" --all --local --lang zh-TW --tts-engine espeak-ng --tessdata "$HOME/.local/share/r-omega/tessdata"
```

若 PDF 缺文字層，會進行有界 OCR。只有顯示人工覆核需求、你已檢視 reading.txt 與報告並接受其局限時，才可另選新輸出路徑重跑並加 --accept-uncertain。輸出 reading.txt、report.json、SHA256SUMS；朗讀允許且成功時另有 reading.wav、reading.mp3、reading.srt。不要在公開 GitHub 上上傳私人、受保護或機密文件。

**雲端尚未啟用：** 公開 letsgo0226/R-Omega 已經獲得授權並建立；研究分支 CI 須以實際紀錄驗證。在使用者確認公開研究倉庫、僅提交原創測試檔、驗證 GitHub Actions 免費條件後，可研究 branch push 初始 CI。GitHub manual dispatch 要在 default branch 有 workflow；目前不得修改 main，故沒有 iSH→Actions 觸發驗證。cloud-fixture.sh 是候選下載器（需使用者自行管理 GitHub CLI 驗證），只接受成功 run 與確切 commit，尚未實際遠端測試。
