#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
标普500股票分析器
功能：
1. 分析标普500最新低的10支股票
2. 分析1年内历史创最新低的股票
3. 分析分红比例最好的20支股票
4. 支持定时任务（每天3点）和手动触发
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

class SP500Analyzer:
    """标普500股票分析器"""
    
    def __init__(self):
        self.sp500_symbols = []
        self.stock_data = {}
        self.results_dir = "analysis_results"
        os.makedirs(self.results_dir, exist_ok=True)
    
    def get_sp500_symbols(self) -> List[str]:
        """
        获取标普500股票代码列表
        Returns: 标普500股票代码列表
        """
        try:
            # 从维基百科获取标普500成分股
            url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
            response = requests.get(url, timeout=10)  # 设置10秒超时
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 找到股票代码表格
            table = soup.find('table', {'id': 'constituents'})
            symbols = []
            
            for row in table.find_all('tr')[1:]:  # 跳过表头
                cells = row.find_all('td')
                if len(cells) > 0:
                    symbol = cells[0].text.strip()
                    symbols.append(symbol)
            
            self.sp500_symbols = symbols
            logger.info(f"成功获取 {len(symbols)} 支标普500股票")
            return symbols
            
        except Exception as e:
            logger.error(f"获取标普500股票列表失败: {e}")
            # 备用方案：使用已知的标普500股票列表
            return self._get_backup_symbols()
    
    def _get_backup_symbols(self) -> List[str]:
        """备用方案：从本地CSV文件获取标普500股票代码"""
        try:
            # 尝试从本地CSV文件读取标普500成分股
            csv_path = "s-and-p-500-companies/data/constituents.csv"
            if os.path.exists(csv_path):
                df = pd.read_csv(csv_path)
                symbols = df['Symbol'].tolist()
                logger.info(f"从本地CSV文件获取 {len(symbols)} 支标普500股票")
                return symbols
            else:
                logger.warning(f"本地CSV文件不存在: {csv_path}")
        except Exception as e:
            logger.warning(f"读取本地CSV文件失败: {e}")
        
        # 如果本地文件读取失败，使用硬编码的备选列表
        backup_symbols = [
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 'TSLA', 'BRK.B', 'UNH', 'JNJ',
            'JPM', 'V', 'PG', 'XOM', 'HD', 'CVX', 'MA', 'BAC', 'ABBV', 'PFE',
            'AVGO', 'KO', 'PEP', 'WMT', 'LLY', 'COST', 'TMO', 'DIS', 'ABT', 'DHR'
        ]
        logger.info(f"使用硬编码备用股票列表，共 {len(backup_symbols)} 支股票")
        return backup_symbols
    
    def fetch_stock_data(self, symbol: str, period: str = "1y") -> Optional[Dict]:
        """
        获取单支股票数据
        Args:
            symbol: 股票代码
            period: 数据周期（1y=1年）
        Returns: 股票数据字典
        """
        try:
            ticker = yf.Ticker(symbol)
            
            # 获取历史价格数据
            hist = ticker.history(period=period)
            if hist.empty:
                return None
            
            # 获取基本信息
            info = ticker.info
            
            stock_data = {
                'symbol': symbol,
                'current_price': hist['Close'].iloc[-1],
                '52_week_low': hist['Close'].min(),
                '52_week_high': hist['Close'].max(),
                'volume_avg': hist['Volume'].mean(),
                'dividend_yield': info.get('dividendYield', 0),
                'company_name': info.get('longName', ''),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'historical_data': hist
            }
            
            return stock_data
            
        except Exception as e:
            logger.warning(f"获取股票 {symbol} 数据失败: {e}")
            return None
    
    def fetch_all_stock_data(self, symbols: List[str]) -> Dict[str, Dict]:
        """
        批量获取所有股票数据
        Args:
            symbols: 股票代码列表
        Returns: 股票数据字典
        """
        stock_data = {}
        total = len(symbols)
        
        logger.info("开始批量获取股票数据...")
        start_time = time.time()
        
        # 使用tqdm显示实时进度条
        with tqdm(total=total, desc="获取股票数据", unit="支", ncols=80) as pbar:
            for i, symbol in enumerate(symbols, 1):
                data = self.fetch_stock_data(symbol)
                if data:
                    stock_data[symbol] = data
                
                # 更新进度条
                pbar.update(1)
                
                # 显示实时进度信息
                elapsed_time = time.time() - start_time
                avg_time_per_stock = elapsed_time / i
                remaining_time = avg_time_per_stock * (total - i)
                
                pbar.set_postfix({
                    '已获取': f"{len(stock_data)}/{total}",
                    '成功率': f"{len(stock_data)/i*100:.1f}%",
                    '预计剩余': f"{remaining_time:.1f}s"
                })
                
                # 避免请求过于频繁
                time.sleep(0.1)
        
        elapsed_time = time.time() - start_time
        logger.info(f"✅ 成功获取 {len(stock_data)} 支股票数据，耗时 {elapsed_time:.1f} 秒")
        return stock_data
    
    def analyze_lowest_stocks(self, top_n: int = 10) -> pd.DataFrame:
        """
        分析最新低的10支股票
        Args:
            top_n: 返回前N支股票
        Returns: 分析结果DataFrame
        """
        if not self.stock_data:
            logger.error("没有可用的股票数据")
            return pd.DataFrame()
        
        # 计算每支股票距离52周低点的百分比
        analysis_results = []
        
        for symbol, data in self.stock_data.items():
            current_price = data['current_price']
            week_low_52 = data['52_week_low']
            
            if week_low_52 > 0:  # 避免除零错误
                # 计算当前价格距离52周低点的百分比
                distance_from_low = ((current_price - week_low_52) / week_low_52) * 100
                
                analysis_results.append({
                    'Symbol': symbol,
                    'Company': data['company_name'],
                    'Current Price': current_price,
                    '52 Week Low': week_low_52,
                    'Distance from Low (%)': distance_from_low,
                    'Sector': data['sector'],
                    'Volume Avg': data['volume_avg']
                })
        
        # 按距离低点百分比排序（最小的在前）
        df = pd.DataFrame(analysis_results)
        df = df.sort_values('Distance from Low (%)').head(top_n)
        
        return df
    
    def analyze_new_lows(self) -> pd.DataFrame:
        """
        分析1年内历史创最新低的股票
        Returns: 分析结果DataFrame
        """
        if not self.stock_data:
            logger.error("没有可用的股票数据")
            return pd.DataFrame()
        
        new_lows = []
        
        for symbol, data in self.stock_data.items():
            hist_data = data['historical_data']
            current_price = data['current_price']
            week_low_52 = data['52_week_low']
            
            # 对于模拟数据或没有历史数据的情况，使用简化逻辑
            if hist_data is None:
                # 简化判断：当前价格接近52周低点（距离低点5%以内）
                if week_low_52 > 0:
                    distance_from_low = ((current_price - week_low_52) / week_low_52) * 100
                    if distance_from_low <= 5:  # 距离低点5%以内
                        week_high_52 = data['52_week_high']
                        decline_from_high = ((week_high_52 - current_price) / week_high_52) * 100
                        
                        new_lows.append({
                            'Symbol': symbol,
                            'Company': data['company_name'],
                            'Current Price': current_price,
                            '52 Week High': week_high_52,
                            'Decline from High (%)': decline_from_high,
                            'Sector': data['sector'],
                            'Volume Avg': data['volume_avg']
                        })
            else:
                # 原始逻辑：检查当前价格是否是过去30天的最低点
                recent_low = hist_data['Close'].tail(30).min()
                
                if current_price <= recent_low:
                    # 计算距离52周高点的跌幅
                    week_high_52 = data['52_week_high']
                    decline_from_high = ((week_high_52 - current_price) / week_high_52) * 100
                    
                    new_lows.append({
                        'Symbol': symbol,
                        'Company': data['company_name'],
                        'Current Price': current_price,
                        '52 Week High': week_high_52,
                        'Decline from High (%)': decline_from_high,
                        'Sector': data['sector'],
                        'Volume Avg': data['volume_avg']
                    })
        
        df = pd.DataFrame(new_lows)
        if not df.empty:
            df = df.sort_values('Decline from High (%)', ascending=False)
        
        return df
    
    def analyze_dividend_stocks(self, top_n: int = 20) -> pd.DataFrame:
        """
        分析分红比例最好的20支股票
        Args:
            top_n: 返回前N支股票
        Returns: 分析结果DataFrame
        """
        if not self.stock_data:
            logger.error("没有可用的股票数据")
            return pd.DataFrame()
        
        dividend_stocks = []
        
        for symbol, data in self.stock_data.items():
            dividend_yield = data['dividend_yield'] or 0
            
            # 只考虑有分红的股票
            if dividend_yield > 0:
                dividend_stocks.append({
                    'Symbol': symbol,
                    'Company': data['company_name'],
                    'Current Price': data['current_price'],
                    'Dividend Yield (%)': dividend_yield * 100,
                    'Sector': data['sector'],
                    'P/E Ratio': data['pe_ratio'],
                    'Market Cap (B)': data['market_cap'] / 1e9
                })
        
        df = pd.DataFrame(dividend_stocks)
        df = df.sort_values('Dividend Yield (%)', ascending=False).head(top_n)
        
        return df
    
    def save_results(self, lowest_stocks: pd.DataFrame, new_lows: pd.DataFrame, dividend_stocks: pd.DataFrame):
        """保存分析结果到文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 保存为CSV文件
        lowest_stocks.to_csv(f"{self.results_dir}/lowest_stocks_{timestamp}.csv", index=False)
        new_lows.to_csv(f"{self.results_dir}/new_lows_{timestamp}.csv", index=False)
        dividend_stocks.to_csv(f"{self.results_dir}/dividend_stocks_{timestamp}.csv", index=False)
        
        # 保存为JSON文件（便于后续处理）
        results = {
            'analysis_time': timestamp,
            'lowest_stocks': lowest_stocks.to_dict('records'),
            'new_lows': new_lows.to_dict('records'),
            'dividend_stocks': dividend_stocks.to_dict('records')
        }
        
        with open(f"{self.results_dir}/analysis_summary_{timestamp}.json", 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"分析结果已保存到 {self.results_dir} 目录")
    
    def print_results(self, lowest_stocks: pd.DataFrame, new_lows: pd.DataFrame, dividend_stocks: pd.DataFrame):
        """打印分析结果"""
        print("\n" + "="*80)
        print("标普500股票分析报告")
        print("="*80)
        
        print("\n1. 最新低的10支股票（距离52周低点最近）:")
        print("-" * 60)
        if not lowest_stocks.empty:
            print(lowest_stocks.to_string(index=False))
        else:
            print("无数据")
        
        print("\n2. 1年内历史创最新低的股票:")
        print("-" * 60)
        if not new_lows.empty:
            print(new_lows.to_string(index=False))
        else:
            print("无数据")
        
        print("\n3. 分红比例最好的20支股票:")
        print("-" * 60)
        if not dividend_stocks.empty:
            print(dividend_stocks.to_string(index=False))
        else:
            print("无数据")
    
    def run_analysis(self, save_to_file: bool = True, use_mock_data: bool = False):
        """运行完整分析流程"""
        start_time = time.time()
        logger.info("🚀 开始标普500股票分析...")
        
        if use_mock_data:
            # 使用模拟数据
            logger.info("📊 使用模拟数据进行测试分析")
            lowest_stocks, new_lows, dividend_stocks = self._run_mock_analysis()
        else:
            # 获取股票列表
            logger.info("📋 获取标普500股票列表...")
            symbols = self.get_sp500_symbols()
            logger.info(f"✅ 获取到 {len(symbols)} 支股票")
            
            # 获取股票数据
            self.fetch_all_stock_data(symbols)
            
            # 进行分析
            logger.info("📈 开始数据分析...")
            analysis_start = time.time()
            lowest_stocks = self.analyze_lowest_stocks(10)
            new_lows = self.analyze_new_lows()
            dividend_stocks = self.analyze_dividend_stocks(20)
            analysis_time = time.time() - analysis_start
            logger.info(f"✅ 数据分析完成，耗时 {analysis_time:.1f} 秒")
        
        # 输出结果
        logger.info("📊 输出分析结果...")
        self.print_results(lowest_stocks, new_lows, dividend_stocks)
        
        # 保存结果
        if save_to_file:
            logger.info("💾 保存分析结果...")
            self.save_results(lowest_stocks, new_lows, dividend_stocks)
        
        total_time = time.time() - start_time
        logger.info(f"🎉 分析完成! 总耗时: {total_time:.1f} 秒")
        return lowest_stocks, new_lows, dividend_stocks
    
    def _run_mock_analysis(self):
        """运行模拟数据分析"""
        # 创建模拟数据
        from quick_analyzer import QuickSP500Analyzer
        quick_analyzer = QuickSP500Analyzer()
        mock_data = quick_analyzer.get_mock_stock_data()
        
        # 转换为完整版分析器需要的格式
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
                'market_cap': 100000000000,  # 默认市值
                'pe_ratio': 20.0,  # 默认市盈率
                'volume_avg': 1000000,  # 默认平均成交量
                'historical_data': None  # 模拟数据没有历史数据
            }
        
        # 进行分析
        lowest_stocks = self.analyze_lowest_stocks(10)
        new_lows = self.analyze_new_lows()
        dividend_stocks = self.analyze_dividend_stocks(20)
        
        return lowest_stocks, new_lows, dividend_stocks


def schedule_daily_analysis():
    """设置定时任务"""
    analyzer = SP500Analyzer()
    
    # 每天凌晨3点运行分析
    schedule.every().day.at("03:00").do(analyzer.run_analysis)
    
    logger.info("定时任务已设置：每天凌晨3点自动运行分析")
    
    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='标普500股票分析器')
    parser.add_argument('--mode', choices=['manual', 'schedule'], default='manual',
                       help='运行模式：manual（手动）或 schedule（定时）')
    parser.add_argument('--no-save', action='store_true',
                       help='不保存结果到文件')
    parser.add_argument('--mock', action='store_true',
                       help='使用模拟数据进行测试')
    
    args = parser.parse_args()
    
    analyzer = SP500Analyzer()
    
    if args.mode == 'schedule':
        print("启动定时任务模式...")
        print("分析将在每天凌晨3点自动运行")
        print("按 Ctrl+C 退出")
        schedule_daily_analysis()
    else:
        print("启动手动分析模式...")
        analyzer.run_analysis(save_to_file=not args.no_save, use_mock_data=args.mock)


if __name__ == "__main__":
    main()