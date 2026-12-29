# 食光筆記｜AI 校園餐廳評論分析

在「新增評論」輸入一句含餐廳名稱的用餐感想，按「送出評論」。Gradio 頁面會顯示餐廳、分數與情緒，並更新所有使用者共用的統計。首筆評論可試「二餐的咖哩飯很好吃，份量也很多！」。

## 在本機執行

建議使用 Python 3.12 以及 SQLite 3.37 以上。先進入專案目錄。

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py --mode demo
```

Windows PowerShell 啟用環境時改用 `.\.venv\Scripts\Activate.ps1`。開啟 <http://127.0.0.1:7860>。按「試填範例」可輪流帶入正面、褒貶混合與負面評論，送出後再按「重新整理」可查看其他人新增的統計。

| 啟動方式 | 分析與儲存 |
| --- | --- |
| `python app.py --mode demo` | 用關鍵字離線模擬，僅存於 `data/demo.sqlite3` |
| `python app.py --mode groq` | 僅呼叫 Groq，成功後存於 `data/reviews.sqlite3`。缺少金鑰或呼叫失敗會顯示錯誤，不會寫入模擬結果 |
| `python app.py` | 有金鑰時用 Groq，否則啟動離線示範。頁首會標示目前模式 |

## 啟用 Groq

將 `.env.example` **複製**為專案根目錄的 `.env`，只在本機編輯 `GROQ_API_KEY=` 後面的值，重新啟動伺服器。已有同名環境變數時優先採用。請勿貼到聊天、命令列、前端、截圖、commit、PR 或 Actions 日誌。

模型為 `openai/gpt-oss-20b`。評論會送往 Groq，請勿輸入個資。系統要求模型回傳單行 `餐廳|評分|情緒`，例如 `二餐|4|正面`。離線模式只按餐廳名稱及少量詞彙模擬，無法理解所有語意。兩種模式的統計互相獨立。

## 評論與統計規則

- 最多 150 字，包含空格。空白、超長、無法辨認餐廳或 AI 失敗都不寫入。請一次只提一間餐廳。
- 分數限 1 至 5 的整數，其他值以 3 分計。情緒限正面、中立、負面，無效時以中立計。
- 平均先以十進位四捨五入至小數第一位，再依顯示平均由高至低、評論數由多至少、設定清單順序排列。未收到評論的餐廳平均顯示「無」並置底。

## 系統架構

| 職責 | 檔案 | 負責內容 |
| --- | --- | --- |
| 設定 | `config.py` | 餐廳與情緒清單、字數上限、模型名稱、資料庫檔名 |
| AI 呼叫與解讀 | `ai_client.py` | 讀取金鑰、呼叫 Groq、將回覆整理成欄位，並提供假的 AI `FakeAnalyzer` |
| 資料 | `storage.py` | 所有 SQL：建表、新增評論、各餐廳統計 |
| 應用邏輯 | `service.py` | 輸入檢查與訊息、預設值、平均取位、排序規則 |
| 介面 | `ui.py` | 建立 Gradio 頁面，將按鈕事件轉交應用邏輯 |
| 介面 | `presentation.py` | 讀取 `web/` 的樣板並組成頁面 |
| 介面 | `web/view.html`、`web/style.css`、`web/ui.js`、`web/hero.svg` | 畫面結構、樣式、互動與插圖 |
| 啟動 | `app.py` | 選擇執行模式，組裝以上各層並啟動伺服器 |
| 測試 | `tests/` | 以假的 AI 與暫存資料庫驗證功能 |
| 自動檢查 | `.github/workflows/ci.yml` | 在 PR 與 main 更新時執行測試 |

其他檔案：`requirements.txt` 列出相依套件，`requirements-dev.txt` 另加測試工具，`.env.example` 是金鑰設定範本，`.gitignore` 排除金鑰與資料庫。

新增評論的流程為：介面 → 應用邏輯 → AI 解讀 → 應用邏輯 → 資料 → 介面。

## 執行測試

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

測試使用假的 AI，不需要金鑰。每個 PR 都會由 GitHub Actions 執行同一組測試。

## 資料安全

SQLite 保存成功評論原文，不加密。網頁僅提供彙總統計和當次送出結果，支援多人連線至同一個伺服器。請限制資料夾讀取權限，並於用途結束後依需要移除資料。Git 已排除金鑰、資料庫及快取。可執行 `git check-ignore .env data/demo.sqlite3 data/reviews.sqlite3` 檢查。

預設只監聽本機、停用公開分享及 Gradio 執行歷史。若提供校內多人使用，應透過有登入、HTTPS、請求大小限制及速率限制的反向代理提供服務，勿直接對外開放含金鑰的 Gradio 連接埠。
