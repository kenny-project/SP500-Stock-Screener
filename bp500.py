import yfinance as yf
import schedule
import time
import pandas as pd
from datetime import datetime, timedelta
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('sp500_analysis.log'),
        logging.StreamHandler()
    ]
)

# 标普500成分股列表（yfinance的标普500代码是^GSPC，成分股可通过维基百科获取）
def get_sp500_tickers():
    """获取标普500成分股代码列表"""
    try:
        # 从维基百科获取标普500成分股
        url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
        table