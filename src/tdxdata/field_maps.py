# -*- coding: utf-8 -*-
"""通达信数据中心字段语义映射。

来源：数据页 HTML 表头（`tdxsj_lhbd.html` / `tdxsj_rzrq_rzrq.html` /
`tdxsj_dzjy_dzjy.html` / `tdxsj_cgbd_cgbd.html` / `tdxsj_cbjd_cbjd.html`）。
只映射表头能明确对应的字段；不确定的 `T00x` 保留原列名，不猜。
"""

# 龙虎榜：个股活跃度（tdxsj_lhbd_lhbzl, category=3）
LHB_STOCK_ACTIVITY = {
    "code": "证券代码",
    "name": "证券简称",
    "T001": "最近上榜日",
    "cje": "龙虎榜成交额(万)",
    "cnt": "上榜次数",
    "T012": "买入额(万)",
    "T015": "卖出额(万)",
    "jmr": "净买入额(万)",
}

# 龙虎榜：营业部活跃度（category=1）
LHB_SEAT_ACTIVITY = {
    "T002": "营业部名称",
    "T005": "龙虎榜成交额(万)",
    "T009": "上榜次数",
    "T007": "买入次数",
    "T003": "买入额(万)",
    "T008": "卖出次数",
    "T004": "卖出额(万)",
    "T006": "净买入额(万)",
}

# 龙虎榜：机构席位追踪（category=2）
LHB_INSTITUTION = {
    "code": "证券代码",
    "name": "证券简称",
    "T005": "龙虎榜成交额(万)",
    "T006": "上榜次数",
    "T008": "买入次数",
    "T007": "买入额(万)",
    "T010": "卖出次数",
    "T009": "卖出额(万)",
    "T011": "净买入额(万)",
    "hy": "相关行业",
}

# 龙虎榜：当日列表（category=0）
LHB_STOCK_LIST = {
    "code": "证券代码",
    "name": "证券简称",
    "sc": "市场",
    "T007": "涨跌幅(%)",
    "ClosePrice": "收盘价",
    "scname": "板块",
}

# 融资融券：个股（tdxsj_rzrq_gg）
MARGIN_STOCK = {
    "sc": "市场",
    "code": "证券代码",
    "name": "证券简称",
    "ye": "融资余额",
    "rzltzb": "融资余额占流通市值(%)",
    "rqltzb": "融券余额占流通市值(%)",
    "mre": "融资买入额",
    "che": "融资偿还额",
    "rzjmr": "融资净买入",
    "rqye": "融券余额",
    "yl": "融券余量",
    "mcl": "融券卖出量",
    "chl": "融券偿还量",
    "rqjmc": "融券净卖出",
    "ts": "融资融券差值",
}

# 大宗交易：个股（tdxsj_dzjy_gg）
BLOCK_STOCK = {
    "code": "证券代码",
    "name": "证券简称",
    "T004": "成交价",
    "ClosePrice": "收盘价",
    "yjl": "溢折价率(%)",
    "T005": "成交额(万)",
    "T006": "成交量(万)",
    "T007": "买入营业部",
    "T008": "卖出营业部",
    "sc": "市场",
}

# 增持减持：重要股东（tdxsj_cgbd_zygdcgbd）
HOLDER_CHANGE = {
    "T003": "公告日期",
    "T004": "变动截止日期",
    "T013": "变动起始日期",
    "T007": "变动股数",
    "T006": "成交均价",
    "T008": "变动后持股",
    "T005": "变动人",
    "T009": "变动原因",
    "code": "证券代码",
    "name": "证券简称",
    "sc": "市场",
}

# 业绩预告（tdxsj_cbjd_yjyg）
EARNINGS_FORECAST = {
    "sc": "市场",
    "code": "证券代码",
    "name": "证券简称",
    "T003": "报告期",
    "T009": "预告类型",
    "T005": "预告内容",
    "T002": "预告日期",
}

# LHB category -> 第一张表映射
LHB_LIST_MAPS = {
    0: LHB_STOCK_LIST,
    1: LHB_SEAT_ACTIVITY,
    2: LHB_INSTITUTION,
    3: LHB_STOCK_ACTIVITY,
}

__all__ = [
    "LHB_STOCK_ACTIVITY",
    "LHB_SEAT_ACTIVITY",
    "LHB_INSTITUTION",
    "LHB_STOCK_LIST",
    "LHB_LIST_MAPS",
    "MARGIN_STOCK",
    "BLOCK_STOCK",
    "HOLDER_CHANGE",
    "EARNINGS_FORECAST",
]
