import requests
from bs4 import BeautifulSoup
import datetime
import sys

def get_retail_ratio(query_date=None):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'
        }
        
        date_param = f"&queryDate={query_date}" if query_date else ""
        
        # 1. Get Institutional Net Position
        url_inst = f"https://www.taifex.com.tw/cht/3/futContractsDate?queryType=2&marketCode=0&commodity_id=TMF{date_param}"
        resp_inst = requests.get(url_inst, headers=headers)
        soup_inst = BeautifulSoup(resp_inst.text, 'html.parser')
        
        rows = soup_inst.select('table.table_f tr')
        inst_net = 0
        found_tmf = False
        for row in rows:
            cols = [td.get_text(strip=True) for td in row.find_all('td')]
            if len(cols) > 0 and '微型臺指期貨' in cols[1]:
                found_tmf = True
                val = cols[-2].replace(',', '')
                inst_net += int(val)
            elif found_tmf and len(cols) > 0:
                if '投信' in cols[0] or '外資' in cols[0]:
                    val = cols[-2].replace(',', '')
                    inst_net += int(val)
                if '外資' in cols[0]:
                    break
        
        # 2. Get Total OI
        url_oi = f"https://www.taifex.com.tw/cht/3/futDailyMarketReport?queryType=2&marketCode=0&commodity_id=TMF{date_param}"
        resp_oi = requests.get(url_oi, headers=headers)
        soup_oi = BeautifulSoup(resp_oi.text, 'html.parser')
        
        rows_oi = soup_oi.select('table.table_f tr')
        total_oi = 0
        for row in rows_oi:
            cols = [td.get_text(strip=True) for td in row.find_all('td')]
            # Main table rows
            if len(cols) == 17 and cols[0] == 'TMF':
                oi_val = cols[12].replace(',', '')
                if oi_val.replace('-', '').isdigit():
                    total_oi += int(oi_val)
            elif len(cols) == 16 and cols[0].isdigit():
                oi_val = cols[11].replace(',', '')
                if oi_val.replace('-', '').isdigit():
                    total_oi += int(oi_val)
        
        if total_oi == 0:
            return "無法取得數據（可能是日期不正確或尚未更新）。", None
            
        retail_net = -inst_net
        ratio = (retail_net / total_oi) * 100
        
        interpretation = ""
        if ratio > 10:
            interpretation = "⚠️ 散戶大幅看多，行情可能偏空（逆向指標）。"
        elif ratio < -10:
            interpretation = "🚀 散戶大幅看空，行情可能偏多（逆向指標）。"
        else:
            interpretation = "😐 散戶動向不明確，目前中性看待。"
            
        display_date = query_date if query_date else datetime.datetime.now().strftime("%Y/%m/%d")
        result = (
            f"📊 *微台散戶多空比報告*\n"
            f"📅 日期：{display_date}\n"
            f"🔹 總未平倉量：{total_oi:,} 口\n"
            f"🔹 散戶淨部位：{retail_net:+,} 口\n"
            f"📈 *散戶多空比：{ratio:.2f}%*\n\n"
            f"💡 判讀：{interpretation}"
        )
        return result, ratio
    except Exception as e:
        return f"發生錯誤: {str(e)}", None

if __name__ == "__main__":
    q_date = sys.argv[1] if len(sys.argv) > 1 else None
    report, _ = get_retail_ratio(q_date)
    print(report)
