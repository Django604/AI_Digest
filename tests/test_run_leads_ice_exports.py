from __future__ import annotations

import os
import shutil
import subprocess
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import MagicMock, patch
from uuid import uuid4

from openpyxl import Workbook

from scripts import run_leads_ice_exports as ice
from scripts import fetch_daily_data as daily
from scripts import ice_daily_browser as web
from scripts.ice_daily_files import METRICS, read_export


DAY = date(2026, 12, 31)
KEYS = list(ice.REPORT_NAMES)


def write_xlsx(path, start, end, change=None):
    count = (end - start).days + 1
    book = Workbook()
    sheet = book.active
    sheet.append(["序号", "按日", *METRICS])
    sheet.append([1, "合计", count * 1000, count, count, 0, 0])
    for i in range(count):
        sheet.append([i + 2, start + timedelta(days=i), "1,000", 1, 1, 0, 0])
    if change:
        cell, value = change
        sheet[cell] = value
    book.save(path)
    book.close()


class RunLeadsIceExportsTests(unittest.TestCase):
    def setUp(self):
        self.root = Path("tests/.tmp", "ice-" + uuid4().hex).resolve()
        self.root.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, self.root)
        self.target = self.root / "run/ice/exports"
        self.app = self.root / "Programs/FetchConfigPlatform"
        self.base = self.app / "_internal"
        self.runner = self.base / "主机厂交叉分析统计报表平台/getdata.py"
        self.browser = self.root / "chrome.exe"
        # A clean installation has neither a saved group nor the legacy Python config.
        for file in (self.app / "FetchConfigPlatform.exe", self.runner, self.browser):
            file.parent.mkdir(parents=True, exist_ok=True)
            file.touch()
        env = patch.dict(os.environ, LOCALAPPDATA=str(self.root))
        env.start()
        self.addCleanup(env.stop)

    def test_periods_cross_year_and_leap_month(self):
        ranges = ice.periods(date(2027, 1, 1))
        self.assertEqual(ranges[KEYS[0]], (date(2026, 12, 1), date(2027, 1, 1)))
        self.assertEqual(ranges[KEYS[1]], (date(2026, 1, 1), date(2026, 1, 31)))
        self.assertEqual(ice.periods(date(2028, 2, 29))[KEYS[1]][1], date(2027, 2, 28))
        self.assertEqual(ice.periods(date(2029, 2, 1))[KEYS[1]][1], date(2028, 2, 29))

    def test_cli_uses_only_native_preset_with_explicit_separate_periods(self):
        calls = []

        def run(cmd, **kwargs):
            def arg(name):
                return cmd[cmd.index(name) + 1]

            self.assertEqual(Path(cmd[0]), self.app / "FetchConfigPlatform.exe")
            self.assertEqual(Path(arg("--internal-script")), self.runner)
            self.assertEqual(kwargs["cwd"], self.base)
            self.assertEqual(arg("--credential-account"), "dealer")
            self.assertEqual(arg("--report-key"), "ice_national_daily")
            for flag in ("--password", "--runtime-config-file", "--report-url", "--report-keys"):
                self.assertNotIn(flag, cmd)
            self.assertEqual(arg("--business-date"), "2026-12-31")
            self.assertIn("--headless", cmd)
            self.assertIn("--process-date-columns", cmd)
            start, end = arg("--start-date"), arg("--end-date")
            calls.append((arg("--output-folder-name"), start, end))
            folder = Path(arg("--output-dir")) / arg("--output-folder-name")
            folder.mkdir()
            write_xlsx(folder / "全国按日ICE-1231.xlsx", date.fromisoformat(start), date.fromisoformat(end))
            return subprocess.CompletedProcess(cmd, 0, b"")

        argv = ["ice", "--source", "platform", "--business-date", "20261231", "--output-dir", str(self.target.parent),
                "--output-folder-name", "exports", "--report-keys", ",".join(KEYS),
                "--headless", "--chrome-path", str(self.browser)]
        with patch("sys.argv", argv), patch.object(ice.subprocess, "run", side_effect=run):
            self.assertEqual(ice.main(), 0)
        self.assertEqual(calls, [
            (KEYS[0], "2026-11-01", "2026-12-31"), (KEYS[1], "2025-12-01", "2025-12-31"),
        ])
        self.assertEqual({p.name for p in self.target.iterdir()}, {"全国按日ICE-1231.xlsx", "全国按日ICE-同期-1231.xlsx"})
        for key, name in ice.REPORT_NAMES.items():
            read_export(self.target / f"{name}-1231.xlsx", *ice.periods(DAY)[key])
        self.assertFalse(list(self.root.rglob("*.json")))

    def test_default_cli_runs_both_periods_in_one_browser_without_platform_export(self):
        def download(day, jobs, folder, browser, headless):
            self.assertEqual(day, DAY)
            self.assertEqual(browser, self.browser)
            self.assertFalse(headless)
            self.assertEqual([(s, e) for _, s, e in jobs], list(ice.periods(DAY).values()))
            for name, start, end in jobs:
                write_xlsx(folder / name, start, end)
                self.assertFalse(self.target.exists())

        argv = ["ice", "--business-date", str(DAY), "--output-dir", str(self.target.parent),
                "--output-folder-name", "exports", "--headed", "--chrome-path", str(self.browser)]
        with (patch("sys.argv", argv), patch.object(web, "export_browser", side_effect=download) as ui,
              patch.object(ice, "run_platform") as platform):
            self.assertEqual(ice.main(), 0)
            ui.assert_called_once()
            platform.assert_not_called()
        for key, name in ice.REPORT_NAMES.items():
            read_export(self.target / f"{name}-1231.xlsx", *ice.periods(DAY)[key])

    def test_web_refuses_wrong_dates_channels_scope_and_models(self):
        channels = [f"R{n}" for n in range(1, 12)]
        start, end = ice.periods(DAY)[KEYS[0]]
        sent = dict(statisticalStartTime=str(start), statisticalEndTime=str(end), statisticalType="按日",
                    channelCode=channels[::-1], brandCode="1", intentBaseSeriesCode=[], dlrCode=[])
        web.check_filters(sent, start, end, channels)
        for key, value in (("statisticalStartTime", "2025-11-01"), ("channelCode", channels[:-1]),
                           ("statisticalType", "按月"), ("intentBaseSeriesCode", ["nx7"]), ("dlrCode", ["1"]),
                           ("orgBigAreaId", ["2"]), ("brandCode", "2")):
            with self.subTest(key=key), self.assertRaisesRegex(web.ReportError, key):
                web.check_filters({**sent, key: value}, start, end, channels)

    def test_web_partial_download_never_released_or_retried_through_platform(self):
        def partial(day, jobs, folder, browser, headless):
            name, start, end = jobs[0]
            write_xlsx(folder / name, start, end)
            raise PermissionError("HTTP 403")

        with (patch.object(web, "export_browser", side_effect=partial),
              patch.object(ice, "run_platform") as platform, self.assertRaises(PermissionError)):
            ice.browser_export(DAY, KEYS, self.target, True, str(self.browser))
        platform.assert_not_called()
        self.assertFalse(self.target.exists())

    def test_retry_temporary_web_failure_before_downloading(self):
        page, config = MagicMock(), MagicMock()
        page.locator.return_value.all_inner_texts.return_value = ["其他网络异常，请联系管理员处理（503）"]
        with self.assertRaises(web.TemporaryPageError):
            web.check_page(page, {"rows": []})
        with self.assertRaises(PermissionError):
            web.check_page(page, {"code": "403"})
        start, end = ice.periods(DAY)[KEYS[0]]
        output = self.root / "period.xlsx"
        total = dict(statisticalType="合计", clueCount="61,000", validClueCount=61, arriveCount=61,
                     orderCount=0, deliveryCount=0)
        page.expect_download.return_value.__enter__.return_value.value.save_as.side_effect = (
            lambda path: write_xlsx(path, start, end))
        with (patch.object(web, "set_scope"), patch.object(web, "set_dates"),
              patch.object(web, "query_page", side_effect=[web.TemporaryPageError("503"), [total]]) as query):
            web.download_period(page, config, start, end, output)
        self.assertEqual(query.call_count, 2)
        page.wait_for_timeout.assert_called_with(5000)
        page.expect_download.assert_called_once()
        table = read_export(output, start, end)
        with self.assertRaisesRegex(web.ReportError, "有效线索量合计不符"):
            web.verify_web_totals([{**total, "validClueCount": 60}], table)

    def test_stop_on_access_denied_empty_or_persistent_503(self):
        for error in (PermissionError("HTTP 403"), web.ReportError("无行"), web.TemporaryPageError("503")):
            page = MagicMock()
            with (patch.object(web, "set_scope"), patch.object(web, "set_dates"),
                  patch.object(web, "query_page", side_effect=error) as query, self.assertRaises(type(error))):
                web.download_period(page, MagicMock(), *ice.periods(DAY)[KEYS[0]], self.root / "denied.xlsx")
            self.assertEqual(query.call_count, 2 if isinstance(error, web.TemporaryPageError) else 1)
            page.expect_download.assert_not_called()

    def test_two_partial_attempts_cannot_combine_into_success(self):
        def partial(cmd, base):
            folder = Path(cmd[cmd.index("--output-dir") + 1]) / cmd[cmd.index("--output-folder-name") + 1]
            folder.mkdir()
            if run.call_count == 1:
                write_xlsx(folder / "全国按日ICE.xlsx", *ice.periods(DAY)[KEYS[0]])

        with patch.object(ice, "run_platform", side_effect=partial) as run:
            for _ in range(2):
                with self.assertRaisesRegex(RuntimeError, "未导出"):
                    ice.export(DAY, KEYS, self.target, True, str(self.browser))
            self.assertEqual(run.call_count, 3)
        self.assertFalse(self.target.exists())

    def test_denial_prevents_second_run_and_never_releases_partial_result(self):
        def fetch(cmd, base):
            if run.call_count == fail_at:
                raise PermissionError("HTTP 403")
            folder = Path(cmd[cmd.index("--output-dir") + 1]) / cmd[cmd.index("--output-folder-name") + 1]
            folder.mkdir()
            write_xlsx(folder / "全国按日ICE.xlsx", *ice.periods(DAY)[KEYS[0]])

        for fail_at in (1, 2):
            name = ice.REPORT_NAMES[KEYS[fail_at - 1]]
            with patch.object(ice, "run_platform", side_effect=fetch) as run:
                with self.assertRaisesRegex(PermissionError, f"{name}（.*HTTP 403"):
                    ice.export(DAY, KEYS, self.target, True, str(self.browser))
                self.assertEqual(run.call_count, fail_at)
                self.assertFalse(self.target.exists())

    def test_native_export_does_not_confuse_model_report_or_ambiguous_exports(self):
        (self.root / "十五代轩逸按日-1231.xlsx").touch()
        with self.assertRaisesRegex(ValueError, "非预期"):
            ice.native_export(self.root, DAY, DAY)
        (self.root / "全国按日ICE-1231.xlsx").touch()
        with self.assertRaisesRegex(RuntimeError, "唯一"):
            ice.native_export(self.root, DAY, DAY)

    def test_same_period_can_use_its_own_end_suffix_but_contents_must_match(self):
        day = date(2027, 1, 1)
        start, end = ice.periods(day)[KEYS[1]]

        def download(cmd, base):
            folder = Path(cmd[cmd.index("--output-dir") + 1]) / cmd[cmd.index("--output-folder-name") + 1]
            folder.mkdir()
            write_xlsx(folder / "全国按日-ICE-0131.xlsx", start, end)

        with patch.object(ice, "run_platform", side_effect=download):
            ice.export(day, [KEYS[1]], self.target, True, str(self.browser))
        read_export(self.target / "全国按日ICE-同期-0101.xlsx", start, end)

    def test_rejects_incomplete_or_inconsistent_data(self):
        path = self.root / "invalid.xlsx"
        for cell, value, message in (("B3", "2025-12-01", "缺少 1 天"), ("B3", "2026-12-02", "重复日期"),
                                     ("D3", None, "应为整数"), ("D3", 0.5, "应为整数"),
                                     ("F2", 1, "逐日合计"), ("D1", "线索总量", "列名重复")):
            with self.subTest(cell=cell, value=value):
                write_xlsx(path, date(2026, 12, 1), DAY, (cell, value))
                with self.assertRaisesRegex(ValueError, message):
                    read_export(path, date(2026, 12, 1), DAY)

    def test_denials_are_sanitized_even_when_platform_returns_zero(self):
        for text, expected in ((b"403 Client Error: Forbidden for url: https://example.test/", "HTTP 403"),
                               (b"PermissionError: [WinError 5]", "WinError 5")):
            with patch.object(ice.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, text)):
                with self.assertRaisesRegex(PermissionError, expected) as error:
                    ice.run_platform([], self.base)
                self.assertNotIn("https://", str(error.exception))

    def test_missing_installation_cannot_fall_back_to_old_client(self):
        with patch.dict(os.environ, LOCALAPPDATA=str(self.root / "missing")), patch.object(ice, "run_platform") as run:
            with self.assertRaisesRegex(FileNotFoundError, "缺少取数平台文件"):
                ice.export(DAY, KEYS, self.target, True, None)
            run.assert_not_called()

    def make_primary(self):
        run = f"{DAY:%Y%m%d}_{date.today():%Y%m%d}-090000"
        source = self.root / run / "ice/exports"
        source.mkdir(parents=True)
        for key, name in ice.REPORT_NAMES.items():
            write_xlsx(source / f"{name}-1231.xlsx", *ice.periods(DAY)[key])
        return source, daily.ice_export_receipt(source, DAY)

    def test_same_day_secondary_uses_verified_pair_when_no_platform_is_installed(self):
        source, receipt = self.make_primary()
        def fetch(task, **kwargs):
            self.assertEqual(task.output_subdir, "nev")
            folder = kwargs["runtime_root"] / "nev/exports"
            folder.mkdir(parents=True)
            for name in ("全国按日", "全国按日-同期"):
                (folder / f"{name}-1231.xlsx").touch()
            return folder

        with (
            patch.object(daily, "RUNTIME_ROOT", self.root),
            patch.object(daily, "platform_executable", return_value=self.root / "missing.exe"),
            patch.object(daily, "build_runtime_dir", return_value=self.target.parent.parent),
            patch.object(daily, "run_fetch_task", side_effect=fetch) as online,
            patch.object(daily, "replace_workbook_sheets") as fill,
            patch.object(daily, "rebuild_dashboard", return_value={}),
        ):
            daily.run_update(business_date=DAY, leads_only=True, keep_runtime=True,
                             primary_ice_export=receipt, log=lambda _: None)
            online.assert_called_once()
            fill.assert_called_once()
            for name in ice.REPORT_NAMES.values():
                path = fill.call_args.args[1][name]
                self.assertEqual(path.parent, self.target)
                self.assertEqual(path.read_bytes(), (source / path.name).read_bytes())

    def test_secondary_does_not_use_receipt_on_live_platform_denial(self):
        _, receipt = self.make_primary()
        with (
            patch.object(daily, "RUNTIME_ROOT", self.root),
            patch.object(daily, "restore_primary_ice") as restore,
            patch.object(daily, "run_fetch_task", side_effect=[self.root, PermissionError("HTTP 403")]),
            patch.object(daily, "replace_workbook_sheets") as fill,
        ):
            with self.assertRaisesRegex(PermissionError, "403"):
                daily.run_update(business_date=DAY, primary_ice_export=receipt, log=lambda _: None)
            restore.assert_not_called()
            fill.assert_not_called()

    def test_secondary_rejects_stale_mixed_or_incomplete_pair_before_copying(self):
        source, receipt = self.make_primary()
        with patch.object(daily, "RUNTIME_ROOT", self.root):
            for run in ("20261231_20000101-090000", "20251231_20270101-090000", "../other"):
                with self.assertRaisesRegex(ValueError, "业务日期"):
                    daily.restore_primary_ice(dict(receipt, run=run), DAY, self.target)
            path = source / "全国按日ICE-同期-1231.xlsx"
            write_xlsx(path, date(2024, 12, 1), date(2024, 12, 31))
            with self.assertRaisesRegex(ValueError, "发生变化"):
                daily.restore_primary_ice(receipt, DAY, self.target)
            with self.assertRaisesRegex(ValueError, "缺少 31 天"):
                daily.restore_primary_ice(daily.ice_export_receipt(source, DAY), DAY, self.target)
            path.unlink()
            with self.assertRaisesRegex(ValueError, "不完整"):
                daily.restore_primary_ice(receipt, DAY, self.target)
            self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
