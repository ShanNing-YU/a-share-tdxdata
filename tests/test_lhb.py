# -*- coding: utf-8 -*-
"""LhbClient 解析测试（默认离线；本地 fixture 来自 2026-12-04 实测响应）。

运行:
    python tests/test_lhb.py
    python -m pytest tests/test_lhb.py -q
    TDXDATA_LIVE=1 python tests/test_lhb.py    # 额外跑一次真实接口
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tdxdata.lhb import (  # noqa: E402
    LHB_ENTRY,
    LhbClient,
    TdxLhbError,
    _code6,
    _date_arg,
    _parse_result,
)

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "lhb_000059_20261023.json"


def _fixture_data():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_parse_fixture():
    data = _fixture_data()
    result = _parse_result(data, LHB_ENTRY, ["yybxq", "2026-10-23", "2026-10-23", "000059", "", 0, 20])
    assert len(result.tables) == 2
    assert result.tables[0].count == 10
    assert len(result.rows) == 10
    assert result.rows[0]["gpdm"] == "000059"
    assert result.rows[0]["mrje"] == 14049419
    assert result.rows[0]["yyb"].startswith("国泰海通证券")
    assert result.tables[1].rows[0]["sbmc"] == "跌幅偏离值达7%的证券"
    assert result.tables[1].rows[0]["zdf"] == "-10.02"


def test_code_and_date_normalization():
    assert _code6(59) == "000059"
    assert _code6("000059.SZ") == "000059"
    assert _date_arg("20261023") == "2026-10-23"
    assert _date_arg("2026-10-23") == "2026-10-23"
    assert _date_arg("0") == "0"


def test_client_params():
    client = LhbClient()
    client._post = lambda entry, params: _fixture_data()
    result = client.stock_detail("000059.SZ", "20261023", "2026-10-24")
    assert result.entry == LHB_ENTRY
    assert result.params == ["yybxq", "2026-10-23", "2026-10-24", "000059", "", 0, 2000]
    assert result.tables[0].count == 10


def test_error_response():
    try:
        _parse_result({"ErrorCode": -1002, "ErrorInfo": "请求参数错误"}, LHB_ENTRY, [])
    except TdxLhbError as exc:
        assert "-1002" in str(exc)
    else:
        raise AssertionError("ErrorCode 非 0 时应抛 TdxLhbError")


def test_live_optional():
    if os.getenv("TDXDATA_LIVE") != "1":
        return
    result = LhbClient().stock_detail("000059", "2026-10-23", "2026-10-23")
    assert result.rows, "真实接口应返回营业部明细"
    assert result.rows[0]["gpdm"] == "000059"


if __name__ == "__main__":
    test_code_and_date_normalization()
    print("   ✓ test_code_and_date_normalization")
    test_parse_fixture()
    print("   ✓ test_parse_fixture（2 表 / 10 营业部 / 1 摘要）")
    test_client_params()
    print("   ✓ test_client_params（代码/日期规范化 + 参数顺序）")
    test_error_response()
    print("   ✓ test_error_response")
    test_live_optional()
    print("   ✓ test_live_optional" if os.getenv("TDXDATA_LIVE") == "1" else "   · test_live_optional 跳过（TDXDATA_LIVE!=1）")
    print("   OK 全部通过")
