# 从 pytdx 迁移到 tdxdata

> 适用范围：`pytdx` / `mootdx` / `xmtdx` 旧协议在 2026-09-10 之后被通达信服务器拒绝的场景。
> 本文只做接口对照，不评价第三方项目。

## 1. 核心差异

| 项目 | pytdx 旧协议 | tdxdata 2026-09 协议 |
|---|---|---|
| 连接 | `TdxHq_API` + `connect(ip, port)` | `TdxClient` + `connect()`，默认主站池 |
| 协议标识 | 旧版本号 | `18 7b 00 01` 新版本标识 |
| 压缩 | 旧 zlib 流 | 新 zlib 流式压缩 |
| 身份 | 部分接口要 `0c01` | `0c02/0c03` 打底，不需要 `0c01` |
| 批量 | `get_security_quotes` | `quotes()` / `Pool().snap_all()` |
| 依赖 | 第三方依赖 | 纯标准库，零依赖 |
| 客户端 | 通常要通达信客户端 | 不需要 |

## 2. 接口对照

### 行情快照

```python
# pytdx
from pytdx.hq import TdxHq_API

api = TdxHq_API()
api.connect("101.35.121.35", 7709)
rows = api.get_security_quotes([(0, "000001")])
api.disconnect()
```

```python
# tdxdata
from tdxdata import TdxClient

c = TdxClient()          # 默认 101.35.121.35
c.connect()
row = c.snap("000001")   # 单只：最新价 + 当日分时
rows = c.quotes([(0, "000001")])  # 盘口：五档/现价/昨收/高低/量/额
c.close()
```

### 历史 K 线

```python
# pytdx
bars = api.get_security_bars(9, 0, "000001", 0, 100)
```

```python
# tdxdata
bars = c.bars(9, "000001", 0, 100)
# 9=日线 8=1min 0=5min 6=周 7=月
```

`tdxdata` 的 `market` 可自动推断；显式指定时：

```python
c.bars(9, "000001", 0, 100, market=1)   # 上证指数
c.bars(9, "688981", 0, 100, market=1)   # 科创板
```

### 财务快照

```python
# pytdx
fin = api.get_finance_info(0, "000001")
```

```python
# tdxdata
fin = c.finance("000001")
# 流通/总股本/净利润/每股净资产
```

### 除权除息

```python
# pytdx
xdxr = api.get_xdxr_info(0, "000001")
```

```python
# tdxdata
xdxr = c.xdxr("000001")
```

复权价：

```python
qfq = c.bars_adjusted("000001", count=100, adjust="qfq")
hfq = c.bars_adjusted("000001", count=100, adjust="hfq")
```

复权为仿射口径（复权价 = A × 原始价 + B），与通达信桌面端对齐；成交量 / 成交额不复权。

### 全市场并发

```python
from tdxdata.pool2 import Pool

p = Pool()
rows = p.snap_all(["000001", "600519", "688981"])
```

## 3. 新增数据（pytdx 没有）

这些走 7615 TQLEX HTTP，不需要通达信客户端，也不需要 API key：

```python
from tdxdata import LhbClient, DataCenterClient, FinancialClient

# 龙虎榜
lhb = LhbClient()
r = lhb.stock_detail("000059", "2026-10-23", "2026-10-23")
print(r.rows[0]["yyb"], r.tables[1].rows[0]["sbmc"])

# 数据页
dc = DataCenterClient()
dc.lhb_list(0, 0)
dc.margin_stock("2026-12-03")
dc.block_stock("2026-12-03")
dc.holder_change("2026-12")
dc.earnings_forecast("2026-12-31")

# 三大报表
f = FinancialClient()
bs = f.balance_sheet("000059")
print(bs.labeled_rows[0]["货币资金"], bs.labeled_rows[0]["资产总计"])
```

字段中文名：`labeled_rows`；原始列：`rows`。

## 4. 代码/日期兼容

- 代码：`000059`、`000059.SZ`、`59` 都可以。
- 日期：`YYYY-MM-DD` 或 `YYYYMMDD`。
- 月份：`YYYY-MM`。
- 报告期：`YYYY-MM-DD`。

## 5. 已知限制

- 龙虎榜列表的 `date` 参数被服务端忽略，只返回最新列表；个股明细支持日期区间。
- 三大报表一次返回约 113/115/103 期，更长历史未验证。
- 7615 TQLEX 是网页数据接口，不是官方文档 API；频率要低，串行请求。
- 本项目不是通达信官方产品。

## 6. 迁移步骤

1. `pip install -U tdxdata`
2. 把 `TdxHq_API` 换成 `TdxClient`
3. 把 `get_security_quotes` / `get_security_bars` / `get_finance_info` / `get_xdxr_info` 换成 `quotes` / `bars` / `finance` / `xdxr`
4. 需要复权时加 `bars_adjusted`
5. 需要龙虎榜/两融/大宗/增减持/财报时加 `LhbClient` / `DataCenterClient` / `FinancialClient`
6. 日期/代码格式按第 4 节统一

## 7. 参考

- 协议细节：`docs/protocol.md`
- 更新记录：`CHANGELOG.md`
- PyPI：<https://pypi.org/project/tdxdata/>
