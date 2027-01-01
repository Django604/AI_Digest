"""Read the E3S daily cross-analysis export, including files with a stale A1 dimension."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from io import BytesIO
from math import isfinite
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils.datetime import from_excel


METRICS = ("线索总量", "有效线索量", "到店量", "订单量", "成交量")


def read_day(value) -> date:
    if isinstance(value, (int, float)):
        value = from_excel(value)
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%Y年%m月%d日"):
        try:
            return datetime.strptime(str(value).strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"按日列包含无法识别的日期 {value!r}")


def number(value, title: str) -> int:
    if isinstance(value, str):
        value = value.strip().replace(",", "")
        if value.removeprefix("-").isdigit():
            value = int(value)
    if not isinstance(value, (float, int)) or isinstance(value, bool) or not isfinite(value) or int(value) != value:
        raise ValueError(f"ICE 按日「{title}」应为整数，实际为 {value!r}")
    return int(value)


@dataclass
class DailyTable:
    headers: list[str]
    total: list
    days: dict[date, list]

    def check(self, start: date, end: date) -> None:
        expected = {start + timedelta(days=i) for i in range((end - start).days + 1)}
        if not expected or self.days.keys() != expected:
            raise ValueError(
                f"ICE 按日应覆盖 {start} 至 {end}，缺少 {len(expected - self.days.keys())} 天，"
                f"多出 {len(self.days.keys() - expected)} 天"
            )
        for key in METRICS:
            i = self.headers.index(key)
            count = sum(row[i] for row in self.days.values())
            if count != self.total[i]:
                raise ValueError(f"ICE 按日「{key}」逐日合计 {count} 与报表合计 {self.total[i]} 不符")


def read_table(sheet) -> DailyTable:
    if hasattr(sheet, "reset_dimensions"):
        sheet.reset_dimensions()
    rows = sheet.iter_rows(values_only=True)
    headers = [str(v or "").strip() for v in next(rows, ())]
    if any(headers.count(k) != 1 for k in ("按日", *METRICS)):
        raise ValueError("ICE 交叉分析表缺少按日、线索总量、有效线索量、到店量、订单量或成交量，或列名重复")
    column = headers.index("按日")
    indexes = {key: headers.index(key) for key in METRICS}
    days = {}
    total = None
    for row_number, raw in enumerate(rows, start=2):
        if not any(x not in (None, "") for x in raw):
            continue
        row = list(raw) + [None] * (len(headers) - len(raw))
        for key, i in indexes.items():
            row[i] = number(row[i], key)
        if str(row[column]).strip() in ("合计", "总计"):
            if total is not None:
                raise ValueError("ICE 按日存在重复合计行")
            if row_number != 2:
                raise ValueError("ICE 按日第 2 行应为合计，明细必须从第 3 行开始")
            total = row
            continue
        day = read_day(row[column])
        if day in days:
            raise ValueError(f"ICE 按日存在重复日期 {day}")
        row[column] = day
        days[day] = row
    if total is None or not days:
        raise ValueError("ICE 按日缺少合计或明细")
    return DailyTable(headers, total, days)


def read_export(path: Path | BytesIO, start: date, end: date) -> DailyTable:
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        table = read_table(book.worksheets[0])
        table.check(start, end)
        return table
    finally:
        book.close()
