# 标普500股票分析器

一个用于分析标普500成分股的Python脚本，支持定时任务和手动触发。

## 功能特点

- 📊 **最新低的10支股票分析** - 分析距离52周低点最近的股票
- 📉 **历史创最新低股票分析** - 分析1年内创最新低的股票
- 💰 **高分红股票分析** - 分析分红比例最好的20支股票
- ⏰ **定时任务支持** - 每天凌晨3点自动运行分析
- 📁 **结果保存** - 自动保存分析结果到CSV和JSON文件
- 🔄 **手动触发** - 支持随时手动运行分析

## 快速开始

### 1. 安装依赖

```bash
# 方法1: 使用安装脚本（推荐）
python3 install.py

# 方法2: 手动安装
pip install -r requirements.txt
```

### 2. 运行分析

#### 快速分析（推荐用于测试）
```bash
python3 quick_analyzer.py
```

#### 完整分析（包含更多数据和功能）
```bash
python3 run_analysis.py --mode full
```

#### 定时任务模式
```bash
python3 run_analysis.py --mode schedule
```

### 3. 使用快捷脚本

安装后会自动创建以下快捷脚本：

```bash
./run_quick.sh      # 快速分析
./run_full.sh       # 完整分析
./run_schedule.sh   # 定时任务
```

## 文件说明

- `sp500_analyzer.py` - 完整版分析器，功能最全
- `quick_analyzer.py` - 简化版分析器，适合快速测试
- `run_analysis.py` - 统一的启动脚本
- `install.py` - 自动安装脚本
- `requirements.txt` - 依赖包列表
- `analysis_results/` - 分析结果保存目录

## 分析指标说明

### 1. 最新低的10支股票
- **指标**: 当前价格距离52周低点的百分比
- **意义**: 识别当前市场中最接近历史低点的股票
- **用途**: 寻找可能的抄底机会

### 2. 历史创最新低股票
- **指标**: 当前价格是否接近或创下近期新低
- **意义**: 识别处于下跌趋势的股票
- **用途**: 风险警示或逆向投资参考

### 3. 高分红股票
- **指标**: 股息收益率（分红率）
- **意义**: 识别分红回报较高的股票
- **用途**: 价值投资和收入投资参考

## 定时任务配置

系统默认在每天凌晨3点自动运行分析。如需修改时间，可编辑 `sp500_analyzer.py` 中的：

```python
# 修改这一行来调整定时时间
schedule.every().day.at("03:00").do(analyzer.run_analysis)
```

## 输出文件格式

分析结果会保存在 `analysis_results` 目录下：

- `lowest_stocks_YYYYMMDD_HHMMSS.csv` - 最新低股票列表
- `new_lows_YYYYMMDD_HHMMSS.csv` - 创最新低股票列表
- `dividend_stocks_YYYYMMDD_HHMMSS.csv` - 高分红股票列表
- `analysis_summary_YYYYMMDD_HHMMSS.json` - 完整分析摘要

## 技术架构

- **数据源**: Yahoo Finance API (yfinance)
- **数据处理**: Pandas, NumPy
- **网络请求**: Requests, BeautifulSoup
- **定时任务**: Schedule
- **日志记录**: Python logging

## 注意事项

1. **网络要求**: 需要稳定的网络连接来获取股票数据
2. **数据延迟**: Yahoo Finance数据可能有15分钟延迟
3. **API限制**: 避免过于频繁的请求，已内置请求间隔
4. **市场时间**: 分析结果受美股交易时间影响

## 故障排除

### 常见问题

**Q: 获取股票数据失败**
A: 检查网络连接，或等待一段时间后重试

**Q: 定时任务不运行**
A: 确保脚本在后台持续运行，可使用nohup或screen

**Q: 依赖包安装失败**
A: 尝试使用pip3或更新pip版本

### 日志查看

分析过程中的日志会保存在 `stock_analysis.log` 文件中。

## 许可证

本项目仅供学习和研究使用。

## 更新日志

- v1.0.0 (2024-03-14): 初始版本发布
  - 基础分析功能
  - 定时任务支持
  - 结果保存功能