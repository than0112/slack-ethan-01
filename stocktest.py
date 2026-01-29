import yfinance as yf
import requests
import json
import os
from datetime import datetime

def get_stock_data():
    # 定義追蹤目標：台積電、鴻海、台達電
    target_stocks = {
        "2330.TW": "台積電",
        "2317.TW": "鴻海",
        "2308.TW": "台達電"
    }
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": f"📅 每日股市觀察報告 ({now})", "emoji": True}
        },
        {"type": "divider"}
    ]

    for symbol, name in target_stocks.items():
        ticker = yf.Ticker(symbol)
        # 抓取最近兩天的歷史資料計算漲跌
        hist = ticker.history(period="2d")
        info = ticker.info
        
        if len(hist) >= 2:
            current_price = hist['Close'].iloc[-1]
            prev_close = hist['Close'].iloc[-2]
            change = current_price - prev_close
            change_percent = (change / prev_close) * 100
            
            # 財務指標指標
            pe_ratio = info.get('trailingPE', 'N/A')
            day_high = info.get('dayHigh', 0)
            day_low = info.get('dayLow', 0)
            
            # 根據漲跌決定顏色與符號
            status_emoji = "🔴" if change > 0 else "🟢" if change < 0 else "⚪"
            
            stock_section = {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*{status_emoji} {name} ({symbol.split('.')[0]})*\n"
                            f"價格：*NT$ {current_price:.2f}* ({change_percent:+.2f}%)\n"
                            f"高/低：`{day_high:.1f} / {day_low:.1f}` | 本益比：`{pe_ratio}`"
                },
                "accessory": {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "查看圖表"},
                    "url": f"https://finance.yahoo.com/quote/{symbol}"
                }
            }
            blocks.append(stock_section)
            blocks.append({"type": "divider"})

    return blocks

def send_to_slack(blocks):
    # 從 GitHub Secrets 讀取網址
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    
    if not webhook_url:
        print("錯誤：找不到環境變數 SLACK_WEBHOOK_URL")
        return

    payload = {"blocks": blocks}
    response = requests.post(
        webhook_url,
        data=json.dumps(payload),
        headers={'Content-Type': 'application/json'}
    )
    
    if response.status_code == 200:
        print("✅ 報告已成功送出！")
    else:
        print(f"❌ 送出失敗：{response.status_code}")

if __name__ == "__main__":
    report = get_stock_data()
    send_to_slack(report)