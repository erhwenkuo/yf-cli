# yf CLI

一個以 [yfinance](https://github.com/ranaroussi/yfinance) 和 [Click](https://click.palletsprojects.com/) 為基礎的 Yahoo! Finance 命令列介面工具。

## 概覽

`yf` 讓您直接在終端機取得即時股價報價、歷史價格、財務報表、分析師評等、選擇權鏈、市場篩選器等豐富的金融資料。

## 系統需求

- Python 3.13+
- [uv](https://github.com/astral-sh/uv)（建議使用的套件管理工具）

## 安裝

```bash
git clone <repo-url>
cd yf_cli

uv venv
source .venv/bin/activate
uv pip install -e .
```

確認安裝成功：

```bash
yf --version
yf --help
```

## Shell 自動補全

```bash
# bash — 加入 ~/.bashrc
eval "$(_YF_COMPLETE=bash_source yf)"

# zsh — 加入 ~/.zshrc
eval "$(_YF_COMPLETE=zsh_source yf)"

# fish — 加入 ~/.config/fish/completions/yf.fish
_YF_COMPLETE=fish_source yf | source
```

或執行 `yf completion` 查看所有 Shell 的設定說明。

## 指令列表

### `yf quote` — 即時報價

```bash
yf quote AAPL
yf quote AAPL MSFT GOOGL TSLA NVDA
yf quote AAPL --output json
```

### `yf history` — 歷史 OHLCV 價格

```bash
yf history AAPL                                          # 預設：近一個月，每日資料
yf history AAPL --period 6mo --interval 1wk
yf history AAPL --start 2024-01-01 --end 2024-12-31
yf history AAPL --period 1y --output csv > aapl.csv

# 可用期間：  1d 5d 1mo 3mo 6mo 1y 2y 5y 10y ytd max
# 可用間隔：  1m 2m 5m 15m 30m 60m 90m 1h 1d 5d 1wk 1mo 3mo
```

### `yf info` — 公司概況

```bash
yf info AAPL
yf info TSLA --output json
```

### `yf financials` — 財務報表

```bash
yf financials AAPL                                       # 預設：年度損益表
yf financials AAPL --type balance --freq quarterly
yf financials AAPL --type cashflow --freq ttm --output json

# --type：  income（損益表，預設）| balance（資產負債表）| cashflow（現金流量表）
# --freq：  annual（年度，預設）| quarterly（季度）| ttm（近十二個月）
```

### `yf dividends` / `yf splits` / `yf actions`

```bash
yf dividends KO                  # 股息歷史
yf splits AAPL                   # 股票分割歷史
yf actions AAPL --output csv     # 股息與分割合併
```

### `yf analyst` — 分析師資料

```bash
yf analyst AAPL                                          # 目標價格（預設）
yf analyst AAPL --type recommendations
yf analyst AAPL --type upgrades
yf analyst AAPL --type estimates --output json

# --type：targets（目標價，預設）| recommendations（評等摘要）| upgrades（調升/調降）| estimates（EPS 預估）
```

### `yf holders` — 持股資料

```bash
yf holders AAPL                                          # 主要股東（預設）
yf holders MSFT --type institutional
yf holders TSLA --type insider --output csv

# --type：major（主要股東，預設）| institutional（機構投資人）| mutualfund（共同基金）| insider（內部人交易）
```

### `yf calendar` — 財報行事曆

```bash
yf calendar AAPL
yf calendar MSFT --output json
```

### `yf options` — 選擇權鏈

```bash
yf options AAPL                                          # 列出可用到期日
yf options AAPL --expiry 2026-06-18                      # 看漲 + 看跌（預設）
yf options AAPL --expiry 2026-06-18 --type calls
yf options AAPL --expiry 2026-06-18 --output csv

# --type：both（預設）| calls（看漲選擇權）| puts（看跌選擇權）
# 價內（ITM）選項以綠色醒目顯示
```

### `yf search` — 搜尋股票與新聞

```bash
yf search "electric vehicles"
yf search AAPL --type news --limit 5
yf search "semiconductor" --type quotes --output json

# --type：both（預設）| quotes（股票代號）| news（新聞）
```

### `yf screen` — 市場篩選器

```bash
yf screen --list                                         # 顯示所有預設篩選條件
yf screen --preset day-gainers
yf screen --preset most-active --limit 10
yf screen --preset undervalued-growth --output json
```

可用預設篩選：`day-gainers`（當日漲幅最大）`day-losers`（當日跌幅最大）`most-active`（成交最活躍）`most-shorted`（放空最多）
`aggressive-small-caps`（積極型小型股）`small-cap-gainers`（小型股漲幅）`growth-tech`（成長型科技股）`undervalued-growth`（低估成長股）
`undervalued-large-caps`（低估大型股）`conservative-foreign-funds`（保守型海外基金）`high-yield-bond`（高收益債券）
`portfolio-anchors`（核心持倉）`solid-large-growth-funds`（穩健大型成長基金）`solid-midcap-growth-funds`（穩健中型成長基金）
`top-mutual-funds`（頂尖共同基金）`top-etfs-us`（美國頂尖 ETF）`top-performing-etfs`（績效最佳 ETF）`technology-etfs`（科技 ETF）`bond-etfs`（債券 ETF）

### `yf market` — 市場概況與類股資料

```bash
yf market                                                # 美國市場狀態
yf market --list                                         # 列出可用類股
yf market --sector technology
yf market --sector energy --top etfs
yf market --sector healthcare --output json

# --top：companies（頂尖公司，預設）| etfs（ETF）| mutual-funds（共同基金）
```

可用類股：`basic-materials`（基礎材料）`communication-services`（通訊服務）`consumer-cyclical`（非必需消費品）
`consumer-defensive`（必需消費品）`energy`（能源）`financial-services`（金融服務）`healthcare`（醫療保健）`industrials`（工業）
`real-estate`（房地產）`technology`（科技）`utilities`（公用事業）

### `yf news` — 最新新聞

```bash
yf news AAPL
yf news NVDA --limit 5
yf news TSLA --verbose                                   # 顯示完整摘要與連結
yf news MSFT --output json
```

### `yf completion` — Shell 自動補全設定

```bash
yf completion          # 顯示所有 Shell 的設定說明
yf completion bash
yf completion zsh
yf completion fish
```

## 全域選項

```
--no-color    停用 Rich 彩色輸出
--version     顯示版本資訊並結束
--help        顯示任何指令的說明
```

## 實用範例

```bash
# 早晨市場快速檢視
yf quote AAPL MSFT GOOGL AMZN NVDA
yf screen --preset day-gainers --limit 10

# 深入研究個股
yf info NVDA
yf financials NVDA --type income --freq quarterly
yf analyst NVDA --type recommendations
yf holders NVDA --type institutional

# 選擇權操作
yf options SPY
yf options SPY --expiry 2026-06-18 --type calls

# 匯出資料供試算表或分析使用
yf history AAPL --period 5y --output csv > aapl_5y.csv
yf financials AAPL --type balance --output json > aapl_balance.json
yf holders MSFT --type institutional --output csv > msft_holders.csv
```

## 開發

```bash
source .venv/bin/activate

make install       # 安裝含開發依賴的套件
make lint          # 執行 ruff 程式碼檢查
make test          # 執行 pytest 測試
make test-cov      # 執行 pytest 並產生覆蓋率報告

# 端對端 Smoke 測試（呼叫真實 Yahoo Finance API）
bash scripts/smoke_test.sh
```

## 授權條款

MIT
