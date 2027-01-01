from __future__ import annotations

import json
import shutil
import unittest
import uuid
from datetime import datetime
from pathlib import Path
from unittest import mock

from scripts.scheduled_update_runner import (
    FINISH_AUTO_CLOSE_SECONDS,
    INTERACTIVE_MODE,
    PROJECT_ROOT,
    ProgressUpdate,
    SILENT_MODE,
    ScheduledUpdateLock,
    dashboard_targets_require_rebuild,
    build_run_dir,
    build_failure_message,
    build_lock_path,
    build_start_message,
    build_success_message,
    build_waiting_status,
    infer_progress_update,
    parse_args,
    resolve_message_visibility,
    run_publish_step,
    run_scheduled_update,
)


class ScheduledUpdateRunnerTests(unittest.TestCase):
    def create_repo_temp_dir(self) -> Path:
        temp_dir = Path(__file__).resolve().parent / f".tmp-scheduled-update-runner-{uuid.uuid4().hex}"
        temp_dir.mkdir(parents=True, exist_ok=False)
        return temp_dir

    def test_build_start_message_lists_update_flow_and_auto_start_rule(self) -> None:
        started_at = datetime(2026, 4, 22, 9, 0, 0)

        actual = build_start_message(started_at)

        self.assertIn("2026-04-22 09:00:00", actual)
        self.assertIn("抓取 10 张线索 / 来店日报表", actual)
        self.assertIn("回填 NEV+ICE_xsai.xlsm 与 NEV+ICE_ldai.xlsm", actual)
        self.assertIn("2 分钟内未点击", actual)

    def test_build_waiting_status_mentions_remaining_seconds(self) -> None:
        self.assertEqual(
            build_waiting_status(37),
            "将在 37 秒后自动开始，你也可以立即点击“开始更新”。",
        )

    def test_build_run_dir_includes_microseconds_to_avoid_same_second_collisions(self) -> None:
        earlier = build_run_dir(datetime(2026, 4, 23, 10, 13, 16, 123456))
        later = build_run_dir(datetime(2026, 4, 23, 10, 13, 16, 654321))

        self.assertNotEqual(earlier, later)
        self.assertTrue(str(earlier).endswith("20260423_101316_123456"))

    def test_build_success_message_contains_result_summary(self) -> None:
        result = {
            "businessDate": "2026-04-21",
            "runtimeDir": r"D:\WorkCode\AI_Digest\.runtime\daily_update\20260421_20260422-090000",
            "dashboardChanged": True,
            "summaryChanged": False,
            "publishStatus": "success",
        }

        actual = build_success_message(
            result,
            datetime(2026, 4, 22, 9, 0, 0),
            datetime(2026, 4, 22, 9, 3, 5),
            Path(r"D:\WorkCode\AI_Digest\.runtime\scheduled_update\20260422_090000\scheduled_update.log"),
        )

        self.assertIn("业务日期：2026-04-21", actual)
        self.assertIn("dashboard.json 有变更：是", actual)
        self.assertIn("dashboard.summary.json 有变更：否", actual)
        self.assertIn("Git 推送成功，GitHub Pages 与 Cloudflare Pages 部署结果待确认", actual)
        self.assertIn("耗时：185 秒", actual)
        self.assertIn(f"窗口会在 {FINISH_AUTO_CLOSE_SECONDS} 秒后自动关闭", actual)

    def test_build_failure_message_contains_error_and_log_path(self) -> None:
        actual = build_failure_message(
            datetime(2026, 4, 22, 9, 0, 0),
            datetime(2026, 4, 22, 9, 1, 30),
            Path(r"D:\WorkCode\AI_Digest\.runtime\scheduled_update\20260422_090000\scheduled_update.log"),
            "Chrome 启动失败",
        )

        self.assertIn("AI Digest 每日自动更新失败", actual)
        self.assertIn("错误信息：Chrome 启动失败", actual)
        self.assertIn("耗时：90 秒", actual)
        self.assertIn(f"窗口会在 {FINISH_AUTO_CLOSE_SECONDS} 秒后自动关闭", actual)

    def test_secondary_update_failure_message_announces_fallback(self) -> None:
        actual = build_failure_message(
            datetime(2026, 4, 22, 9, 0, 0),
            datetime(2026, 4, 22, 9, 1, 30),
            Path(r"D:\WorkCode\AI_Digest\.runtime\scheduled_update\20260422_090000\scheduled_update.log"),
            "Chrome 启动失败",
            secondary_update_pending=True,
        )

        self.assertIn("首次自动更新失败，已进入二次更新流程", actual)
        self.assertIn("09:20 将由 AI_Digest_Daily_Update_Silent", actual)

    def test_infer_progress_update_advances_by_known_log_rule(self) -> None:
        actual = infer_progress_update("开始抓取：NEV 来店本期 + 上期 + 同期", 20)

        self.assertEqual(
            actual,
            ProgressUpdate(progress=50, message="正在抓取 NEV 来店本期、上期与同期。"),
        )

    def test_infer_progress_update_tracks_excel_save_stage(self) -> None:
        saving = infer_progress_update("[Excel COM] saving target workbook", 90)
        saved = infer_progress_update("[Excel COM] saved target workbook", saving.progress)

        self.assertEqual(
            saving,
            ProgressUpdate(progress=93, message="正在保存 Excel 目标工作簿。"),
        )
        self.assertEqual(
            saved,
            ProgressUpdate(progress=95, message="Excel 目标工作簿保存完成。"),
        )

    def test_infer_progress_update_keeps_progress_monotonic_for_unknown_log(self) -> None:
        actual = infer_progress_update("这是一条未命中的调试日志", 64)

        self.assertEqual(
            actual,
            ProgressUpdate(progress=64, message="这是一条未命中的调试日志"),
        )

    def test_parse_args_defaults_to_interactive_mode(self) -> None:
        actual = parse_args([])

        self.assertEqual(actual.mode, INTERACTIVE_MODE)
        self.assertFalse(actual.auto_publish)
        self.assertEqual(actual.publish_remote, "origin")
        self.assertEqual(actual.publish_branch, "main")

    def test_parse_args_accepts_auto_publish_options(self) -> None:
        actual = parse_args(
            [
                "--mode",
                SILENT_MODE,
                "--auto-publish",
                "--publish-remote",
                "upstream",
                "--publish-branch",
                "release",
                "--publish-commit-message",
                "nightly publish",
            ]
        )

        self.assertEqual(actual.mode, SILENT_MODE)
        self.assertTrue(actual.auto_publish)
        self.assertEqual(actual.publish_remote, "upstream")
        self.assertEqual(actual.publish_branch, "release")
        self.assertEqual(actual.publish_commit_message, "nightly publish")

    def test_resolve_message_visibility_disables_popups_in_silent_mode(self) -> None:
        actual = resolve_message_visibility(
            SILENT_MODE,
            suppress_start_message=False,
            suppress_finish_message=False,
        )

        self.assertEqual(actual, (False, False))

    def test_silent_mode_runs_without_popup_window(self) -> None:
        fake_result = {
            "businessDate": "2026-04-22",
            "runtimeDir": r"D:\WorkCode\AI_Digest\.runtime\daily_update\fake-run",
            "dashboardChanged": True,
            "summaryChanged": True,
        }

        runtime_root = self.create_repo_temp_dir()
        try:
            with mock.patch("scripts.scheduled_update_runner.SCHEDULED_RUNTIME_ROOT", runtime_root), mock.patch(
                "scripts.scheduled_update_runner.run_update",
                return_value=fake_result,
            ):
                exit_code = run_scheduled_update(
                    mode=SILENT_MODE,
                    business_date_text="2026-04-22",
                    show_start_message=False,
                    show_finish_message=False,
                )

            self.assertEqual(exit_code, 0)
            result_paths = list(runtime_root.glob("*/result.json"))
            self.assertEqual(len(result_paths), 1)
            payload = json.loads(result_paths[0].read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "success")
            self.assertEqual(payload["mode"], SILENT_MODE)
        finally:
            shutil.rmtree(runtime_root, ignore_errors=True)

    def test_fallback_only_silent_run_skips_after_today_success(self) -> None:
        runtime_root = self.create_repo_temp_dir()
        prior_dir = runtime_root / "prior-success"
        prior_dir.mkdir()
        today = datetime.now().date().isoformat()
        (prior_dir / "result.json").write_text(
            json.dumps(
                {
                    "status": "success",
                    "mode": INTERACTIVE_MODE,
                    "startedAt": f"{today}T09:00:00",
                    "finishedAt": f"{today}T09:10:00",
                    "businessDate": "2026-04-22",
                }
            ),
            encoding="utf-8",
        )
        try:
            with mock.patch("scripts.scheduled_update_runner.SCHEDULED_RUNTIME_ROOT", runtime_root), mock.patch(
                "scripts.scheduled_update_runner.run_update"
            ) as run_update_mock:
                exit_code = run_scheduled_update(
                    mode=SILENT_MODE,
                    business_date_text="2026-04-22",
                    show_start_message=False,
                    show_finish_message=False,
                    fallback_only=True,
                )

            self.assertEqual(exit_code, 0)
            run_update_mock.assert_not_called()
            generated_results = [path for path in runtime_root.glob("*/result.json") if path.parent != prior_dir]
            self.assertEqual(len(generated_results), 1)
            payload = json.loads(generated_results[0].read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "skipped")
            self.assertEqual(payload["reason"], "successful-run-already-completed")
        finally:
            shutil.rmtree(runtime_root, ignore_errors=True)

    def test_fallback_only_silent_run_marks_secondary_after_interactive_failure(self) -> None:
        runtime_root = self.create_repo_temp_dir()
        prior_dir = runtime_root / "prior-failure"
        prior_dir.mkdir()
        today = datetime.now().date().isoformat()
        (prior_dir / "result.json").write_text(
            json.dumps(
                {
                    "status": "error",
                    "mode": INTERACTIVE_MODE,
                    "startedAt": f"{today}T09:00:00",
                    "finishedAt": f"{today}T09:10:00",
                    "businessDate": "2026-04-22",
                }
            ),
            encoding="utf-8",
        )
        fake_result = {
            "businessDate": "2026-04-22",
            "runtimeDir": r"D:\WorkCode\AI_Digest\.runtime\daily_update\fake-run",
            "dashboardChanged": True,
            "summaryChanged": True,
        }
        try:
            with mock.patch("scripts.scheduled_update_runner.SCHEDULED_RUNTIME_ROOT", runtime_root), mock.patch(
                "scripts.scheduled_update_runner.run_update",
                return_value=fake_result,
            ) as run_update_mock:
                exit_code = run_scheduled_update(
                    mode=SILENT_MODE,
                    business_date_text="2026-04-22",
                    show_start_message=False,
                    show_finish_message=False,
                    fallback_only=True,
                )

            self.assertEqual(exit_code, 0)
            run_update_mock.assert_called_once()
            generated_results = [path for path in runtime_root.glob("*/result.json") if path.parent != prior_dir]
            self.assertEqual(len(generated_results), 1)
            payload = json.loads(generated_results[0].read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "success")
            self.assertEqual(payload["fallbackStage"], "secondary")
            self.assertEqual(payload["fallbackReason"], "interactive-run-failed")
        finally:
            shutil.rmtree(runtime_root, ignore_errors=True)

    def test_only_a_failed_primary_passes_its_ice_export_record_to_the_same_day_retry(self):
        root = self.create_repo_temp_dir()
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        receipt = {"run": "test-primary", "sha256": {"report": "digest"}}

        def failed_after_ice(**args):
            self.assertIsNone(args["primary_ice_export"])
            args["record_ice_export"](receipt)
            raise RuntimeError("后续来店任务失败")

        with (
            mock.patch("scripts.scheduled_update_runner.SCHEDULED_RUNTIME_ROOT", root),
            mock.patch("scripts.scheduled_update_runner.run_update") as fetch,
        ):
            fetch.side_effect = failed_after_ice
            kwargs = dict(business_date_text="2026-12-31", show_start_message=False, show_finish_message=False)
            self.assertEqual(run_scheduled_update(mode=INTERACTIVE_MODE, **kwargs), 1)
            first = json.loads(next(root.glob("*/result.json")).read_text(encoding="utf-8"))
            self.assertEqual(first["iceExport"], receipt)
            fetch.side_effect = None
            fetch.return_value = {"businessDate": "2026-12-31"}
            self.assertEqual(run_scheduled_update(mode=SILENT_MODE, fallback_only=True, **kwargs), 0)
            self.assertEqual(fetch.call_args.kwargs["primary_ice_export"], receipt)
            self.assertIsNone(fetch.call_args.kwargs["record_ice_export"])
            self.assertEqual(run_scheduled_update(mode=SILENT_MODE, fallback_only=True,
                                                  business_date_text="2027-01-01"), 0)
            self.assertIsNone(fetch.call_args.kwargs["primary_ice_export"])

    def test_auto_publish_runs_after_successful_update(self) -> None:
        fake_result = {
            "businessDate": "2026-04-22",
            "runtimeDir": r"D:\WorkCode\AI_Digest\.runtime\daily_update\fake-run",
            "dashboardChanged": True,
            "summaryChanged": True,
        }
        fake_publish = {
            "publishStatus": "success",
            "publishRemote": "origin",
            "publishBranch": "main",
            "publishCommitMessage": "Auto publish dashboard data 2026-04-22 (silent)",
            "publishTarget": "github_pages_and_cloudflare_pages",
            "publishPagesUrl": "https://django604.github.io/AI_Digest/",
            "publishCloudflarePagesUrl": "https://django604-ai-digest.pages.dev/",
        }

        runtime_root = self.create_repo_temp_dir()
        try:
            with mock.patch("scripts.scheduled_update_runner.SCHEDULED_RUNTIME_ROOT", runtime_root), mock.patch(
                "scripts.scheduled_update_runner.run_update",
                return_value=fake_result,
            ), mock.patch(
                "scripts.scheduled_update_runner.run_publish_step",
                return_value=fake_publish,
            ) as publish_mock:
                exit_code = run_scheduled_update(
                    mode=SILENT_MODE,
                    business_date_text="2026-04-22",
                    show_start_message=False,
                    show_finish_message=False,
                    auto_publish=True,
                )

            self.assertEqual(exit_code, 0)
            publish_mock.assert_called_once()
            result_paths = list(runtime_root.glob("*/result.json"))
            self.assertEqual(len(result_paths), 1)
            payload = json.loads(result_paths[0].read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "success")
            self.assertEqual(payload["publishStatus"], "success")
            self.assertEqual(payload["publishRemote"], "origin")
            self.assertEqual(payload["publishBranch"], "main")
            self.assertEqual(payload["publishTarget"], "github_pages_and_cloudflare_pages")
            self.assertEqual(payload["publishCloudflarePagesUrl"], "https://django604-ai-digest.pages.dev/")
        finally:
            shutil.rmtree(runtime_root, ignore_errors=True)

    def test_auto_publish_failure_marks_run_as_error(self) -> None:
        fake_result = {
            "businessDate": "2026-04-22",
            "runtimeDir": r"D:\WorkCode\AI_Digest\.runtime\daily_update\fake-run",
            "dashboardChanged": True,
            "summaryChanged": True,
        }

        runtime_root = self.create_repo_temp_dir()
        try:
            with mock.patch("scripts.scheduled_update_runner.SCHEDULED_RUNTIME_ROOT", runtime_root), mock.patch(
                "scripts.scheduled_update_runner.run_update",
                return_value=fake_result,
            ), mock.patch(
                "scripts.scheduled_update_runner.run_publish_step",
                side_effect=RuntimeError("push failed"),
            ):
                exit_code = run_scheduled_update(
                    mode=SILENT_MODE,
                    business_date_text="2026-04-22",
                    show_start_message=False,
                    show_finish_message=False,
                    auto_publish=True,
                )

            self.assertEqual(exit_code, 1)
            result_paths = list(runtime_root.glob("*/result.json"))
            self.assertEqual(len(result_paths), 1)
            payload = json.loads(result_paths[0].read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "error")
            self.assertEqual(payload["error"], "push failed")
            self.assertTrue(payload["autoPublish"])
        finally:
            shutil.rmtree(runtime_root, ignore_errors=True)

    def test_run_publish_step_uses_python_publish_pipeline(self) -> None:
        fake_publish = {
            "publishStatus": "success",
            "publishRemote": "origin",
            "publishBranch": "main",
            "publishCommitMessage": "Auto publish dashboard data 2026-04-22 (silent)",
        }

        with mock.patch(
            "scripts.scheduled_update_runner.dashboard_targets_require_rebuild",
            return_value=False,
        ), mock.patch(
            "scripts.scheduled_update_runner.publish_dashboard",
            return_value=fake_publish,
        ) as publish_mock:
            actual = run_publish_step(
                business_date="2026-04-22",
                mode=SILENT_MODE,
                remote="origin",
                branch="main",
                commit_message="",
                log=lambda _message: None,
            )

        self.assertEqual(actual, fake_publish)
        publish_mock.assert_called_once()
        kwargs = publish_mock.call_args.kwargs
        self.assertEqual(kwargs["repo_root"], PROJECT_ROOT)
        self.assertEqual(kwargs["business_date"], "2026-04-22")
        self.assertEqual(kwargs["mode"], SILENT_MODE)
        self.assertEqual(kwargs["remote"], "origin")
        self.assertEqual(kwargs["branch"], "main")
        self.assertTrue(kwargs["skip_rebuild"])
        self.assertFalse(kwargs["push_if_no_changes"])

    def test_run_publish_step_rebuilds_when_target_outputs_are_stale(self) -> None:
        logs: list[str] = []
        with mock.patch(
            "scripts.scheduled_update_runner.dashboard_targets_require_rebuild",
            return_value=True,
        ), mock.patch(
            "scripts.scheduled_update_runner.publish_dashboard",
            return_value={"publishStatus": "success"},
        ) as publish_mock:
            run_publish_step(
                business_date="2026-08-01",
                mode=SILENT_MODE,
                remote="origin",
                branch="main",
                commit_message="",
                log=logs.append,
            )

        self.assertFalse(publish_mock.call_args.kwargs["skip_rebuild"])
        self.assertTrue(any("发布前先重建 dashboard" in item for item in logs))

    def test_dashboard_targets_require_rebuild_compares_live_and_monthly_outputs(self) -> None:
        temp_dir = self.create_repo_temp_dir()
        try:
            target_path = temp_dir / "config" / "dashboard_targets.json"
            dashboard_path = temp_dir / "docs" / "data" / "dashboard.json"
            archive_root = temp_dir / "docs" / "data" / "monthly"
            archive_path = archive_root / "2026-08" / "dashboard.json"
            target_path.parent.mkdir(parents=True)
            dashboard_path.parent.mkdir(parents=True)
            archive_path.parent.mkdir(parents=True)
            target_path.write_text(
                json.dumps({"validLeadsMonthlyTargets": {"2026-08": 661677}}),
                encoding="utf-8",
            )

            def write_dashboard(path: Path, target: int | None) -> None:
                path.write_text(
                    json.dumps(
                        {
                            "meta": {"reportDate": "2026-08-01"},
                            "dashboards": {
                                "lead-control": {
                                    "sections": [
                                        {
                                            "trend": {
                                                "summary": {
                                                    "items": [{"label": "本月目标", "value": target}]
                                                }
                                            }
                                        }
                                    ]
                                }
                            },
                        }
                    ),
                    encoding="utf-8",
                )

            write_dashboard(dashboard_path, None)
            write_dashboard(archive_path, None)
            self.assertTrue(dashboard_targets_require_rebuild(target_path, dashboard_path, archive_root))

            write_dashboard(dashboard_path, 661677)
            self.assertTrue(dashboard_targets_require_rebuild(target_path, dashboard_path, archive_root))

            write_dashboard(archive_path, 661677)
            self.assertFalse(dashboard_targets_require_rebuild(target_path, dashboard_path, archive_root))
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_lock_prevents_duplicate_silent_run(self) -> None:
        runtime_root = self.create_repo_temp_dir()
        try:
            with mock.patch("scripts.scheduled_update_runner.SCHEDULED_RUNTIME_ROOT", runtime_root):
                lock = ScheduledUpdateLock(build_lock_path())
                acquired = lock.acquire(
                    {
                        "mode": INTERACTIVE_MODE,
                        "startedAt": "2026-04-23T09:00:00",
                        "businessDate": "2026-04-22",
                    }
                )
                self.assertTrue(acquired)
                try:
                    with mock.patch("scripts.scheduled_update_runner.run_update") as run_update_mock:
                        exit_code = run_scheduled_update(
                            mode=SILENT_MODE,
                            business_date_text="2026-04-22",
                            show_start_message=False,
                            show_finish_message=False,
                        )

                    self.assertEqual(exit_code, 0)
                    run_update_mock.assert_not_called()
                    result_paths = list(runtime_root.glob("*/result.json"))
                    self.assertEqual(len(result_paths), 1)
                    payload = json.loads(result_paths[0].read_text(encoding="utf-8"))
                    self.assertEqual(payload["status"], "skipped")
                    self.assertEqual(payload["reason"], "another-run-active")
                finally:
                    lock.release()
        finally:
            shutil.rmtree(runtime_root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
