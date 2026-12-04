# -*- coding: utf-8 -*-
"""通达信数据中心 7615 TQLEX 客户端（龙虎榜/两融/大宗/增减持/业绩预告）。

数据页走 ``page3.tdx.com.cn:7615``；与 F10 的 ``tdxf10_*`` 和 7709 行情协议不是同一条链路。
HTTP 明文 JSON，免客户端、免 key。

用法::

    from tdxdata import DataCenterClient

    dc = DataCenterClient()

    # 龙虎榜列表
    dc.lhb_list(category=0, page=0)
    dc.lhb_list(category=1, page=1)

    # 融资融券
    dc.margin_stock("2026-12-03", page=1, size=10)
    dc.margin_market()
    dc.margin_industry()

    # 大宗交易
    dc.block_stock("2026-12-03", page=1, size=10)
    dc.block_market()
    dc.block_industry()

    # 增持减持 / 业绩预告
    dc.holder_change("2026-12")
    dc.earnings_forecast("2026-12-31")
"""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

from .field_maps import (
    BLOCK_STOCK,
    EARNINGS_FORECAST,
    HOLDER_CHANGE,
    LHB_LIST_MAPS,
    LHB_STOCK_LIST,
    MARGIN_STOCK,
)
from .lhb import LhbClient, LhbResult

PAGE3_URL = "http://page3.tdx.com.cn:7615/TQLEX"

ENTRY_LHB_LIST = "CWServ.tdxsj_lhbd_lhbzl"
ENTRY_MARGIN_STOCK = "CWServ.tdxsj_rzrq_gg"
ENTRY_MARGIN_MARKET = "CWServ.tdxsj_rzrq_sc"
ENTRY_MARGIN_INDUSTRY = "CWServ.tdxsj_rzrq_hy"
ENTRY_BLOCK_STOCK = "CWServ.tdxsj_dzjy_gg"
ENTRY_BLOCK_MARKET = "CWServ.tdxsj_dzjy_sc"
ENTRY_BLOCK_INDUSTRY = "CWServ.tdxsj_dzjy_hy"
ENTRY_HOLDER_CHANGE = "CWServ.tdxsj_cgbd_zygdcgbd"
ENTRY_EARNINGS_FORECAST = "CWServ.tdxsj_cbjd_yjyg"


def _compact_date(value: Any) -> str:
    """YYYY-MM-DD / YYYYMMDD -> YYYYMMDD。"""
    s = str(value).strip().replace("-", "")
    if len(s) < 8 or not s[:8].isdigit():
        raise ValueError(f"不是有效日期: {value!r}")
    return s[:8]


def _dash_date(value: Any) -> str:
    """YYYYMMDD / YYYY-MM-DD -> YYYY-MM-DD。"""
    s = str(value).strip().replace("-", "")
    if len(s) < 8 or not s[:8].isdigit():
        raise ValueError(f"不是有效日期: {value!r}")
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}"


def _month(value: Any) -> str:
    """YYYY-MM / YYYYMM -> YYYYMM。"""
    s = str(value).strip().replace("-", "")
    if len(s) < 6 or not s[:6].isdigit():
        raise ValueError(f"不是有效月份: {value!r}")
    return s[:6]


class DataCenterClient(LhbClient):
    """通达信数据页 TQLEX 客户端。

    返回 ``LhbResult``（多张结果表）；``.rows`` 是第一张表。
    各接口的参数顺序来自抓包实测，字段名见返回表的 ``columns``。
    """

    def __init__(self, base_url: str = PAGE3_URL, timeout: float = 20.0):
        super().__init__(base_url=base_url, timeout=timeout)

    # ---- 龙虎榜列表 ----
    def lhb_list(self, category: int = 0, page: int = 0, date: Any = "0") -> LhbResult:
        """龙虎榜列表。

        category：0 当日列表 / 1 营业部活跃度 / 2 机构席位 / 3 个股活跃度。
        category=0 时 page 是页码，date 可传 YYYY-MM-DD 或 YYYYMMDD（服务端实测忽略日期，仍返回最新列表）。
        category=1/2/3 时 page 是周期：1/3/6/12 个月。
        """
        if int(category) == 0:
            d = "0" if str(date) in ("0", "", "None") else _compact_date(date)
            return self.call(ENTRY_LHB_LIST, ["0", d, str(page)],
                             [LHB_STOCK_LIST])
        return self.call(ENTRY_LHB_LIST, [str(category), "0", str(page)],
                         [LHB_LIST_MAPS.get(int(category), {})])

    # ---- 融资融券 ----
    def margin_stock(self, trade_date: Any, sort: str = "040", page: int = 1, size: int = 10) -> LhbResult:
        """个股融资融券明细；sort 为服务端排序参数（抓包为 040）。"""
        params = ["1", "1", _compact_date(trade_date), str(sort), "0", str(page), str(size)]
        return self.call(ENTRY_MARGIN_STOCK, params, [MARGIN_STOCK])

    def margin_market(self) -> LhbResult:
        """融资融券市场汇总。"""
        return self.call(ENTRY_MARGIN_MARKET, [])

    def margin_industry(self, category: int = 2) -> LhbResult:
        """融资融券行业汇总。"""
        return self.call(ENTRY_MARGIN_INDUSTRY, [str(category), ""])

    # ---- 大宗交易 ----
    def block_stock(self, trade_date: Any, market: str = "001", page: int = 1, size: int = 10) -> LhbResult:
        """大宗交易个股明细；market 为服务端市场参数（抓包为 001）。"""
        params = ["0", _dash_date(trade_date), str(market), "0", "1", str(size)]
        return self.call(ENTRY_BLOCK_STOCK, params, [BLOCK_STOCK])

    def block_market(self) -> LhbResult:
        """大宗交易市场月度汇总。"""
        return self.call(ENTRY_BLOCK_MARKET, [])

    def block_industry(self, category: int = 1) -> LhbResult:
        """大宗交易行业汇总。"""
        return self.call(ENTRY_BLOCK_INDUSTRY, [str(category), ""])

    # ---- 增持减持 ----
    def holder_change(self, month: Any = None, page: int = 1, size: int = 40) -> LhbResult:
        """重要股东增持减持；month 默认本月，格式 YYYY-MM 或 YYYYMM。"""
        m = _month(month) if month else datetime.now().strftime("%Y%m")
        return self.call(ENTRY_HOLDER_CHANGE, ["0", "asc", m, "", "1", str(page), str(size)],
                         [HOLDER_CHANGE, {}, {}])

    # ---- 业绩预告 ----
    def earnings_forecast(self, report_date: Any = None, page: int = 1, size: int = 40) -> LhbResult:
        """业绩预告；report_date 默认今年 12-31，格式 YYYY-MM-DD / YYYYMMDD。"""
        d = _dash_date(report_date) if report_date else f"{date.today().year}-12-31"
        return self.call(ENTRY_EARNINGS_FORECAST, ["0", d, "", "1", str(page), str(size)],
                         [EARNINGS_FORECAST, {}, {}])


__all__ = [
    "PAGE3_URL",
    "ENTRY_LHB_LIST",
    "ENTRY_MARGIN_STOCK",
    "ENTRY_MARGIN_MARKET",
    "ENTRY_MARGIN_INDUSTRY",
    "ENTRY_BLOCK_STOCK",
    "ENTRY_BLOCK_MARKET",
    "ENTRY_BLOCK_INDUSTRY",
    "ENTRY_HOLDER_CHANGE",
    "ENTRY_EARNINGS_FORECAST",
    "DataCenterClient",
]
