import requests
import json
import os

# 從設定檔讀取 API Key
with open(os.path.expanduser("~/.config/notion/api_key"), "r") as f:
    NOTION_KEY = f.read().strip()

DATABASE_ID = "3030ad75323780959c45d722e8c61a3a"
HEADERS = {
    "Authorization": f"Bearer {NOTION_KEY}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json"
}

def update_database_properties():
    url = f"https://api.notion.com/v1/databases/{DATABASE_ID}"
    
    # 定義要新增的欄位
    payload = {
        "properties": {
            "日期": {"date": {}},
            "代號": {"rich_text": {}},
            "開盤價": {"number": {"format": "number"}},
            "收盤價": {"number": {"format": "number"}},
            "損益%": {"rich_text": {}},
            "策略標籤": {
                "select": {
                    "options": [
                        {"name": "新聞利多", "color": "blue"},
                        {"name": "隔日沖狙擊", "color": "red"},
                        {"name": "波段贏家", "color": "green"}
                    ]
                }
            }
        }
    }
    
    response = requests.patch(url, headers=HEADERS, data=json.dumps(payload))
    if response.status_code == 200:
        print("Notion 欄位更新成功！")
    else:
        print(f"失敗: {response.text}")

def sync_today_data():
    # 今日數據 (緯穎, 國巨, 華邦電, 志聖)
    data = [
        {"名稱": "華邦電", "代號": "2344.TW", "開盤": 106.0, "最新": 107.5, "損益": "+1.42%", "標籤": "新聞利多"},
        {"名稱": "緯穎", "代號": "6669.TW", "開盤": 3705.0, "最新": 3630.0, "損益": "-2.02%", "標籤": "新聞利多"},
        {"名稱": "國巨", "代號": "2327.TW", "開盤": 257.0, "最新": 250.0, "損益": "-2.72%", "標籤": "新聞利多"},
        {"名稱": "志聖", "代號": "2467.TW", "開盤": 288.5, "最新": 268.5, "損益": "-6.93%", "標籤": "新聞利多"}
    ]
    
    url = "https://api.notion.com/v1/pages"
    today = "2026-02-10"
    
    for item in data:
        # 判斷損益顏色：+ 為紅，- 為綠
        is_positive = "+" in item["損益"]
        color = "red" if is_positive else "green"
        
        payload = {
            "parent": {"database_id": DATABASE_ID},
            "properties": {
                "名稱": {"title": [{"text": {"content": item["名稱"]}}]},
                "日期": {"date": {"start": today}},
                "代號": {"rich_text": [{"text": {"content": item["代號"]}}]},
                "開盤價": {"number": item["開盤"]},
                "收盤價": {"number": item["最新"]},
                "損益%": {
                    "rich_text": [
                        {
                            "text": {"content": item["損益"]},
                            "annotations": {"color": color, "bold": True}
                        }
                    ]
                },
                "策略標籤": {"select": {"name": item["標籤"]}}
            }
        }
        requests.post(url, headers=HEADERS, data=json.dumps(payload))
    print("今日數據已重新同步至 Notion，並套用紅綠色格式！")

if __name__ == "__main__":
    update_database_properties()
    sync_today_data()
