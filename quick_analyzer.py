#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速标普500股票分析器（简化版）
用于快速测试和演示
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
import logging
import random
import time
from tqdm import tqdm

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class QuickSP500Analyzer:
    """快速标普500分析器"""
    
    def __init__(self):
        # 使用预定义的标普500主要成分股（避免网络请求）
        self.sp500_symbols = [
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 'TSLA', 'BRK.B', 'UNH', 'JNJ',
            'JPM', 'V', 'PG', 'XOM', 'HD', 'CVX', 'MA', 'BAC', 'ABBV', 'PFE',
            'AVGO', 'KO', 'PEP', 'WMT', 'LLY', 'COST', 'TMO', 'DIS', 'ABT', 'DHR',
            'NFLX', 'ADBE', 'CRM', 'CMCSA', 'T', 'NKE', 'PM', 'LIN', 'RTX', 'HON',
            'IBM', 'INTC', 'UPS', 'SBUX', 'GS', 'BA', 'CAT', 'MMM', 'GE', 'F'
        ]
    
    def fetch_stock_data(self, symbol: str) -> dict:
        """获取单支股票数据"""
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="1y")
            
            if hist.empty:
                return None
            
            info = ticker.info
            
            return {
                'symbol': symbol,
                'current_price': hist['Close'].iloc[-1],
                '52_week_low': hist['Close'].min(),
                '52_week_high': hist['Close'].max(),
                'dividend_yield': info.get('dividendYield', 0),
                'company_name': info.get('longName', symbol),
                'sector': info.get('sector', 'Unknown')
            }
            
        except Exception as e:
            logger.warning(f"获取 {symbol} 数据失败: {e}")
            return None
    
    def analyze_all(self, use_mock_data: bool = False):
        """运行完整分析"""
        start_time = time.time()
        logger.info("🚀 开始快速分析...")
        
        # 获取数据
        stock_data = []
        
        if use_mock_data:
            # 使用模拟数据进行测试
            logger.info("📊 使用模拟数据进行测试分析")
            stock_data = self.get_mock_stock_data()
            logger.info(f"✅ 使用模拟数据，共 {len(stock_data)} 支股票")
        else:
            # 尝试获取真实数据
            logger.info("📡 获取真实股票数据...")
            total = len(self.sp500_symbols)
            
            # 使用tqdm显示实时进度条
            with tqdm(total=total, desc="获取股票数据", unit="支", ncols=80) as pbar:
                for symbol in self.sp500_symbols:
                    data = self.fetch_stock_data(symbol)
                    if data:
                        stock_data.append(data)
                    
                    # 更新进度条
                    pbar.update(1)
                    
                    # 显示实时进度信息
                    elapsed_time = time.time() - start_time
                    avg_time_per_stock = elapsed_time / (pbar.n)
                    remaining_time = avg_time_per_stock * (total - pbar.n)
                    
                    pbar.set_postfix({
                        '已获取': f"{len(stock_data)}/{total}",
                        '成功率': f"{len(stock_data)/pbar.n*100:.1f}%",
                        '预计剩余': f"{remaining_time:.1f}s"
                    })
                    
                    # 避免请求过于频繁
                    time.sleep(0.1)
            
            if len(stock_data) == 0:
                logger.warning("⚠️ 无法获取真实数据，自动切换到模拟数据模式")
                stock_data = self.get_mock_stock_data()
            
            elapsed_time = time.time() - start_time
            logger.info(f"✅ 成功获取 {len(stock_data)} 支股票数据，耗时 {elapsed_time:.1f} 秒")
        
        # 分析最新低的10支股票
        logger.info("📉 分析最新低股票...")
        lowest_stocks = self.analyze_lowest_stocks(stock_data)
        
        # 分析创最新低的股票
        logger.info("🔻 分析创最新低股票...")
        new_lows = self.analyze_new_lows(stock_data)
        
        # 分析分红股票
        logger.info("💰 分析分红股票...")
        dividend_stocks = self.analyze_dividend_stocks(stock_data)
        
        # 打印结果
        logger.info("📊 输出分析结果...")
        self.print_results(lowest_stocks, new_lows, dividend_stocks)
        
        total_time = time.time() - start_time
        logger.info(f"🎉 快速分析完成! 总耗时: {total_time:.1f} 秒")
        
        return lowest_stocks, new_lows, dividend_stocks
    
    def analyze_lowest_stocks(self, stock_data: list) -> pd.DataFrame:
        """分析最新低的股票"""
        results = []
        
        for data in stock_data:
            current_price = data['current_price']
            week_low_52 = data['52_week_low']
            
            if week_low_52 > 0:
                distance_from_low = ((current_price - week_low_52) / week_low_52) * 100
                
                results.append({
                    '股票代码': data['symbol'],
                    '公司名称': data['company_name'],
                    '当前价格': f"${current_price:.2f}",
                    '52周低点': f"${week_low_52:.2f}",
                    '距离低点(%)': f"{distance_from_low:.2f}%",
                    '行业': data['sector']
                })
        
        df = pd.DataFrame(results)
        # 按距离低点百分比排序（最小的在前）
        df['距离低点数值'] = df['距离低点(%)'].str.rstrip('%').astype(float)
        df = df.sort_values('距离低点数值').head(10)
        df = df.drop('距离低点数值', axis=1)
        
        return df
    
    def analyze_new_lows(self, stock_data: list) -> pd.DataFrame:
        """分析创最新低的股票"""
        results = []
        
        for data in stock_data:
            current_price = data['current_price']
            week_high_52 = data['52_week_high']
            week_low_52 = data['52_week_low']
            
            # 简单判断：当前价格接近52周低点（距离低点5%以内）
            if week_low_52 > 0:
                distance_from_low = ((current_price - week_low_52) / week_low_52) * 100
                
                if distance_from_low <= 5:  # 距离低点5%以内
                    decline_from_high = ((week_high_52 - current_price) / week_high_52) * 100
                    
                    results.append({
                        '股票代码': data['symbol'],
                        '公司名称': data['company_name'],
                        '当前价格': f"${current_price:.2f}",
                        '52周高点': f"${week_high_52:.2f}",
                        '距高点跌幅(%)': f"{decline_from_high:.2f}%",
                        '行业': data['sector']
                    })
        
        df = pd.DataFrame(results)
        if not df.empty:
            df['跌幅数值'] = df['距高点跌幅(%)'].str.rstrip('%').astype(float)
            df = df.sort_values('跌幅数值', ascending=False)
            df = df.drop('跌幅数值', axis=1)
        
        return df
    
    def analyze_dividend_stocks(self, stock_data: list) -> pd.DataFrame:
        """分析分红股票"""
        results = []
        
        for data in stock_data:
            dividend_yield = data['dividend_yield'] or 0
            
            if dividend_yield > 0.01:  # 至少1%的分红率
                results.append({
                    '股票代码': data['symbol'],
                    '公司名称': data['company_name'],
                    '当前价格': f"${data['current_price']:.2f}",
                    '分红率(%)': f"{dividend_yield * 100:.2f}%",
                    '行业': data['sector']
                })
        
        df = pd.DataFrame(results)
        if not df.empty:
            df['分红数值'] = df['分红率(%)'].str.rstrip('%').astype(float)
            df = df.sort_values('分红数值', ascending=False).head(20)
            df = df.drop('分红数值', axis=1)
        
        return df
    
    def get_mock_stock_data(self) -> list:
        """生成模拟股票数据用于测试"""
        mock_data = []
        
        # 模拟一些知名标普500股票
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
            # 添加一些随机波动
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
    
    def print_results(self, lowest_stocks: pd.DataFrame, new_lows: pd.DataFrame, dividend_stocks: pd.DataFrame):
        """打印结果"""
        print("\n" + "="*80)
        print("标普500快速分析报告")
        print(f"分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        print("\n📉 最新低的10支股票（距离52周低点最近）:")
        print("-" * 80)
        if not lowest_stocks.empty:
            print(lowest_stocks.to_string(index=False))
        else:
            print("暂无数据")
        
        print("\n🔻 近期创最新低的股票（距离52周低点5%以内）:")
        print("-" * 80)
        if not new_lows.empty:
            print(new_lows.to_string(index=False))
        else:
            print("暂无此类股票")
        
        print("\n💰 分红比例最好的20支股票:")
        print("-" * 80)
        if not dividend_stocks.empty:
            print(dividend_stocks.to_string(index=False))
        else:
            print("暂无数据")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='快速标普500分析器')
    parser.add_argument('--mock', action='store_true',
                       help='使用模拟数据进行测试')
    
    args = parser.parse_args()
    
    analyzer = QuickSP500Analyzer()
    analyzer.analyze_all(use_mock_data=args.mock)


if __name__ == "__main__":
    main()