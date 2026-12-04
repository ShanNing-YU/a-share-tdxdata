# -*- coding: utf-8 -*-
"""FinancialClient 参数测试（默认离线；TDXDATA_LIVE=1 跑真实接口）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tdxdata.financials import FinancialClient  # noqa: E402


class Dummy(FinancialClient):
    def __init__(self):
        super().__init__()
        self.calls = []

    def _post(self, entry, params):
        self.calls.append((entry, list(params)))
        return {"ErrorCode": 0, "ResultSets": []}


def _params(method, *args, **kwargs):
    c = Dummy()
    getattr(c, method)(*args, **kwargs)
    return c.calls[-1]


def test_params():
    assert _params("balance_sheet", "000059") == (
        "CWServ.tdxf10_gg_cwfx", ["000059", "zcfzb", ""])
    assert _params("income_statement", "000059") == (
        "CWServ.tdxf10_gg_cwfx", ["000059", "lyb", ""])
    assert _params("income_statement", "000059", single_quarter=True) == (
        "CWServ.tdxf10_gg_cwfx", ["000059", "lyb", ""])
    assert _params("cashflow_statement", "000059") == (
        "CWServ.tdxf10_gg_cwfx", ["000059", "xjllb", ""])
    assert _params("cashflow_statement", "000059", single_quarter=True) == (
        "CWServ.tdxf10_gg_cwfx", ["000059", "xjllb", ""])


def test_live_optional():
    if os.getenv("TDXDATA_LIVE") != "1":
        return
    f = FinancialClient()
    bs = f.balance_sheet("000059")
    row = bs.labeled_rows[0]
    assert abs(row["资产总计"] - row["负债合计"] - row["所有者权益合计"]) < 1

    inc = f.income_statement("000059")
    row = inc.labeled_rows[0]
    assert abs(row["净利润"] - row["归属于母公司股东的净利润"] - row["少数股东损益"]) < 1

    cf = f.cashflow_statement("000059")
    row = cf.labeled_rows[0]
    assert abs(row["现金及现金等价物净增加额"]
               - row["经营活动产生的现金流量净额"]
               - row["投资活动产生的现金流量净额"]
               - row["筹资活动产生的现金流量净额"]) < 1


if __name__ == "__main__":
    test_params()
    print("   ✓ test_params（三大报表参数）")
    test_live_optional()
    print("   ✓ test_live_optional" if os.getenv("TDXDATA_LIVE") == "1" else "   · test_live_optional 跳过（TDXDATA_LIVE!=1）")
    print("   OK 全部通过")
