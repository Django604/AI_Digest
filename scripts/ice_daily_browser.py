"""Drive the E3S cross-analysis screen with the daily platform's normal portal login."""
from __future__ import annotations

import re
import sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import TimeoutError as BrowserTimeout, sync_playwright

if __package__:
    from .ice_daily_files import number, read_export
else:
    from ice_daily_files import number, read_export


ROOT = Path(__file__).resolve().parents[2] / "日报取数平台"
TIMEOUT = 12_000
DAILY = re.compile(r"^\s*按日\s*$")
QUERY = re.compile(r"^\s*查\s*询\s*$")
EXPORT = re.compile(r"^\s*(?:数据|全部)?导\s*出(?:数据|全部|Excel)?\s*$", re.I)


class ReportError(RuntimeError):
    pass


def portal():
    # This module runs in a dedicated exporter process, like the NEV and arrival adapters.
    sys.path[:0] = [str(ROOT / "日报线索ICE源"), str(ROOT)]
    import getdata
    return getdata


def select_day(page, value):
    popup = page.locator(".ant-calendar-picker-container:visible")
    cells = popup.locator("td.ant-calendar-cell:visible:not(.ant-calendar-disabled-cell)"
                          ":not(.ant-calendar-last-month-cell):not(.ant-calendar-next-month-btn-day)")
    cells.first.wait_for(timeout=TIMEOUT)
    title = f"{value.year}年{value.month}月{value.day}日"
    for _ in range(26):
        day = popup.locator(f'td[title="{title}"]:visible:not(.ant-calendar-disabled-cell) .ant-calendar-date')
        if day.count():
            day.first.click(timeout=TIMEOUT)
            return
        titles = cells.evaluate_all("nodes => nodes.map(n => n.title)")
        months = [int(y) * 12 + int(m) for y, m in re.findall(r"(\d{4})年(\d+)月", " ".join(titles))]
        if not months:
            raise ReportError("无法识别网页日历中的月份。")
        direction = "prev" if value.year * 12 + value.month < min(months) else "next"
        popup.locator(f".ant-calendar-{direction}-month-btn:visible").first.evaluate("button => button.click()")
        page.wait_for_timeout(120)
    raise ReportError("网页日历无法选择目标日期。")


def set_dates(page, start, end):
    inputs = page.locator("input.ant-calendar-range-picker-input:visible")
    if inputs.count() != 2:
        raise ReportError("未识别报表日期区间。")
    expected = str(start), str(end)
    if (inputs.first.input_value(), inputs.last.input_value()) == expected:
        return
    clear = page.locator(".ant-calendar-picker-clear")
    if clear.count():
        clear.first.evaluate("button => button.click()")
    for value in (start, end):
        if not page.locator(".ant-calendar-picker-container:visible").count():
            inputs.first.click()
        select_day(page, value)
    if (inputs.first.input_value(), inputs.last.input_value()) != expected:
        raise ReportError("网页未应用所选日期。")


def set_scope(page, channels):
    if not page.locator("input.el-input__inner:visible").evaluate_all("els => els.some(e => e.value === '按日')"):
        label = page.get_by_text("统计方式", exact=True)
        page.locator(".comwidth").filter(has=label).locator(".el-select").first.click()
        page.locator(".el-select-dropdown__item:visible").filter(has_text=DAILY).click()
    label = page.locator("span.curName:visible").filter(has_text=re.compile(r"^\s*R渠道\s*$"))
    if label.count():
        field = page.locator(".comwidth").filter(has=label).locator(".el-select").first
        options = page.locator(".el-select-dropdown__item").filter(has_text=re.compile(r"^\s*[RC]\d+"))

        def selected():
            texts = options.evaluate_all(
                "els => els.filter(e=>e.classList.contains('selected')).map(e=>e.textContent.trim())"
            )
            return {m.group() for text in texts if (m := re.match(r"[RC]\d+", text))}

        wanted = set(channels)
        if selected() == wanted:
            return
        field.evaluate("element => element.click()")
        page.wait_for_timeout(600)
        visible = options.filter(visible=True)
        if not visible.count():
            print("渠道选项未展开，按网页实际查询核对所选渠道。", flush=True)
            print(f"已识别 {options.count()} 项渠道，已选 {sorted(selected())}。", flush=True)
        else:
            for code in sorted(selected() ^ wanted):
                item = visible.filter(has_text=re.compile(rf"^\s*{re.escape(code)}(?!\d)"))
                if item.count():
                    item.first.click()
        label.first.click()


def check_filters(sent, start, end, channels):
    if not isinstance(sent, dict):
        raise ReportError("网页查询缺少筛选信息。")
    expected = {"statisticalStartTime": str(start), "statisticalEndTime": str(end), "statisticalType": "按日",
                "brandCode": "1"}
    wrong = [k for k, v in expected.items() if str(sent.get(k)) != v]
    if set(sent.get("channelCode") or []) != set(channels):
        wrong.append("channelCode")
    for key in ("throwTypeCode", "largeProjectId", "mediaId", "intentBaseSeriesCode", "scId",
                "dlrCode", "orgBigAreaId", "orgSmallAreaId", "orgProvinceId", "orgCityId", "groupId"):
        if sent.get(key):
            wrong.append(key)
    if wrong:
        raise ReportError("网页与全国按日、全车系的筛选不符，差异字段为 " + "、".join(wrong))


class TemporaryPageError(ReportError):
    """The portal can display a 503 notice inside a successful HTTP response."""


def check_page(page, result):
    page.wait_for_timeout(500)
    page.locator(".el-loading-mask:visible").first.wait_for(state="hidden", timeout=60_000)
    result = result if isinstance(result, dict) else {}
    rows = result.get("rows")
    code = str(result.get("code") or "")
    if code in ("401", "403"):
        raise PermissionError(f"E3S 网页查询被拒绝（{code}），停止导出。")
    if code == "503":
        raise TemporaryPageError("E3S 网页查询暂时不可用（503）。")
    if isinstance(rows, list) and rows and result.get("success") is not False and not result.get("error"):
        return rows
    messages = page.locator(".el-message__content:visible, .el-message-box__message:visible, "
                            ".ant-message-notice-content:visible").all_inner_texts()
    message = " ".join(str(result.get(k) or "") for k in ("message", "msg", "error")) + " " + " ".join(messages)
    if re.search(r"权限|无权|拒绝|登录|认证|验证|授权|禁止|失效|403|401", message):
        raise PermissionError("E3S 页面提示登录或权限异常，停止导出。")
    if "503" in message:
        raise TemporaryPageError("E3S 网页提示网络异常（503）。")
    raise ReportError("E3S 未返回有效报表行，停止导出。")


def query_page(page, config, start, end):
    query = page.locator(".floatDiv-right button:visible").filter(has_text=QUERY)
    endpoint = urlsplit(config.query_api_url)[:3]
    with page.expect_response(
        lambda r: r.request.method == "POST" and urlsplit(r.url)[:3] == endpoint, timeout=60_000
    ) as pending:
        query.first.click()
    reply = pending.value
    if reply.status in (401, 403):
        raise PermissionError(f"E3S 网页查询返回 HTTP {reply.status}，未回填。")
    if reply.status == 503:
        raise TemporaryPageError("E3S 网页查询返回 HTTP 503。")
    if not reply.ok:
        raise ReportError(f"E3S 网页查询返回 HTTP {reply.status}。")
    check_filters(reply.request.post_data_json, start, end, config.query_payload_template["channelCode"])
    return check_page(page, reply.json())


def download_period(page, config, start, end, output):
    set_scope(page, config.query_payload_template["channelCode"])
    set_dates(page, start, end)
    print("日期已核对，点击网页查询。", flush=True)
    try:
        rows = query_page(page, config, start, end)
    except TemporaryPageError as exc:
        print(f"{exc} 5 秒后在当前报表页重新查询。", flush=True)
        page.wait_for_timeout(5000)
        rows = query_page(page, config, start, end)
    print("网页查询成功，筛选范围已核对，开始点击导出。", flush=True)
    button = page.locator(".floatDiv-right button:visible").filter(has_text=EXPORT).first
    if not button.is_enabled():
        raise ReportError("E3S 网页导出按钮不可用。")
    with page.expect_download(timeout=90_000) as pending:
        button.click()
        print("已点击网页导出，等待 Excel 下载。", flush=True)
        confirm = page.locator(".el-message-box:visible button, .el-dialog:visible button").filter(
            has_text=re.compile(r"^\s*(?:确\s*[定认]|导\s*出)\s*$"))
        try:
            confirm.first.click(timeout=2000)
        except BrowserTimeout:
            pass
        if not pending.is_done():
            messages = page.locator(".el-message__content:visible,.el-message-box__message:visible").all_inner_texts()
            tip = " ".join(messages)
            if re.search(r"权限|无权|登录|拒绝|验证|授权|403|401", tip):
                raise PermissionError("E3S 网页提示导出未获授权。")
            if re.search(r"503|暂无数据|没有数据|导出失败|请先查询|网络异常", tip):
                raise ReportError("E3S 网页导出失败，页面提示网络异常或无可导出数据。")
    pending.value.save_as(output)
    table = read_export(output, start, end)
    verify_web_totals(rows, table)
    print(f"已核对 {len(table.days)} 天及 5 项合计。", flush=True)


def verify_web_totals(rows, table):
    totals = [row for row in rows if isinstance(row, dict) and row.get("statisticalType") in ("合计", "总计")]
    if not totals:
        # Some paginated responses omit the total. The downloaded total and all daily sums
        # have already been matched by read_export.
        return
    if len(totals) != 1:
        raise ReportError("网页返回了重复的合计行。")
    for key, title in (("clueCount", "线索总量"), ("validClueCount", "有效线索量"), ("arriveCount", "到店量"),
                       ("orderCount", "订单量"), ("deliveryCount", "成交量")):
        if number(totals[0].get(key), title) != table.total[table.headers.index(title)]:
            raise ReportError(f"网页与导出文件的{title}合计不符。")


def export_browser(day, jobs, folder, browser_path, headless):
    stage = "启动浏览器"
    try:
        client = portal()
        args = client.build_parser().parse_args(["--business-date", str(day), "--report-key", "ice_national_daily"])
        config = client.build_report_configs(args)[0]
        with sync_playwright() as driver:
            browser, context, page = client.create_browser_context(
                driver, browser_path, headless=headless, slow_mo=0, accept_downloads=True,
                viewport={"width": 1920, "height": 1050},
            )
            try:
                stage = "登录并进入主机厂交叉分析统计报表"
                print("启动 E3S 浏览器，进入主机厂交叉分析统计报表。", flush=True)
                with redirect_stdout(StringIO()):
                    client.ensure_logged_in_portal(page, args)
                print("门户登录完成，打开 E3S 报表页。", flush=True)
                with redirect_stdout(StringIO()):
                    page = client.bootstrap_report_page(context, page, config.report_url)
                page.set_default_timeout(TIMEOUT)
                page.locator(".floatDiv-right button:visible").filter(has_text=QUERY).first.wait_for(timeout=30_000)
                for filename, start, end in jobs:
                    stage = f"查询导出 {start} 至 {end}"
                    print(f"E3S 网页 · {stage}", flush=True)
                    download_period(page, config, start, end, folder / filename)
            finally:
                browser.close()
    except (PermissionError, ReportError):
        raise
    except BrowserTimeout:
        raise ReportError(f"网页{stage}超时，请检查页面加载或下载状态。") from None
    except Exception as exc:
        raise ReportError(f"网页{stage}失败（{type(exc).__name__}），未回填。") from None
