# -*- coding: utf-8 -*-
"""DataCenterClient 参数与日期规范化测试（默认离线）。

运行:
    python tests/test_datacenter.py
    python -m pytest tests/test_datacenter.py -q
    TDXDATA_LIVE=1 python tests/test_datacenter.py    # 额外跑一次真实接口
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tdxdata.datacenter import (  # noqa: E402
    DataCenterClient,
    _compact_date,
    _dash_date,
    _month,
)
from tdxdata.lhb import _parse_result  # noqa: E402


class Dummy(DataCenterClient):
    def __init__(self):
        super().__init__()
        self.calls = []

    def _post(self, entry, params):
        self.calls.append((entry, list(params)))
        return {"ErrorCode": 0, "ResultSets": []}


def _params(method, *args):
    c = Dummy()
    getattr(c, method)(*args)
    return c.calls[-1]


def test_date_normalization():
    assert _compact_date("2026-12-03") == "20261203"
    assert _compact_date("20261203") == "20261203"
    assert _dash_date("20261203") == "2026-12-03"
    assert _dash_date("2026-12-03") == "2026-12-03"
    assert _month("2026-12") == "202612"
    assert _month("202612") == "202612"


def test_params():
    assert _params("lhb_list", 0, 0) == ("CWServ.tdxsj_lhbd_lhbzl", ["0", "0", "0"])
    assert _params("margin_stock", "2026-12-03") == (
        "CWServ.tdxsj_rzrq_gg", ["1", "1", "20261203", "040", "0", "1", "10"])
    assert _params("margin_market") == ("CWServ.tdxsj_rzrq_sc", [])
    assert _params("margin_industry") == ("CWServ.tdxsj_rzrq_hy", ["2", ""])
    assert _params("block_stock", "2026-12-03") == (
        "CWServ.tdxsj_dzjy_gg", ["0", "2026-12-03", "001", "0", "1", "10"])
    assert _params("block_market") == ("CWServ.tdxsj_dzjy_sc", [])
    assert _params("block_industry") == ("CWServ.tdxsj_dzjy_hy", ["1", ""])
    assert _params("holder_change", "2026-12") == (
        "CWServ.tdxsj_cgbd_zygdcgbd", ["0", "asc", "202612", "", "1", "1", "40"])
    assert _params("earnings_forecast", "2026-12-31") == (
        "CWServ.tdxsj_cbjd_yjyg", ["0", "2026-12-31", "", "1", "1", "40"])


def test_labels():
    data = {"ErrorCode": 0, "ResultSets": [
        {"Count": 1, "ColName": ["T003", "T007"], "Content": [[20261204, 1223700]]},
    ]}
    r = _parse_result(data, "x", [], [{"T003": "公告日期", "T007": "变动股数"}])
    assert r.labeled_rows[0]["公告日期"] == 20261204
    assert r.labeled_rows[0]["变动股数"] == 1223700
    assert "T003" in r.rows[0]


def test_live_optional():
    if os.getenv("TDXDATA_LIVE") != "1":
        return
    dc = DataCenterClient()
    assert len(dc.lhb_list(0, 0).rows) > 0
    assert len(dc.margin_market().rows) > 0


if __name__ == "__main__":
    test_date_normalization()
    print("   ✓ test_date_normalization")
    test_params()
    print("   ✓ test_params（9 个接口参数顺序）")
    test_labels()
    print("   ✓ test_labels（T00x -> 中文表头）")
    test_live_optional()
    print("   ✓ test_live_optional" if os.getenv("TDXDATA_LIVE") == "1" else "   · test_live_optional 跳过（TDXDATA_LIVE!=1）")
    print("   OK 全部通过")
