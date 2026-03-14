#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
标普500分析器安装脚本
自动安装依赖和环境配置
"""

import subprocess
import sys
import os

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 7):
        print("❌ 需要Python 3.7或更高版本")
        sys.exit(1)
    print(f"✅ Python版本检查通过: {sys.version}")


def install_requirements():
    """安装依赖包"""
    print("📦 正在安装依赖包...")
    
    try:
        # 使用pip安装requirements.txt中的包
        result = subprocess.run([
            sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ 依赖包安装成功")
        else:
            print("❌ 依赖包安装失败:")
            print(result.stderr)
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ 安装过程中出现错误: {e}")
        sys.exit(1)


def test_installation():
    """测试安装是否成功"""
    print("🧪 测试安装...")
    
    test_modules = ['yfinance', 'pandas', 'numpy', 'requests', 'schedule']
    
    for module in test_modules:
        try:
            __import__(module)
            print(f"✅ {module} 模块导入成功")
        except ImportError as e:
            print(f"❌ {module} 模块导入失败: {e}")
            sys.exit(1)
    
    print("✅ 所有测试通过!")


def create_shortcuts():
    """创建快捷方式"""
    print("🔗 创建运行快捷方式...")
    
    # 在Linux下创建可执行脚本
    scripts = [
        ('run_quick.sh', '#!/bin/bash\npython3 quick_analyzer.py'),
        ('run_full.sh', '#!/bin/bash\npython3 sp500_analyzer.py'),
        ('run_schedule.sh', '#!/bin/bash\npython3 run_analysis.py --mode schedule')
    ]
    
    for filename, content in scripts:
        try:
            with open(filename, 'w') as f:
                f.write(content)
            # 设置执行权限
            os.chmod(filename, 0o755)
            print(f"✅ 创建 {filename}")
        except Exception as e:
            print(f"⚠️ 创建 {filename} 失败: {e}")


def main():
    """主安装函数"""
    print("=" * 60)
    print("标普500股票分析器 - 安装程序")
    print("=" * 60)
    
    # 检查当前目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"安装目录: {current_dir}")
    
    # 执行安装步骤
    check_python_version()
    install_requirements()
    test_installation()
    create_shortcuts()
    
    print("\n" + "=" * 60)
    print("✅ 安装完成!")
    print("\n使用方法:")
    print("1. 快速分析: python3 quick_analyzer.py 或 ./run_quick.sh")
    print("2. 完整分析: python3 sp500_analyzer.py 或 ./run_full.sh")
    print("3. 定时任务: python3 run_analysis.py --mode schedule 或 ./run_schedule.sh")
    print("4. 查看帮助: python3 run_analysis.py --help")
    print("=" * 60)


if __name__ == "__main__":
    main()