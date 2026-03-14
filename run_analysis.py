#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
标普500分析器启动脚本
提供多种运行方式
"""

import argparse
import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sp500_analyzer import SP500Analyzer
from quick_analyzer import QuickSP500Analyzer


def run_full_analysis(use_mock: bool = False, save_to_file: bool = True):
    """运行完整分析"""
    print("🚀 启动完整标普500分析...")
    analyzer = SP500Analyzer()
    analyzer.run_analysis(save_to_file=save_to_file, use_mock_data=use_mock)


def run_quick_analysis(use_mock: bool = False):
    """运行快速分析"""
    print("⚡ 启动快速标普500分析...")
    analyzer = QuickSP500Analyzer()
    analyzer.analyze_all(use_mock_data=use_mock)


def setup_schedule():
    """设置定时任务"""
    print("⏰ 设置定时任务（每天凌晨3点自动运行）...")
    print("按 Ctrl+C 退出定时任务模式")
    
    from sp500_analyzer import schedule_daily_analysis
    schedule_daily_analysis()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='标普500股票分析器')
    parser.add_argument('--mode', choices=['full', 'quick', 'schedule'], default='quick',
                       help='运行模式：full（完整分析）, quick（快速分析）, schedule（定时任务）')
    parser.add_argument('--no-save', action='store_true',
                       help='不保存结果到文件（仅适用于完整分析模式）')
    parser.add_argument('--mock', action='store_true',
                       help='使用模拟数据进行测试')
    
    args = parser.parse_args()
    
    if args.mode == 'full':
        run_full_analysis(use_mock=args.mock, save_to_file=not args.no_save)
    elif args.mode == 'quick':
        run_quick_analysis(use_mock=args.mock)
    elif args.mode == 'schedule':
        setup_schedule()


if __name__ == "__main__":
    main()