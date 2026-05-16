# 產品知識庫（RAG）

請將以下內容以 `.md` 或 `.txt` 放入此資料夾：

- SalesFlow AI CRM 產品說明
- 常見問題 FAQ
- 價格表與方案比較

完成後在伺服器上呼叫：

```bash
curl -X POST http://localhost:8000/admin/reindex
```

或於首次對話前手動執行一次索引（啟動後呼叫同上 API）。
