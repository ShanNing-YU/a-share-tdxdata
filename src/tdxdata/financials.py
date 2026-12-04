# -*- coding: utf-8 -*-
"""通达信 F10 三大报表客户端（page3 7615 TQLEX，免客户端、免 key）。

入口 ``CWServ.tdxf10_gg_cwfx``；返回 ``LhbResult``，数据在 ``tables[0]``，
``tables[1]`` 是 ``nhytype`` 模板元数据。字段中文名见 ``financial_labels.py``。
"""
from __future__ import annotations

from typing import Any

from .financial_labels import (
    BALANCE_SHEET_LABELS,
    CASHFLOW_STATEMENT_LABELS,
    INCOME_STATEMENT_LABELS,
)
from .lhb import LhbClient, LhbResult, _code6

F10_REPORT_URL = "http://page3.tdx.com.cn:7615/TQLEX"
ENTRY_F10_REPORT = "CWServ.tdxf10_gg_cwfx"


def _label_map(report_type: str, nhytype: Any) -> dict[str, str]:
    maps = {
        "zcfzb": BALANCE_SHEET_LABELS,
        "lyb": INCOME_STATEMENT_LABELS,
        "xjllb": CASHFLOW_STATEMENT_LABELS,
    }.get(report_type, {})
    try:
        return dict(maps.get(int(nhytype or 0), {}))
    except (TypeError, ValueError):
        return {}


class FinancialClient(LhbClient):
    """通达信 F10 三大报表客户端。"""

    def __init__(self, base_url: str = F10_REPORT_URL, timeout: float = 20.0):
        super().__init__(base_url=base_url, timeout=timeout)

    def _report(self, code: Any, report_type: str) -> LhbResult:
        result = self.call(ENTRY_F10_REPORT, [_code6(code), report_type, ""])
        nhytype = 0
        if len(result.tables) > 1 and result.tables[1].rows:
            nhytype = result.tables[1].rows[0].get("nhytype", 0)
        if result.tables:
            result.tables[0].labels = _label_map(report_type, nhytype)
        return result

    def balance_sheet(self, code: Any) -> LhbResult:
        """资产负债表；数据在 ``tables[0].rows``，``labeled_rows`` 为中文表头。"""
        return self._report(code, "zcfzb")

    def income_statement(self, code: Any, single_quarter: bool = False) -> LhbResult:
        """利润表；single_quarter 在 F10 报表端点不改变参数，保留兼容签名。"""
        return self._report(code, "lyb")

    def cashflow_statement(self, code: Any, single_quarter: bool = False) -> LhbResult:
        """现金流量表；single_quarter 在 F10 报表端点不改变参数，保留兼容签名。"""
        return self._report(code, "xjllb")


__all__ = [
    "F10_REPORT_URL",
    "ENTRY_F10_REPORT",
    "FinancialClient",
]
