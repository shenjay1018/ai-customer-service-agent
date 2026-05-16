# AI 多通道客服系統（Inbound）

專案名稱：`ai-customer-service-agent`  
技術棧：**Python + CrewAI + FastAPI**，通道：**LINE、Telegram、企業微信**，並具 **RAG 知識庫**、**多 Agent**、**Human-in-the-loop**、**Google Sheets 對話紀錄**。

## 功能摘要

| 模組 | 說明 |
|------|------|
| `app/main.py` | FastAPI 入口、各通道 Webhook、`/admin/reindex` |
| `app/crew.py` | 接待員 → 產品專家（RAG 工具）→ 銷售引導 → 主管審核 |
| `app/rag.py` | Chroma + OpenAI Embeddings，索引 `knowledge_base/` |
| `app/line_handler.py` | LINE 簽章驗證、事件解析、`reply` API |
| `app/telegram_handler.py` | Telegram `sendMessage` |
| `app/wechat_handler.py` | 企業微信 URL 驗證、明文 XML（加密模式請擴充 WXBizMsgCrypt） |
| `app/orchestrator.py` | 串接 Crew、HITL 通知、Sheets 寫入 |
| `app/services/sheets_logger.py` | gspread 寫入 Google Sheet |
| `app/services/language.py` | 語言偵測（繁中為主） |

## 快速開始

```bash
cd ai-customer-service-agent
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# 編輯 .env：OPENAI_API_KEY、各通道 token、Google Sheets 等
python main.py
```

開啟瀏覽器：`http://localhost:8000/health`

### 建立知識庫索引

將 `.md` / `.txt` 放入 `knowledge_base/` 後：

```bash
curl -X POST http://localhost:8000/admin/reindex
```

### Webhook 路徑

- LINE：`POST /webhooks/line`（Header: `X-Line-Signature`）
- Telegram：`POST /webhooks/telegram`
- 企業微信：`GET|POST /webhooks/wechat`

### Google Sheets

1. 建立 Google Cloud 服務帳號 JSON，放到 `secrets/google-service-account.json`（路徑可於 `.env` 調整）。  
2. 將該服務帳號信箱加入試算表「共用者（編輯者）」。  
3. 設定 `GOOGLE_SHEET_ID` 與選填 `GOOGLE_SHEET_WORKSHEET`（預設 `Conversations`）。  
4. 首次啟動會嘗試寫入表頭（若工作表為空）。

### Human-in-the-loop

主管 Agent 會輸出 `NEEDS_HUMAN` 與信心分；亦可依閾值 `SUPERVISOR_ESCALATION_CONFIDENCE_THRESHOLD` 自動升級。  
可選填 `HITL_SLACK_WEBHOOK_URL` 以 Slack Incoming Webhook 通知專人。

## 企業微信加解密

若後台為**加密模式**，請依官方 `WXBizMsgCrypt` 實作解密 `Encrypt` 節點後，再交給 `parse_plain_xml` 相同欄位邏輯；目前 `POST` 若偵測到 `<Encrypt>` 會記錄 warning 並回 `success`，避免重試風暴。

## 目錄結構

```
ai-customer-service-agent/
├── main.py                 # 本機啟動用
├── pyproject.toml
├── requirements.txt
├── .env.example
├── knowledge_base/         # RAG 原始檔
├── app/
│   ├── main.py
│   ├── config.py
│   ├── crew.py
│   ├── rag.py
│   ├── line_handler.py
│   ├── telegram_handler.py
│   ├── wechat_handler.py
│   ├── orchestrator.py
│   ├── models/
│   └── services/
├── data/chroma/            # 向量庫（gitignore）
└── secrets/                # 憑證（gitignore）
```

## 授權

依貴司需求自行補充。
