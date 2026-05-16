import requests
from db import connect_db
import time 
import tabulate
SYMBOL = "BTCUSDT" 
INTERVAL = "1m" 
times={'1m':60}

def fetch_market_data(symbol,interval):
    URL = ( f"https://api.binance.com/api/v3/klines" 
       f"?symbol={symbol}&interval={interval}&limit=1" )

    response=requests.get(URL)

    if response.status_code != 200: 
        print("API request failed") 
        return None
    
    data=response.json()
    candle=data[0]
    
    parsed_data = { "symbol": symbol, "interval": interval, "open_price": float(candle[1]), "high_price": float(candle[2]), "low_price": float(candle[3]), "close_price": float(candle[4]), "volume": float(candle[5]), "open_time": int(candle[0]), "close_time": int(candle[6]) }
    
    return parsed_data

def insrert_into_db(data):
    conn = connect_db()
    cursor=conn.cursor()

    query='''
        INSERT INTO market_data 
        (Symbol,Timeframe,Open_price,High_price,Low_price,Close_price,Volume , Open_time , Close_time)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)'''
    
    values=(
        data['symbol'],data['interval'],data['open_price'],data['high_price'],data['low_price'],data['close_price'],data['volume'],data['open_time'],data['close_time']
    )

    cursor.execute(query,values)

    conn.commit()

    print("Data Updated")

    cursor.close()
    conn.close()

def main():
    while True:
        try:
            data=fetch_market_data(SYMBOL,INTERVAL)
            
            if data:
                insrert_into_db(data)
                print( f"[INSERTED] {data['symbol']} | " f"Close: {data['close_price']} | " f"Volume: {data['volume']}" )

        except Exception as e:
            print(e)

        time.sleep(times[INTERVAL])

if __name__ == "__main__":
    main()