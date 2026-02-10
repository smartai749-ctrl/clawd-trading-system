import yfinance as yf
import pandas as pd
import os
from datetime import datetime

def track_news_stocks():
    # 今日新聞標的
    stocks = {
        "6669.TW": "緯穎",
        "2327.TW": "國巨",
        "6510.TW": "精測",
        "2344.TW": "華邦電",
        "2467.TW": "志聖"
    }
    
    results = []
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    print(f"正在追蹤今日 ({today_str}) 新聞標的開盤狀況...")
    
    for symbol, name in stocks.items():
        try:
            ticker = yf.Ticker(symbol)
            # 獲取今日數據 (1d)
            df = ticker.history(period="1d")
            
            if not df.empty:
                open_p = df['Open'].iloc[0]
                current_p = df['Close'].iloc[-1] # 如果尚未收盤，這就是最新價
                change = (current_p - open_p) / open_p
                
                results.append({
                    "日期": today_str,
                    "代號": symbol,
                    "名稱": name,
                    "開盤價": round(open_p, 2),
                    "最新價/收盤價": round(current_p, 2),
                    "當日損益": f"{change:+.2%}"
                })
        except Exception as e:
            print(f"無法獲取 {symbol} 數據: {e}")
            
    if results:
        final_df = pd.DataFrame(results)
        # 存入歷史記錄檔，方便日後回測新聞勝率
        log_file = "/home/botuser/scripts/news_momentum_tracker.csv"
        if not os.path.isfile(log_file):
            final_df.to_csv(log_file, index=False, encoding='utf-8-sig')
        else:
            final_df.to_csv(log_file, mode='a', header=False, index=False, encoding='utf-8-sig')
            
        print("\n📈 【新聞利多股 - 當日損益追蹤】")
        print(final_df.to_string(index=False))
        return final_df

if __name__ == "__main__":
    track_news_stocks()
