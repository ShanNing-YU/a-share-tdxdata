# -*- coding: utf-8 -*-
"""通达信 7615 TQLEX 龙虎榜客户端（HTTP，免客户端、免 key）。

数据来自通达信数据中心（ICFQS）的明文 TQLEX 网关，不走 7709 行情协议。
已实测接口：``CWServ.cfg_fx_yzlhb``。

用法::

    from tdxdata import LhbClient

    lhb = LhbClient()
    r = lhb.stock_detail("000059", "2026-10-23", "2026-10-23")
    for row in r.rows:                       # 营业部明细
        print(row["yyb"], row["mrje"], row["mcje"])
    print(r.tables[1].rows[0]["sbmc"])       # 上榜原因

    lhb.yyb_detail("国泰海通证券...", "2026-10-01", "2026-10-23")
    lhb.yz_detail("游资代码", "2026-10-01", "2026-10-23")
    lhb.daily_list("2026-10-23")
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any

ICFQS_HOT_URL = "http://hot.icfqs.com:7615/TQLEX"
LHB_ENTRY = "CWServ.cfg_fx_yzlhb"


class TdxLhbError(RuntimeError):
    """TQLEX 返回错误或响应不可解析。"""


@dataclass
class TqlexTable:
    """TQLEX 的一张结果表；rows 已按 ColName 转成 dict。"""

    count: int
    columns: list[str]
    rows: list[dict[str, Any]] = field(default_factory=list)
    labels: dict[str, str] = field(default_factory=dict)

    @property
    def labeled_rows(self) -> list[dict[str, Any]]:
        """按 labels 把原始 T00x/N00x 列名换成中文表头；未映射列保留原名。"""
        return [{self.labels.get(k, k): v for k, v in row.items()} for row in self.rows]


@dataclass
class LhbResult:
    """一次龙虎榜查询的多张结果表。

    ``rows`` 是第一张表（个股查询时=营业部明细），``tables[1]`` 通常是上榜摘要。
    """

    entry: str
    params: list[Any]
    tables: list[TqlexTable] = field(default_factory=list)

    @property
    def rows(self) -> list[dict[str, Any]]:
        return self.tables[0].rows if self.tables else []

    @property
    def labeled_rows(self) -> list[dict[str, Any]]:
        return self.tables[0].labeled_rows if self.tables else []

    def table(self, index: int = 0) -> TqlexTable:
        return self.tables[index]

    def __bool__(self) -> bool:
        return bool(self.rows)

    def __len__(self) -> int:
        return len(self.rows)


def _code6(code: Any) -> str:
    """规范成 6 位代码，保留前导零；接受 int / '000059' / '000059.SZ'。"""
    s = str(code).strip()
    if s.isdigit() and len(s) <= 6:
        return s.zfill(6)
    m = re.search(r"(\d{6})", s)
    if not m:
        raise ValueError(f"不是 6 位股票代码: {code!r}")
    return m.group(1)


def _date_arg(value: Any) -> str:
    """规范成 YYYY-MM-DD；'0' 表示最新。"""
    if value is None:
        return "0"
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, date):
        return value.strftime("%Y-%m-%d")
    s = str(value).strip()
    if s in ("", "0"):
        return "0"
    if len(s) == 8 and s.isdigit():
        return f"{s[:4]}-{s[4:6]}-{s[6:8]}"
    if len(s) >= 10:
        return s[:10]
    raise ValueError(f"不是有效日期: {value!r}")


def _parse_table(rs: dict[str, Any], labels: dict[str, str] | None = None) -> TqlexTable:
    cols = rs.get("ColName") or []
    if not cols and isinstance(rs.get("ColDes"), list):
        cols = [item.get("Name", "") for item in rs["ColDes"] if isinstance(item, dict)]
    cols = [str(col) for col in cols]
    rows: list[dict[str, Any]] = []
    for item in rs.get("Content") or []:
        if isinstance(item, dict):
            rows.append(item)
        elif isinstance(item, list):
            rows.append({cols[i]: item[i] for i in range(min(len(cols), len(item)))})
    try:
        count = int(rs.get("Count", len(rows)))
    except (TypeError, ValueError):
        count = len(rows)
    return TqlexTable(count=count, columns=cols, rows=rows, labels=dict(labels or {}))


def _parse_result(data: dict[str, Any], entry: str, params: list[Any],
                  field_maps: list[dict[str, str]] | None = None) -> LhbResult:
    if not isinstance(data, dict):
        raise TdxLhbError(f"TQLEX 返回不是对象: {type(data).__name__}")
    err = int(data.get("ErrorCode", 0) or 0)
    if err != 0:
        raise TdxLhbError(f"TQLEX 错误 {err}: {data.get('ErrorInfo', '')}")
    tables = []
    for i, rs in enumerate(data.get("ResultSets") or []):
        labels = field_maps[i] if field_maps and i < len(field_maps) else None
        tables.append(_parse_table(rs, labels))
    return LhbResult(entry=entry, params=list(params), tables=tables)


class LhbClient:
    """通达信数据中心龙虎榜 HTTP 客户端。

    默认走 ``hot.icfqs.com:7615``；这是发现页/数据中心用的 TQLEX 网关，
    与 F10 的 ``tdxf10_*`` 和 7709 行情协议都不是同一条链路。
    """

    def __init__(self, base_url: str = ICFQS_HOT_URL, timeout: float = 20.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        # 国内 7615 直连；显式清空代理，避免 WSL 的 http_proxy 把请求带偏。
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _post(self, entry: str, params: list[Any]) -> dict[str, Any]:
        body = json.dumps({"Params": params, "oauth_zzfw": "1"}, ensure_ascii=False)
        url = f"{self.base_url}?Entry={urllib.parse.quote(entry)}"
        req = urllib.request.Request(
            url,
            data=body.encode("utf-8"),
            headers={
                "Content-Type": "text/plain;charset=UTF-8",
                "User-Agent": "tdxdata-lhb/1.0",
            },
            method="POST",
        )
        try:
            with self._opener.open(req, timeout=self.timeout) as resp:
                raw = resp.read()
        except Exception as exc:
            raise TdxLhbError(f"TQLEX 请求失败 ({entry}): {exc}") from exc
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("gb18030", errors="replace")
        if text.startswith("E|"):
            raise TdxLhbError(text[:300])
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise TdxLhbError(f"TQLEX 响应不是 JSON ({entry}): {text[:200]}") from exc
        return data

    def call(self, entry: str, params: list[Any],
             field_maps: list[dict[str, str]] | None = None) -> LhbResult:
        """调用任意 TQLEX Entry，返回多表结果；field_maps 按表序号提供中文列名。"""
        return _parse_result(self._post(entry, params), entry, params, field_maps)

    def stock_detail(self, code: Any, start_date: Any, end_date: Any) -> LhbResult:
        """个股龙虎榜营业部明细 + 上榜摘要。"""
        params = ["yybxq", _date_arg(start_date), _date_arg(end_date), _code6(code), "", 0, 2000]
        return self.call(LHB_ENTRY, params)

    def yyb_detail(self, yyb_name: str, start_date: Any, end_date: Any) -> LhbResult:
        """按营业部名称查龙虎榜明细。"""
        params = ["tjyyb", _date_arg(start_date), _date_arg(end_date), "", str(yyb_name), 0, 2000]
        return self.call(LHB_ENTRY, params)

    def yz_detail(self, code: Any, start_date: Any, end_date: Any) -> LhbResult:
        """按游资代码查龙虎榜明细。"""
        params = ["yzxq", _date_arg(start_date), _date_arg(end_date), _code6(code), "", 0, 2000]
        return self.call(LHB_ENTRY, params)

    def daily_list(self, date: Any = "0") -> LhbResult:
        """每日游资龙虎榜列表；date='0' 表示最新。"""
        params = ["yzlhb", _date_arg(date), "", "", "", 0, 20]
        return self.call(LHB_ENTRY, params)


__all__ = [
    "ICFQS_HOT_URL",
    "LHB_ENTRY",
    "TdxLhbError",
    "TqlexTable",
    "LhbResult",
    "LhbClient",
]
