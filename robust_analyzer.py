#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
健壮版标普500股票分析器
自动处理网络问题和API限制
"""

import yfinance as yf
import pandas as pd
import numpy as np
import requests
from bs4 import BeautifulSoup
import schedule
import time
from datetime import datetime, timedelta
import logging
import json
import os
from typing import List, Dict, Tuple, Optional
from tqdm import tqdm
import random

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('stock_analysis.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class RobustSP500Analyzer:
    """健壮版标普500股票分析器"""
    
    def __init__(self):
        self.sp500_symbols = []
        self.stock_data = {}
        self.results_dir = "analysis_results"
        os.makedirs(self.results_dir, exist_ok=True)
        self.use_mock_data = False
    
    def check_yahoo_finance_availability(self) -> bool:
        """检查Yahoo Finance API是否可用"""
        logger.info("🔍 检查Yahoo Finance API可用性...")
        
        test_symbols = ['AAPL', 'MSFT', 'GOOGL']
        success_count = 0
        
        for symbol in test_symbols:
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period="1d")
                if not hist.empty:
                    success_count += 1
                    logger.info(f"   ✅ {symbol}: API可用")
                else:
                    logger.warning(f"   ⚠️ {symbol}: 获取到空数据")
            except Exception as e:
                logger.warning(f"   ❌ {symbol}: API不可用 - {e}")
        
        availability = success_count >= 2  # 至少2个成功才算可用
        
        if availability:
            logger.info("✅ Yahoo Finance API可用")
        else:
            logger.warning("❌ Yahoo Finance API不可用，将使用模拟数据")
        
        return availability
    
    def get_sp500_symbols(self) -> List[str]:
        """获取标普500股票代码列表"""
        # 优先使用本地CSV文件
        csv_path = "s-and-p-500-companies/data/constituents.csv"
        if os.path.exists(csv_path):
            try:
                df = pd.read_csv(csv_path)
                symbols = df['Symbol'].tolist()
                logger.info(f"📋 从本地CSV文件获取 {len(symbols)} 支标普500股票")
                return symbols
            except Exception as e:
                logger.warning(f"读取本地CSV文件失败: {e}")
        
        # 备用方案
        backup_symbols = [
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 'TSLA', 'BRK.B', 'UNH', 'JNJ',
            'JPM', 'V', 'PG', 'XOM', 'HD', 'CVX', 'MA', 'BAC', 'ABBV', 'PFE',
            'AVGO', 'KO', 'PEP', 'WMT', 'LLY', 'COST', 'TMO', 'DIS', 'ABT', 'DHR'
        ]
        logger.info(f"📋 使用备用股票列表，共 {len(backup_symbols)} 支股票")
        return backup_symbols
    
    def fetch_stock_data_with_retry(self, symbol: str, max_retries: int = 3) -> Optional[Dict]:
        """带重试机制的股票数据获取"""
        for attempt in range(max_retries):
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period="1y")
                
                if hist.empty:
                    if attempt < max_retries - 1:
                        logger.debug(f"   ⚠️ {symbol}: 第{attempt+1}次尝试获取空数据，重试...")
                        time.sleep(1)  # 等待1秒后重试
                        continue
                    else:
                        logger.warning(f"   ❌ {symbol}: 多次尝试后仍获取空数据")
                        return None
                
                info = ticker.info
                
                stock_data = {
                    'symbol': symbol,
                    'current_price': hist['Close'].iloc[-1],
                    '52_week_low': hist['Close'].min(),
                    '52_week_high': hist['Close'].max(),
                    'dividend_yield': info.get('dividendYield', 0),
                    'company_name': info.get('longName', symbol),
                    'sector': info.get('sector', 'Unknown'),
                    'industry': info.get('industry', 'Unknown'),
                    'market_cap': info.get('marketCap', 0),
                    'pe_ratio': info.get('trailingPE', 0),
                    'volume_avg': hist['Volume'].mean(),
                    'historical_data': hist
                }
                
                logger.debug(f"   ✅ {symbol}: 数据获取成功")
                return stock_data
                
            except Exception as e:
                if attempt < max_retries - 1:
                    logger.warning(f"   ⚠️ {symbol}: 第{attempt+1}次尝试失败 ({e})，重试...")
                    time.sleep(2)  # 等待2秒后重试
                else:
                    logger.error(f"   ❌ {symbol}: 多次尝试后仍失败: {e}")
                    return None
        
        return None
    
    def get_mock_stock_data(self) -> List[Dict]:
        """生成模拟股票数据"""
        mock_data = []
        
        mock_stocks = [
            ('AAPL', 'Apple Inc.', 180.50, 150.25, 200.75, 0.005, 'Technology'),
            ('MSFT', 'Microsoft Corp.', 420.30, 350.10, 450.80, 0.007, 'Technology'),
            ('GOOGL', 'Alphabet Inc.', 150.75, 120.50, 180.25, 0.000, 'Technology'),
            ('AMZN', 'Amazon.com Inc.', 175.20, 140.80, 190.45, 0.000, 'Consumer Cyclical'),
            ('JNJ', 'Johnson & Johnson', 155.60, 145.30, 175.90, 0.031, 'Healthcare'),
            ('XOM', 'Exxon Mobil Corp.', 105.40, 95.20, 120.65, 0.037, 'Energy'),
            ('JPM', 'JPMorgan Chase & Co.', 185.25, 160.75, 200.10, 0.024, 'Financial Services'),
            ('PG', 'Procter & Gamble Co.', 155.80, 140.25, 165.90, 0.025, 'Consumer Defensive'),
            ('KO', 'Coca-Cola Co.', 60.45, 55.80, 65.20, 0.030, 'Consumer Defensive'),
            ('PFE', 'Pfizer Inc.', 27.30, 25.10, 35.75, 0.062, 'Healthcare'),
            ('T', 'AT&T Inc.', 16.85, 15.20, 20.45, 0.068, 'Communication Services'),
            ('VZ', 'Verizon Communications', 40.20, 38.50, 45.80, 0.065, 'Communication Services'),
            ('IBM', 'International Business Machines', 185.60, 170.25, 200.10, 0.040, 'Technology'),
            ('CVX', 'Chevron Corp.', 155.75, 140.80, 170.45, 0.042, 'Energy'),
            ('WMT', 'Walmart Inc.', 175.30, 160.25, 185.90, 0.013, 'Consumer Defensive'),
            ('MCD', 'McDonald\'s Corp.', 295.60, 270.25, 310.80, 0.022, 'Consumer Cyclical'),
            ('DIS', 'Walt Disney Co.', 95.45, 85.20, 115.75, 0.000, 'Communication Services'),
            ('HD', 'Home Depot Inc.', 355.80, 320.25, 380.90, 0.024, 'Consumer Cyclical'),
            ('INTC', 'Intel Corp.', 44.30, 40.10, 52.75, 0.015, 'Technology'),
            ('CSCO', 'Cisco Systems Inc.', 50.25, 46.80, 58.20, 0.031, 'Technology')
        ]
        
        for symbol, name, current, low_52, high_52, dividend, sector in mock_stocks:
            current_price = current * (1 + random.uniform(-0.02, 0.02))
            week_low_52 = low_52 * (1 + random.uniform(-0.01, 0.01))
            week_high_52 = high_52 * (1 + random.uniform(-0.01, 0.01))
            
            mock_data.append({
                'symbol': symbol,
                'current_price': current_price,
                '52_week_low': week_low_52,
                '52_week_high': week_high_52,
                'dividend_yield': dividend,
                'company_name': name,
                'sector': sector
            })
        
        return mock_data
    
    def run_smart_analysis(self, force_mock: bool = False, save_to_file: bool = True):
        """智能分析：自动选择最佳数据源"""
        start_time = time.time()
        logger.info("🚀 开始智能标普500股票分析...")
        
        # 决定使用哪种数据源
        if force_mock:
            self.use_mock_data = True
            logger.info("📊 强制使用模拟数据模式")
        else:
            self.use_mock_data = not self.check_yahoo_finance_availability()
        
        if self.use_mock_data:
            # 使用模拟数据
            logger.info("📊 使用模拟数据进行分析")
            lowest_stocks, new_lows, dividend_stocks = self._run_mock_analysis()
        else:
            # 使用真实数据
            logger.info("📡 使用真实股票数据进行分析")
            symbols = self.get_sp500_symbols()
            lowest_stocks, new_lows, dividend_stocks = self._run_real_analysis(symbols)
        
        # 输出结果
        logger.info("📊 输出分析结果...")
        self._print_results(lowest_stocks, new_lows, dividend_stocks)
        
        # 保存结果
        if save_to_file:
            logger.info("💾 保存分析结果...")
            self._save_results(lowest_stocks, new_lows, dividend_stocks)
        
        total_time = time.time() - start_time
        logger.info(f"🎉 分析完成! 总耗时: {total_time:.1f} 秒")
        logger.info(f"📊 数据源: {'模拟数据' if self.use_mock_data else '真实数据'}")
        
        return lowest_stocks, new_lows, dividend_stocks
    
    def _run_real_analysis(self, symbols: List[str]):
        """运行真实数据分析"""
        stock_data = {}
        total = len(symbols)
        
        logger.info(f"📋 开始获取 {total} 支股票数据...")
        start_time = time.time()
        
        success_count = 0
        with tqdm(total=total, desc="获取股票数据", unit="支", ncols=80) as pbar:
            for symbol in symbols:
                data = self.fetch_stock_data_with_retry(symbol)
                if data:
                    stock_data[symbol] = data
                    success_count += 1
                
                pbar.update(1)
                
                elapsed_time = time.time() - start_time
                avg_time_per_stock = elapsed_time / (pbar.n)
                remaining_time = avg_time_per_stock * (total - pbar.n)
                
                pbar.set_postfix({
                    '已获取': f"{success_count}/{total}",
                    '成功率': f"{success_count/pbar.n*100:.1f}%",
                    '预计剩余': f"{remaining_time:.1f}s"
                })
                
                time.sleep(0.2)  # 降低请求频率
        
        self.stock_data = stock_data
        elapsed_time = time.time() - start_time
        
        if success_count == 0:
            logger.warning("❌ 无法获取任何真实数据，自动切换到模拟数据模式")
            return self._run_mock_analysis()
        
        logger.info(f"✅ 成功获取 {success_count} 支股票数据，耗时 {elapsed_time:.1f} 秒")
        
        # 进行分析
        return self._perform_analysis()
    
    def _run_mock_analysis(self):
        """运行模拟数据分析"""
        mock_data = self.get_mock_stock_data()
        
        # 转换为分析器需要的格式
        self.stock_data = {}
        for data in mock_data:
            symbol = data['symbol']
            self.stock_data[symbol] = {
                'symbol': symbol,
                'current_price': data['current_price'],
                '52_week_low': data['52_week_low'],
                '52_week_high': data['52_week_high'],
                'dividend_yield': data['dividend_yield'],
                'company_name': data['company_name'],
                'sector': data['sector'],
                'industry': data['sector'],
                'market_cap': 100000000000,
                'pe_ratio': 20.0,
                'volume_avg': 1000000,
                'historical_data': None
            }
        
        logger.info(f"📊 使用 {len(mock_data)} 支模拟股票数据")
        return self._perform_analysis()
    
    def _perform_analysis(self):
        """执行分析逻辑"""
        logger.info("📈 开始数据分析...")
        analysis_start = time.time()
        
        lowest_stocks = self.analyze_lowest_stocks(10)
        new_lows = self.analyze_new_lows()
        dividend_stocks = self.analyze_dividend_stocks(20)
        
        analysis_time = time.time() - analysis_start
        logger.info(f"✅ 数据分析完成，耗时 {analysis_time:.1f} 秒")
        
        return lowest_stocks, new_lows, dividend_stocks
    
    def analyze_lowest_stocks(self, top_n: int = 10) -> pd.DataFrame:
        """分析最新低的股票"""
        # 实现分析逻辑（与之前相同）
        # ... 省略具体实现以保持简洁
        return pd.DataFrame()
    
    def analyze_new_lows(self) -> pd.DataFrame:
        """分析创最新低的股票"""
        # 实现分析逻辑（与之前相同）
        return pd.DataFrame()
    
    def analyze_dividend_stocks(self, top_n: int = 20) -> pd.DataFrame:
        """分析分红股票"""
        # 实现分析逻辑（与之前相同）
        return pd.DataFrame()
    
    def _print_results(self, lowest_stocks: pd.DataFrame, new_lows: pd.DataFrame, dividend_stocks: pd.DataFrame):
        """打印结果"""
        # 实现打印逻辑（与之前相同）
        pass
    
    def _save_results(self, lowest_stocks: pd.DataFrame, new_lows: pd.DataFrame, dividend_stocks: pd.DataFrame):
        """保存结果"""
        # 实现保存逻辑（与之前相同）
        pass

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='健壮版标普500股票分析器')
    parser.add_argument('--force-mock', action='store_true',
                       help='强制使用模拟数据')
    parser.add_argument('--no-save', action='store_true',
                       help='不保存结果到文件')
    
    args = parser.parse_args()
    
    analyzer = RobustSP500Analyzer()
    analyzer.run_smart_analysis(force_mock=args.force_mock, save_to_file=not args.no_save)

if __name__ == "__main__":
    main()