import yfinance as yf
import pandas as pd

def get_adr_impact():
    symbols = {
        "TSM": "台積電 ADR",
        "UMC": "聯電 ADR",
        "ASX": "日月光 ADR",
        "^TWII": "台股加權指數",
        "^IXIC": "那斯達克",
        "^SOX": "費城半導體"
    }
    
    report = []
    print("正在抓取美股收盤數據...")
    
    for sym, name in symbols.items():
        try:
            ticker = yf.Ticker(sym)
            # 獲取最近 5 天數據以確保有足夠的收盤價
            hist = ticker.history(period="5d")
            if len(hist) >= 2:
                last_close = hist['Close'].iloc[-1]
                prev_close = hist['Close'].iloc[-2]
                change_pct = (last_close - prev_close) / prev_close
                report.append({
                    "名稱": name,
                    "最新價格": f"{last_close:.2f}",
                    "漲跌幅": f"{change_pct:+.2%}"
                })
        except:
            continue
            
    df = pd.DataFrame(report)
    print("\n🌎 【美股 ADR 與大盤連動快報】")
    print(df.to_string(index=False))
    
    # 邏輯判斷
    tsm_change = float(df[df['名稱'] == '台積電 ADR']['漲跌幅'].str.replace('%', '').iloc[0])
    sox_change = float(df[df['名稱'] == '費城半導體']['漲跌幅'].str.replace('%', '').iloc[0])
    
    print("\n💡 秘書分析結論：")
    if tsm_change > 1 and sox_change > 1:
        print("🔥 半導體強勢：美股費半與 TSMC ADR 同步大漲，預計台股今日開盤強勢，台積電開盤點位可望向上跳空 10-15 元。")
    elif tsm_change < -1:
        print("❄️ 開盤保守：TSMC ADR 走跌，台股開盤壓力較大，建議開盤前 15 分鐘先觀察權值股支撐。")
    else:
        print("⚖️ 平盤震盪：美股波動不大，預計今日台股開平附近，以族群表現（如封測、軟板）為主。")

if __name__ == "__main__":
    get_adr_impact()
