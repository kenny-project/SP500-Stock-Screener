#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网络连接诊断工具
检查系统是否能够正常访问Yahoo Finance API
"""

import requests
import yfinance as yf
import time
from datetime import datetime

def check_network():
    """检查网络连接"""
    print("🔍 开始网络诊断...")
    print("=" * 50)
    
    # 测试基本网络连接
    print("1. 测试基本网络连接...")
    try:
        response = requests.get("https://www.google.com", timeout=10)
        print(f"   ✅ 基本网络连接正常 (状态码: {response.status_code})")
    except Exception as e:
        print(f"   ❌ 基本网络连接失败: {e}")
        # return False
    
    # 测试Yahoo Finance网站
    print("2. 测试Yahoo Finance网站访问...")
    try:
        response = requests.get("https://finance.yahoo.com", timeout=10)
        print(f"   ✅ Yahoo Finance网站可访问 (状态码: {response.status_code})")
    except Exception as e:
        print(f"   ❌ Yahoo Finance网站访问失败: {e}")
    
    # 测试yfinance库
    print("3. 测试yfinance库功能...")
    test_symbols = ['AAPL', 'MSFT', 'GOOGL']
    success_count = 0
    
    for symbol in test_symbols:
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="1d")
            if not hist.empty:
                success_count += 1
                print(f"   ✅ {symbol}: 数据获取成功")
            else:
                print(f"   ⚠️ {symbol}: 获取到空数据")
        except Exception as e:
            print(f"   ❌ {symbol}: 获取失败 - {e}")
    
    print("=" * 50)
    
    if success_count == len(test_symbols):
        print("🎉 所有测试通过！yfinance库工作正常")
        return True
    elif success_count > 0:
        print(f"⚠️ 部分测试通过 ({success_count}/{len(test_symbols)})，可能存在API限制")
        return False
    else:
        print("❌ 所有测试失败，请检查网络连接或API限制")
        return False

def suggest_solutions():
    """提供解决方案建议"""
    print("\n💡 解决方案建议:")
    print("1. 使用模拟数据模式: python3 quick_analyzer.py --mock")
    print("2. 检查网络代理设置")
    print("3. 等待一段时间后重试（API可能有限制）")
    print("4. 使用VPN或更换网络环境")
    print("5. 联系网络管理员检查防火墙设置")

def main():
    """主函数"""
    print(f"📅 诊断时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if check_network():
        print("\n✅ 网络状态良好，可以尝试使用真实数据进行分析")
    else:
        print("\n❌ 网络连接存在问题，建议使用模拟数据模式")
        suggest_solutions()

if __name__ == "__main__":
    main()