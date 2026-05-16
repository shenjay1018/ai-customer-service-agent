import logging
import asyncio

logger = logging.getLogger(__name__)

async def arun(user_input: str, **kwargs):
    """優化版 - 更自然的台灣業務語氣"""
    text = user_input.lower()

    if "功能" in text or "crm" in text or "特色" in text:
        return {"response": "您好！SalesFlow AI CRM 的主要功能如下：\n\n"
                           "• AI 自動名單分級與優先排序\n"
                           "• 智能對話摘要與客戶洞察\n"
                           "• 銷售 Pipeline 即時視覺化追蹤\n"
                           "• 自動化跟進提醒（Line、Email、任務）\n"
                           "• 報表與業績預測\n\n"
                           "這些功能特別適合台灣中小企業，能有效解決 Excel 管理分散的痛點。\n\n"
                           "您最想了解哪一部分呢？"}
    
    elif "demo" in text or "預約" in text or "試用" in text:
        return {"response": "好的！很高興您有興趣。\n\n"
                           "為了讓 demo 更符合您的需求，請告訴我：\n"
                           "1. 貴公司名稱與產業\n"
                           "2. 目前主要銷售痛點（例如 Excel 管理、跟進困難等）\n"
                           "我會盡快幫您安排合適的 demo 時間。"}
    
    elif "價格" in text or "多少錢" in text or "費用" in text:
        return {"response": "我們的方案分為三種：\n\n"
                           "• 基礎版：適合小型團隊\n"
                           "• 進階版：適合成長中企業（最推薦）\n"
                           "• 企業版：客製化功能 + 專屬支援\n\n"
                           "價格依用戶數量與功能而定。建議先預約 demo，我會根據您的規模給您最合適的報價。"}
    
    elif "跟 excel" in text or "excel" in text:
        return {"response": "跟 Excel 最大的不同是：\n\n"
                           "• Excel 需要手動更新，容易出錯、遺漏\n"
                           "• SalesFlow AI 能自動整合、智慧跟進、產生摘要\n"
                           "• 可大幅減少行政時間，讓業務專注在成交上\n\n"
                           "很多客戶反饋，使用後轉換率提升約 30-40%。"}
    
    elif any(k in text for k in ["真人", "人工", "客服", "轉接", "聯絡"]):
        return {"response": "好的，我已為您轉接人工客服，請稍等一下～\n\n"
                           "（如需立即聯繫，可直接加我 Line：您的業務 Line ID）"}
    
    else:
        return {"response": "您好！感謝您的訊息。\n\n"
                           "我可以幫您解答 SalesFlow AI CRM 的功能、價格、預約 demo 等問題。\n"
                           "請問您目前最關心哪一方面呢？"}

