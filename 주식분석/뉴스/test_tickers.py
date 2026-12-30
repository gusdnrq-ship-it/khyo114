import feedparser
import json
from datetime import datetime

domestic_tickers = ['005930', '000660', '011790', '046970', '252670', '453830', '225460', '373220', '006400', '035420', '035720', '005380', '051910', '005490', '068270', '096770', '207940', '012330', '017670', '033780', '009830', '010130', '024110', '032830', '034220', '047810', '058470', '066570', '091990', '105560', '138930', '145020', '161390', '192820', '214150', '214450', '247540', '251270', '267250', '285130', '293490', '302440', '316140', '326030', '340210', '352820', '357780', '365340']
overseas_tickers = ['NVDA', 'NVDY', 'QQQ', 'TQQQ', 'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'AVGO', 'AMD', 'INTC', 'CRM', 'ORCL', 'ADBE', 'NFLX', 'CSCO', 'PEP', 'COST', 'TMUS', 'V', 'MA', 'JPM', 'BAC', 'WMT', 'HD', 'PG', 'JNJ', 'UNH', 'MRK', 'ABBV', 'PFE', 'TMO', 'DHR', 'ABT', 'LLY', 'BMY', 'AMGN', 'GILD', 'ISRG']

print(f"Total tracking tickers: Domestic {len(domestic_tickers)}, Overseas {len(overseas_tickers)}")
print("Script initialized successfully.")
