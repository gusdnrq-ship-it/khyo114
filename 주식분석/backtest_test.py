#!/usr/bin/env python3
# Technical analysis: W-pattern double Bollinger Band backtest
import os
import sys
import json
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 5 stocks: 005930(Samsung), NVDA, 046970(Woori), 011790(SKC), 453830(TIGER K방산&우주)
stocks = {
    "005930": {"name": "Samsung Electronics", "ticker": "005930.KS"},
    "NVDA": {"name": "NVIDIA", "ticker": "NVDA"},
    "046970": {"name": "Woori Bank", "ticker": "046970.KS"},
    "011790": {"name": "SKC", "ticker": "011790.KS"},
    "453830": {"name": "TIGER K방산&우주", "ticker": "453830.KS"},
}

results = {}
today = datetime.now()
start_date = (today - timedelta(days=3*365)).strftime('%Y-%m-%d')  # 3 years ago

for code, info in stocks.items():
    print(f"\n=== Processing {info['name']} ({code}) ===")
    try:
        # Fetch price data
        ticker = info['ticker']
        df = yf.download(ticker, start=start_date, progress=False)
        
        if df.empty:
            print(f"  No data from yfinance for {ticker}")
            results[code] = {"error": "no_data", "name": info['name']}
            continue
        
        # Flatten MultiIndex columns if present
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        
        # Calculate Bollinger Bands
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['STD_20'] = df['Close'].rolling(window=20).std()
        df['BB_upper_2'] = df['SMA_20'] + 2 * df['STD_20']
        df['BB_lower_2'] = df['SMA_20'] - 2 * df['STD_20']
        df['BB_upper_1'] = df['SMA_20'] + 1 * df['STD_20']
        df['BB_lower_1'] = df['SMA_20'] - 1 * df['STD_20']
        df['BB_mid'] = df['SMA_20']
        
        # Remove NaN from rolling calculations
        df = df.dropna()
        
        n = len(df)
        if n < 60:
            print(f"  Not enough data points: {n}")
            results[code] = {"error": "not_enough_data", "name": info['name'], "df_len": n}
            continue
        
        # Detect W-pattern
        phase = 'NONE'
        first_bottom_price = None
        first_bottom_date = None
        rebound_high_price = None
        rebound_high_date = None
        second_bottom_price = None
        second_bottom_date = None
        
        for i in range(20, n - 10):
            close = df['Close'].iloc[i]
            bb_lower_1 = df['BB_lower_1'].iloc[i]
            bb_lower_2 = df['BB_lower_2'].iloc[i]
            bb_upper_1 = df['BB_upper_1'].iloc[i]
            bb_mid = df['BB_mid'].iloc[i]
            
            if phase == 'NONE':
                if close <= bb_lower_1:
                    look_back = 3
                    look_forward = 3
                    is_local_min = True
                    if i - look_back >= 0 and i + look_forward < n:
                        for j in range(i - look_back, i + look_forward + 1):
                            if j != i and df['Close'].iloc[j] <= close:
                                is_local_min = False
                                break
                    if is_local_min:
                        phase = 'FIRST_BOTTOM'
                        first_bottom_price = close
                        first_bottom_date = df.index[i]
                        print(f"  Phase 1: First bottom at {close} on {df.index[i].date()}")
            
            elif phase == 'FIRST_BOTTOM':
                if close >= bb_upper_1:
                    look_back = 2
                    look_forward = 2
                    is_local_max = True
                    if i - look_back >= 0 and i + look_forward < n:
                        for j in range(i - look_back, i + look_forward + 1):
                            if j != i and df['Close'].iloc[j] >= close:
                                is_local_max = False
                                break
                    if is_local_max:
                        phase = 'REBOUND'
                        rebound_high_price = close
                        rebound_high_date = df.index[i]
                        print(f"  Phase 2: Rebound to BB upper at {close} on {df.index[i].date()}")
            
            elif phase == 'REBOUND':
                if close <= bb_lower_2 and close > first_bottom_price:
                    look_back = 2
                    look_forward = 2
                    is_local_min = True
                    if i - look_back >= 0 and i + look_forward < n:
                        for j in range(i - look_back, i + look_forward + 1):
                            if j != i and df['Close'].iloc[j] <= close:
                                is_local_min = False
                                break
                    if is_local_min:
                        phase = 'SECOND_BOTTOM'
                        second_bottom_price = close
                        second_bottom_date = df.index[i]
                        print(f"  Phase 3: Second bottom (Higher Low) at {close} on {df.index[i].date()}")
            
            elif phase == 'SECOND_BOTTOM':
                if close > rebound_high_price:
                    phase = 'BREAKOUT'
                    print(f"  Phase 4: Neckline breakout at {close} on {df.index[i].date()}")
                    break
        
        # Determine final status and calculate parameters
        if phase == 'BREAKOUT':
            entry_price = rebound_high_price
            stop_loss = second_bottom_price
            target_price = rebound_high_price + (rebound_high_price - second_bottom_price)
            
            results[code] = {
                "error": None,
                "name": info['name'],
                "pattern": "W-pattern detected",
                "phase": phase,
                "entry_price": float(entry_price) if entry_price else None,
                "stop_loss": float(stop_loss) if stop_loss else None,
                "target_price": float(target_price) if target_price else None,
                "first_bottom_price": float(first_bottom_price) if first_bottom_price else None,
                "first_bottom_date": str(first_bottom_date) if first_bottom_date else None,
                "rebound_high_price": float(rebound_high_price) if rebound_high_price else None,
                "rebound_high_date": str(rebound_high_date) if rebound_high_date else None,
                "second_bottom_price": float(second_bottom_price) if second_bottom_price else None,
                "second_bottom_date": str(second_bottom_date) if second_bottom_date else None,
                "data_points": len(df),
                "period": f"{start_date} to {today.strftime('%Y-%m-%d')}"
            }
            print(f"  ✅ W-pattern completed! Entry: {entry_price}, Stop: {stop_loss}, Target: {target_price}")
        else:
            current_price = df['Close'].iloc[-1]
            results[code] = {
                "error": None,
                "name": info['name'],
                "pattern": f"Phase: {phase}",
                "phase": phase,
                "current_price": float(current_price),
                "data_points": len(df),
                "period": f"{start_date} to {today.strftime('%Y-%m-%d')}"
            }
            print(f"  Current phase: {phase}, current price: {current_price}")
            
    except Exception as e:
        print(f"  Error: {e}")
        import traceback
        traceback.print_exc()
        results[code] = {"error": str(e), "name": info['name']}

# Save results
output_path = '/home/runner/work/khyo114/khyo114/주식분석/data/technical_backtest_results.json'
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\n\nResults saved to: {output_path}")