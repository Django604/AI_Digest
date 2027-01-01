from __future__ import annotations

import argparse
import json
import os
import queue
import threading
import traceback
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

try:
    import msvcrt
except ImportError:  # pragma: no cover - non-Windows fallback
    msvcrt = None

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows has no fcntl
    fcntl = None

try:
    import tkinter as tk
    from tkinter import ttk
except ImportError:  # pragma: no cover - Windows Python normally ships with tkinter
    tk = None
    ttk = None

try:
    from .fetch_daily_data import format_business_date, parse_business_date, run_update
    from .dashboard_publish import PublishError, publish_dashboard, resolve_publish_commit_message as _resolve_publish_commit_message
except ImportError:  # pragma: no cover - script entrypoint fallback
    from fetch_daily_data import format_business_date, parse_business_date, run_update
    from dashboard_publish import PublishError, publish_dashboard, resolve_publish_commit_message as _resolve_publish_commit_message


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEDULED_RUNTIME_ROOT = PROJECT_ROOT / ".runtime" / "scheduled_update"
DASHBOARD_TARGETS_CONFIG = PROJECT_ROOT / "config" / "dashboard_targets.json"
DASHBOARD_JSON_PATH = PROJECT_ROOT / "docs" / "data" / "dashboard.json"
MONTHLY_ARCHIVE_DIR = PROJECT_ROOT / "docs" / "data" / "monthly"
WINDOW_TITLE = "AI Digest 定时更新"
AUTO_START_SECONDS = 120
FINISH_AUTO_CLOSE_SECONDS = 180
INTERACTIVE_MODE = "interactive"
SILENT_MODE = "silent"
LOCK_FILENAME = ".daily_update.lock"
@dataclass(frozen=True)
class ProgressUpdate:
    progress: int
    message: str


PROGRESS_RULES: tuple[tuple[str, int, str], ...] = (
    ("定时更新任务启动", 2, "任务已启动，准备开始更新。"),
    ("开始抓取：NEV 全国按日", 8, "正在抓取 NEV 全国按日。"),
    ("抓取完成：NEV 全国按日", 20, "NEV 全国按日抓取完成。"),
    ("开始抓取：ICE 全国按日", 28, "正在抓取 ICE 全国按日。"),
    ("抓取完成：ICE 全国按日", 42, "ICE 全国按日抓取完成。"),
    ("开始抓取：NEV 来店本期 + 上期 + 同期", 50, "正在抓取 NEV 来店本期、上期与同期。"),
    ("抓取完成：NEV 来店本期 + 上期 + 同期", 64, "NEV 来店本期、上期与同期抓取完成。"),
    ("开始抓取：ICE 来店本期 + 上期 + 同期", 72, "正在抓取 ICE 来店本期、上期与同期。"),
    ("抓取完成：ICE 来店本期 + 上期 + 同期", 84, "ICE 来店本期、上期与同期抓取完成。"),
    ("回填工作表：", 90, "正在回填工作簿。"),
    ("[Excel COM] saving target workbook", 93, "正在保存 Excel 目标工作簿。"),
    ("[Excel COM] saved target workbook", 95, "Excel 目标工作簿保存完成。"),
    ("dashboard.json updated", 96, "正在重建 dashboard.json。"),
    ("dashboard.json unchanged", 96, "dashboard.json 无需改写。"),
    ("dashboard.summary.json updated", 98, "正在更新 dashboard.summary.json。"),
    ("dashboard.summary.json unchanged", 98, "dashboard.summary.json 无需改写。"),
    ("更新流程完成。", 100, "更新流程完成。"),
)


def build_start_message(started_at: datetime) -> str:
    started_label = started_at.strftime("%Y-%m-%d %H:%M:%S")
    return (
        "AI Digest 每日自动更新已启动。\n\n"
        f"启动时间：{started_label}（北京时间）\n"
        "更新流程：\n"
        "1. 抓取 10 张线索 / 来店日报表\n"
        "2. 回填 NEV+ICE_xsai.xlsm 与 NEV+ICE_ldai.xlsm\n"
        "3. 重建 dashboard.json 与 dashboard.summary.json\n"
        "4. 执行过程中会持续显示当前进度与最终结果\n\n"
        "你可以立即点击“开始更新”，如果 2 分钟内未点击，系统会自动继续执行。"
    )


def build_waiting_status(seconds_remaining: int) -> str:
    return f"将在 {seconds_remaining} 秒后自动开始，你也可以立即点击“开始更新”。"


def build_skip_message(mode: str, existing_lock_details: str) -> str:
    mode_label = "弹窗模式" if mode == INTERACTIVE_MODE else "静默模式"
    if existing_lock_details:
        return f"检测到已有更新任务正在执行，当前 {mode_label} 本次跳过。当前锁信息：{existing_lock_details}"
    return f"检测到已有更新任务正在执行，当前 {mode_label} 本次跳过。"


def build_success_message(result: dict[str, object], started_at: datetime, finished_at: datetime, log_path: Path) -> str:
    business_date = str(result.get("businessDate") or "")
    runtime_dir = str(result.get("runtimeDir") or "")
    publish_status = str(result.get("publishStatus") or "disabled")
    publish_summary = {
        "disabled": "未启用",
        "success": "Git 推送成功，GitHub Pages 与 Cloudflare Pages 部署结果待确认",
        "no_changes": "没有新的发布文件，双站保持当前版本",
    }.get(publish_status, publish_status)
    dashboard_changed = "是" if bool(result.get("dashboardChanged")) else "否"
    summary_changed = "是" if bool(result.get("summaryChanged")) else "否"
    duration_seconds = int((finished_at - started_at).total_seconds())
    return (
        "AI Digest 每日自动更新已完成。\n\n"
        f"业务日期：{business_date}\n"
        f"开始时间：{started_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"结束时间：{finished_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"耗时：{duration_seconds} 秒\n"
        f"dashboard.json 有变更：{dashboard_changed}\n"
        f"dashboard.summary.json 有变更：{summary_changed}\n"
        f"发布状态：{publish_summary}\n"
        f"运行目录：{runtime_dir}\n"
        f"日志文件：{log_path}\n\n"
        f"窗口会在 {FINISH_AUTO_CLOSE_SECONDS} 秒后自动关闭。"
    )


def build_failure_message(
    started_at: datetime,
    finished_at: datetime,
    log_path: Path,
    error_text: str,
    *,
    secondary_update_pending: bool = False,
) -> str:
    duration_seconds = int((finished_at - started_at).total_seconds())
    headline = (
        "AI Digest 首次自动更新失败，已进入二次更新流程。"
        if secondary_update_pending
        else "AI Digest 每日自动更新失败。"
    )
    secondary_update_line = (
        "二次更新：09:20 将由 AI_Digest_Daily_Update_Silent 在后台自动执行。\n"
        if secondary_update_pending
        else ""
    )
    return (
        f"{headline}\n\n"
        f"开始时间：{started_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"结束时间：{finished_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"耗时：{duration_seconds} 秒\n"
        f"错误信息：{error_text}\n"
        f"{secondary_update_line}"
        f"日志文件：{log_path}\n\n"
        f"窗口会在 {FINISH_AUTO_CLOSE_SECONDS} 秒后自动关闭。"
    )


def infer_progress_update(message: str, current_progress: int) -> ProgressUpdate:
    progress = current_progress
    display_message = message
    for pattern, rule_progress, rule_message in PROGRESS_RULES:
        if pattern in message:
            progress = max(progress, rule_progress)
            display_message = rule_message
            break
    return ProgressUpdate(progress=progress, message=display_message)


class FileLogger:
    def __init__(self, log_path: Path, sink: Callable[[str], None] | None = None) -> None:
        self.log_path = log_path
        self.messages: list[str] = []
        self.sink = sink

    def __call__(self, message: str) -> None:
        timestamped = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
        self.messages.append(timestamped)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(timestamped + "\n")
        if self.sink is not None:
            self.sink(message)


def build_run_dir(started_at: datetime) -> Path:
    return SCHEDULED_RUNTIME_ROOT / started_at.strftime("%Y%m%d_%H%M%S_%f")


def build_lock_path() -> Path:
    return SCHEDULED_RUNTIME_ROOT / LOCK_FILENAME


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")


def completed_run_results(started_at: datetime, business_date: str) -> list[tuple[Path, dict[str, object]]]:
    run_date = started_at.date().isoformat()
    results: list[tuple[Path, dict[str, object]]] = []
    if not SCHEDULED_RUNTIME_ROOT.exists():
        return results
    for result_path in SCHEDULED_RUNTIME_ROOT.glob("*/result.json"):
        try:
            payload = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(payload, dict):
            continue
        if str(payload.get("businessDate") or "") != business_date:
            continue
        if str(payload.get("startedAt") or "")[:10] != run_date:
            continue
        results.append((result_path, payload))
    results.sort(
        key=lambda item: str(item[1].get("finishedAt") or item[1].get("startedAt") or ""),
        reverse=True,
    )
    return results


def lock_file_handle(handle) -> None:
    handle.seek(0)
    if msvcrt is not None:
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        return
    if fcntl is not None:  # pragma: no cover - non-Windows fallback
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return
    raise RuntimeError("当前平台不支持文件锁。")


def unlock_file_handle(handle) -> None:
    handle.seek(0)
    if msvcrt is not None:
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        return
    if fcntl is not None:  # pragma: no cover - non-Windows fallback
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        return
    raise RuntimeError("当前平台不支持文件锁。")


class ScheduledUpdateLock:
    def __init__(self, lock_path: Path) -> None:
        self.lock_path = lock_path
        self.handle = None

    def acquire(self, metadata: dict[str, object]) -> bool:
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        handle = self.lock_path.open("a+", encoding="utf-8", newline="\n")
        handle.seek(0, os.SEEK_END)
        if handle.tell() == 0:
            handle.write(" ")
            handle.flush()
        handle.seek(0)
        try:
            lock_file_handle(handle)
        except OSError:
            handle.close()
            return False
        self.handle = handle
        self.write_metadata(metadata)
        return True

    def write_metadata(self, metadata: dict[str, object]) -> None:
        if self.handle is None:
            return
        payload = json.dumps(metadata, ensure_ascii=False, indent=2)
        self.handle.seek(0)
        self.handle.write(payload + "\n")
        self.handle.truncate()
        self.handle.flush()

    def read_metadata(self) -> str:
        if not self.lock_path.exists():
            return ""
        try:
            return self.lock_path.read_text(encoding="utf-8").strip()
        except OSError:
            return ""

    def release(self) -> None:
        if self.handle is None:
            return
        try:
            unlock_file_handle(self.handle)
        finally:
            self.handle.close()
            self.handle = None


class NullProgressWindow:
    def __init__(self) -> None:
        self._start_event = threading.Event()
        self._start_event.set()

    def wait_for_start(self) -> None:
        self._start_event.wait()

    def start_running(self, *, auto_started: bool) -> None:
        pass

    def report_log(self, message: str) -> None:
        pass

    def finish_success(self, summary_text: str) -> None:
        pass

    def finish_error(self, summary_text: str) -> None:
        pass

    def run(self) -> None:
        pass


class ScheduledUpdateWindow:
    def __init__(
        self,
        *,
        started_at: datetime,
        show_start_message: bool,
        show_finish_message: bool,
        auto_start_seconds: int = AUTO_START_SECONDS,
        finish_auto_close_seconds: int = FINISH_AUTO_CLOSE_SECONDS,
    ) -> None:
        if tk is None or ttk is None:
            raise RuntimeError("当前 Python 环境缺少 tkinter，无法显示定时更新进度窗口。")

        self.show_start_message = show_start_message
        self.show_finish_message = show_finish_message
        self.auto_start_seconds = auto_start_seconds
        self.finish_auto_close_seconds = finish_auto_close_seconds
        self.start_deadline = started_at.timestamp() + auto_start_seconds
        self.start_message = build_start_message(started_at)
        self.started_running = False
        self.finished = False
        self.progress_value = 0
        self._finish_close_deadline: float | None = None
        self._start_event = threading.Event()
        self._updates: queue.Queue[tuple[str, str]] = queue.Queue()

        self.root = tk.Tk()
        self.root.title(WINDOW_TITLE)
        self.root.geometry("560x420")
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close_requested)

        self.header_var = tk.StringVar(value="AI Digest 每日自动更新")
        self.body_var = tk.StringVar(value=self.start_message if show_start_message else "AI Digest 每日自动更新已自动开始。")
        self.status_var = tk.StringVar(
            value=build_waiting_status(auto_start_seconds) if show_start_message else "正在准备执行更新任务。"
        )
        self.progress_label_var = tk.StringVar(value="尚未开始")
        self.footer_var = tk.StringVar(value="")

        container = ttk.Frame(self.root, padding=20)
        container.pack(fill="both", expand=True)

        ttk.Label(container, textvariable=self.header_var, font=("Microsoft YaHei UI", 15, "bold")).pack(anchor="w")
        ttk.Label(container, textvariable=self.body_var, wraplength=500, justify="left").pack(anchor="w", pady=(14, 12))
        ttk.Label(container, textvariable=self.status_var, wraplength=500, justify="left", foreground="#1f4e79").pack(
            anchor="w", pady=(0, 12)
        )

        self.progress_bar = ttk.Progressbar(container, mode="determinate", maximum=100, value=0, length=500)
        self.progress_label = ttk.Label(container, textvariable=self.progress_label_var)

        if not show_start_message:
            self._set_progress_widgets_visible(True)
            self.start_running(auto_started=False)
        else:
            self._set_progress_widgets_visible(False)

        button_bar = ttk.Frame(container)
        button_bar.pack(fill="x", pady=(18, 0))
        self.start_button = ttk.Button(button_bar, text="开始更新", command=self._start_by_click)
        self.start_button.pack(side="left")
        self.close_button = ttk.Button(button_bar, text="关闭", command=self._close_window)
        self.close_button.pack(side="right")
        self.close_button.pack_forget()

        ttk.Label(container, textvariable=self.footer_var, wraplength=500, justify="left", foreground="#666666").pack(
            anchor="w", pady=(16, 0)
        )

        self.root.after(200, self._drain_updates)
        if show_start_message:
            self.root.after(500, self._tick_start_countdown)
        self.root.after(200, self._focus_window)

    def _focus_window(self) -> None:
        try:
            self.root.lift()
            self.root.focus_force()
        except Exception:
            return

    def _set_progress_widgets_visible(self, visible: bool) -> None:
        if visible:
            self.progress_bar.pack(anchor="w", pady=(6, 4))
            self.progress_label.pack(anchor="w")
        else:
            self.progress_bar.pack_forget()
            self.progress_label.pack_forget()

    def _tick_start_countdown(self) -> None:
        if self.started_running or self.finished:
            return
        remaining = max(0, int(self.start_deadline - datetime.now().timestamp()))
        self.status_var.set(build_waiting_status(remaining))
        self.footer_var.set("若 2 分钟内未点击，系统会自动继续执行。")
        if remaining <= 0:
            self._start_execution(auto_started=True)
            return
        self.root.after(1000, self._tick_start_countdown)

    def _start_by_click(self) -> None:
        self._start_execution(auto_started=False)

    def _start_execution(self, *, auto_started: bool) -> None:
        if self.started_running:
            return
        self.started_running = True
        self._set_progress_widgets_visible(True)
        self.start_button.configure(state="disabled")
        self.progress_label_var.set("准备开始")
        self.start_running(auto_started=auto_started)
        self._start_event.set()

    def wait_for_start(self) -> None:
        self._start_event.wait()

    def start_running(self, *, auto_started: bool) -> None:
        self.progress_value = max(self.progress_value, 1)
        self.progress_bar.configure(value=self.progress_value)
        if auto_started:
            self.status_var.set("已超过 2 分钟未确认，系统已自动开始执行更新。")
        else:
            self.status_var.set("更新任务已开始执行，请保持窗口开启直到完成。")
        self.progress_label_var.set("当前进度：1%")
        self.footer_var.set("更新过程中窗口不会消失，完成后会在同一窗口展示结果。")

    def report_log(self, message: str) -> None:
        self._updates.put(("log", message))

    def finish_success(self, summary_text: str) -> None:
        self._updates.put(("success", summary_text))

    def finish_error(self, summary_text: str) -> None:
        self._updates.put(("error", summary_text))

    def _drain_updates(self) -> None:
        while True:
            try:
                kind, payload = self._updates.get_nowait()
            except queue.Empty:
                break
            if kind == "log":
                update = infer_progress_update(payload, self.progress_value)
                self.progress_value = update.progress
                self.progress_bar.configure(value=self.progress_value)
                self.status_var.set(update.message)
                self.progress_label_var.set(f"当前进度：{self.progress_value}%")
            elif kind == "success":
                self._finish(summary_text=payload, success=True)
            elif kind == "error":
                self._finish(summary_text=payload, success=False)
        if not self.finished:
            self.root.after(200, self._drain_updates)

    def _finish(self, *, summary_text: str, success: bool) -> None:
        self.finished = True
        self.progress_value = 100 if success else max(self.progress_value, 100)
        self.progress_bar.configure(value=self.progress_value)
        self.progress_label_var.set("当前进度：100%")
        self.status_var.set("更新已完成。" if success else "更新执行失败。")
        self.body_var.set(summary_text if self.show_finish_message else ("更新已完成。" if success else "更新执行失败。"))
        self.start_button.pack_forget()
        self.close_button.pack(side="right")
        if self.show_finish_message:
            self._finish_close_deadline = datetime.now().timestamp() + self.finish_auto_close_seconds
            self._tick_finish_countdown()
        else:
            self.root.after(300, self._close_window)

    def _tick_finish_countdown(self) -> None:
        if not self.finished or self._finish_close_deadline is None:
            return
        remaining = max(0, int(self._finish_close_deadline - datetime.now().timestamp()))
        self.footer_var.set(f"窗口会在 {remaining} 秒后自动关闭，你也可以手动关闭。")
        if remaining <= 0:
            self._close_window()
            return
        self.root.after(1000, self._tick_finish_countdown)

    def _on_close_requested(self) -> None:
        if not self.finished:
            self.footer_var.set("更新尚未完成，窗口暂不允许关闭。")
            return
        self._close_window()

    def _close_window(self) -> None:
        try:
            self.root.destroy()
        except Exception:
            return

    def run(self) -> None:
        self.root.mainloop()


def create_progress_window(
    *,
    started_at: datetime,
    mode: str,
    show_start_message: bool,
    show_finish_message: bool,
) -> ScheduledUpdateWindow | NullProgressWindow:
    if mode == SILENT_MODE or (not show_start_message and not show_finish_message):
        return NullProgressWindow()
    return ScheduledUpdateWindow(
        started_at=started_at,
        show_start_message=show_start_message,
        show_finish_message=show_finish_message,
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the daily AI Digest update with popup notifications.")
    parser.add_argument(
        "--mode",
        choices=(INTERACTIVE_MODE, SILENT_MODE),
        default=INTERACTIVE_MODE,
        help="运行模式：interactive 为登录态弹窗执行，silent 为未登录静默执行",
    )
    parser.add_argument("--business-date", default="", help="可选：覆盖业务日期，支持 YYYY-MM-DD / YYYYMMDD")
    parser.add_argument("--headed", action="store_true", help="启用有头模式，便于排查")
    parser.add_argument("--keep-runtime", action="store_true", help="保留抓取运行目录")
    parser.add_argument("--suppress-start-message", action="store_true", help="测试或静默场景下不显示启动提示窗口")
    parser.add_argument("--suppress-finish-message", action="store_true", help="测试或静默场景下不显示完成结果窗口")
    parser.add_argument("--auto-publish", action="store_true", help="Enable git commit/push after a successful scheduled update.")
    parser.add_argument("--publish-remote", default="origin", help="Git remote name used by auto publish.")
    parser.add_argument("--publish-branch", default="main", help="Git branch name used by auto publish.")
    parser.add_argument("--publish-commit-message", default="", help="Optional git commit message used by auto publish.")
    parser.add_argument(
        "--fallback-only",
        action="store_true",
        help="Only run the silent task when no successful scheduled update exists for today.",
    )
    return parser.parse_args(argv)


def resolve_message_visibility(
    mode: str,
    *,
    suppress_start_message: bool,
    suppress_finish_message: bool,
) -> tuple[bool, bool]:
    if mode == SILENT_MODE:
        return False, False
    return (not suppress_start_message, not suppress_finish_message)


def resolve_publish_commit_message(
    *,
    business_date: str,
    mode: str,
    explicit_message: str,
) -> str:
    return _resolve_publish_commit_message(
        business_date=business_date,
        mode=mode,
        explicit_message=explicit_message,
    )


def dashboard_targets_require_rebuild(
    target_config_path: Path = DASHBOARD_TARGETS_CONFIG,
    dashboard_path: Path = DASHBOARD_JSON_PATH,
    monthly_archive_dir: Path = MONTHLY_ARCHIVE_DIR,
) -> bool:
    try:
        target_payload = json.loads(target_config_path.read_text(encoding="utf-8"))
        dashboard_payload = json.loads(dashboard_path.read_text(encoding="utf-8"))
        report_month = str(dashboard_payload["meta"]["reportDate"])[:7]
        configured_targets = target_payload["validLeadsMonthlyTargets"]
    except (OSError, KeyError, TypeError, json.JSONDecodeError):
        return True
    if not isinstance(configured_targets, dict):
        return True
    expected_target = configured_targets.get(report_month)

    missing_target = object()
    def read_dashboard_target(payload: dict[str, object]) -> object:
        try:
            items = payload["dashboards"]["lead-control"]["sections"][0]["trend"]["summary"]["items"]
        except (KeyError, IndexError, TypeError):
            return missing_target
        if not isinstance(items, list):
            return missing_target
        for item in items:
            if isinstance(item, dict) and item.get("label") == "本月目标":
                return item.get("value")
        return missing_target

    if read_dashboard_target(dashboard_payload) != expected_target:
        return True

    archive_path = monthly_archive_dir / report_month / "dashboard.json"
    try:
        archive_payload = json.loads(archive_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return True
    return read_dashboard_target(archive_payload) != expected_target


def run_publish_step(
    *,
    business_date: str,
    mode: str,
    remote: str,
    branch: str,
    commit_message: str,
    log: Callable[[str], None],
    push_if_no_changes: bool = False,
) -> dict[str, str]:
    def publish_log(message: str) -> None:
        log(f"[publish] {message}")

    rebuild_required = dashboard_targets_require_rebuild()
    if rebuild_required:
        publish_log("检测到全车系有效线索目标尚未写入页面，发布前先重建 dashboard。")

    return publish_dashboard(
        repo_root=PROJECT_ROOT,
        remote=remote,
        branch=branch,
        commit_message=commit_message,
        business_date=business_date,
        mode=mode,
        skip_rebuild=not rebuild_required,
        push_if_no_changes=push_if_no_changes,
        log=publish_log,
    )


def run_scheduled_update(
    *,
    mode: str = INTERACTIVE_MODE,
    business_date_text: str = "",
    headless: bool = True,
    keep_runtime: bool = False,
    show_start_message: bool = True,
    show_finish_message: bool = True,
    auto_publish: bool = False,
    publish_remote: str = "origin",
    publish_branch: str = "main",
    publish_commit_message: str = "",
    fallback_only: bool = False,
) -> int:
    started_at = datetime.now()
    run_dir = build_run_dir(started_at)
    log_path = run_dir / "scheduled_update.log"
    logger = FileLogger(log_path)
    business_date = parse_business_date(business_date_text or None)
    result_holder: dict[str, object] = {"exit_code": 1}
    lock = ScheduledUpdateLock(build_lock_path())
    show_start_message, show_finish_message = resolve_message_visibility(
        mode,
        suppress_start_message=not show_start_message,
        suppress_finish_message=not show_finish_message,
    )

    write_json(
        run_dir / "run_meta.json",
        {
            "startedAt": started_at.isoformat(timespec="seconds"),
            "businessDate": format_business_date(business_date),
            "mode": mode,
            "headless": headless,
            "keepRuntime": keep_runtime,
            "showStartMessage": show_start_message,
            "showFinishMessage": show_finish_message,
            "autoPublish": auto_publish,
            "publishRemote": publish_remote,
            "publishBranch": publish_branch,
            "fallbackOnly": fallback_only,
        },
    )

    fallback_payload: dict[str, object] = {}
    primary_ice_export = None
    if mode == SILENT_MODE and fallback_only:
        previous_results = completed_run_results(started_at, format_business_date(business_date))
        successful_run = next(
            ((path, payload) for path, payload in previous_results if payload.get("status") == "success"),
            None,
        )
        if successful_run is not None:
            finished_at = datetime.now()
            source_path, source_payload = successful_run
            logger("检测到今天已有成功的自动更新，二次更新无需执行。")
            write_json(
                run_dir / "result.json",
                {
                    "status": "skipped",
                    "reason": "successful-run-already-completed",
                    "mode": mode,
                    "startedAt": started_at.isoformat(timespec="seconds"),
                    "finishedAt": finished_at.isoformat(timespec="seconds"),
                    "businessDate": format_business_date(business_date),
                    "fallbackOnly": True,
                    "successfulRunMode": source_payload.get("mode", ""),
                    "successfulRunResult": str(source_path),
                    "autoPublish": auto_publish,
                    "publishRemote": publish_remote,
                    "publishBranch": publish_branch,
                    "logPath": str(log_path),
                },
            )
            return 0

        failed_interactive_run = next(
            (
                (path, payload)
                for path, payload in previous_results
                if payload.get("mode") == INTERACTIVE_MODE and payload.get("status") == "error"
            ),
            None,
        )
        if failed_interactive_run is not None:
            receipt = failed_interactive_run[1].get("iceExport")
            if isinstance(receipt, dict):
                primary_ice_export = receipt
            logger("检测到首次自动更新失败，已进入二次更新（静默兜底）。")
            fallback_payload = {
                "fallbackOnly": True,
                "fallbackStage": "secondary",
                "fallbackReason": "interactive-run-failed",
                "primaryRunResult": str(failed_interactive_run[0]),
            }
        else:
            logger("未检测到今天成功的交互更新，静默兜底开始执行。")
            fallback_payload = {
                "fallbackOnly": True,
                "fallbackStage": "unattended",
                "fallbackReason": "successful-run-missing",
            }

    lock_metadata = {
        "mode": mode,
        "startedAt": started_at.isoformat(timespec="seconds"),
        "businessDate": format_business_date(business_date),
        "runDir": str(run_dir),
        "logPath": str(log_path),
    }
    if not lock.acquire(lock_metadata):
        finished_at = datetime.now()
        existing_lock_details = lock.read_metadata()
        skip_message = build_skip_message(mode, existing_lock_details)
        logger(skip_message)
        write_json(
            run_dir / "result.json",
            {
                "status": "skipped",
                "reason": "another-run-active",
                "mode": mode,
                "startedAt": started_at.isoformat(timespec="seconds"),
                "finishedAt": finished_at.isoformat(timespec="seconds"),
                "businessDate": format_business_date(business_date),
                "lockPath": str(build_lock_path()),
                "lockDetails": existing_lock_details,
                "autoPublish": auto_publish,
                "publishRemote": publish_remote,
                "publishBranch": publish_branch,
                **fallback_payload,
                "logPath": str(log_path),
            },
        )
        return 0

    progress_window = create_progress_window(
        started_at=started_at,
        mode=mode,
        show_start_message=show_start_message,
        show_finish_message=show_finish_message,
    )
    logger.sink = progress_window.report_log

    if not show_start_message:
        progress_window.start_running(auto_started=False)

    def worker() -> None:
        progress_window.wait_for_start()
        logger(f"定时更新任务启动，业务日期：{format_business_date(business_date)}")
        partial_result: dict[str, object] | None = None
        ice_export: dict = {}
        try:
            result = run_update(
                business_date=business_date,
                log=logger,
                headless=headless,
                keep_runtime=keep_runtime,
                record_ice_export=ice_export.update if mode == INTERACTIVE_MODE else None,
                primary_ice_export=primary_ice_export,
            )
            partial_result = result
            if auto_publish:
                publish_result = run_publish_step(
                    business_date=str(result.get("businessDate") or format_business_date(business_date)),
                    mode=mode,
                    remote=publish_remote,
                    branch=publish_branch,
                    commit_message=publish_commit_message,
                    log=logger,
                )
                result = {**result, **publish_result}
            else:
                result = {**result, "publishStatus": "disabled"}
        except Exception as exc:
            finished_at = datetime.now()
            error_text = str(exc)
            logger(f"定时更新任务失败：{error_text}")
            logger(traceback.format_exc().rstrip())
            publish_error_payload: dict[str, object] = {}
            if auto_publish and partial_result is not None:
                publish_error_payload = {
                    "publishStatus": "error",
                    "publishRemote": publish_remote,
                    "publishBranch": publish_branch,
                    "publishCommitMessage": resolve_publish_commit_message(
                        business_date=str(partial_result.get("businessDate") or format_business_date(business_date)),
                        mode=mode,
                        explicit_message=publish_commit_message,
                    ),
                }
                if isinstance(exc, PublishError):
                    publish_error_payload.update(
                        {
                            "publishPhase": exc.phase,
                            "publishExitCode": exc.exit_code,
                            "publishCommand": exc.command,
                            "publishErrorOutput": exc.output,
                        }
                    )
            write_json(
                run_dir / "result.json",
                {
                    "status": "error",
                    "mode": mode,
                    "startedAt": started_at.isoformat(timespec="seconds"),
                    "finishedAt": finished_at.isoformat(timespec="seconds"),
                    "businessDate": format_business_date(business_date),
                    "error": error_text,
                    **({"iceExport": ice_export} if ice_export and partial_result is None else {}),
                    "autoPublish": auto_publish,
                    "publishRemote": publish_remote,
                    "publishBranch": publish_branch,
                    **publish_error_payload,
                    **fallback_payload,
                    "logPath": str(log_path),
                },
            )
            failure_message = build_failure_message(
                started_at,
                finished_at,
                log_path,
                error_text,
                secondary_update_pending=mode == INTERACTIVE_MODE,
            )
            progress_window.finish_error(failure_message)
            result_holder["exit_code"] = 1
            return

        finished_at = datetime.now()
        logger("定时更新任务完成。")
        write_json(
            run_dir / "result.json",
            {
                "status": "success",
                "mode": mode,
                "startedAt": started_at.isoformat(timespec="seconds"),
                "finishedAt": finished_at.isoformat(timespec="seconds"),
                "businessDate": result.get("businessDate"),
                "runtimeDir": result.get("runtimeDir"),
                "dashboardChanged": bool(result.get("dashboardChanged")),
                "summaryChanged": bool(result.get("summaryChanged")),
                "publishStatus": result.get("publishStatus", "disabled"),
                "publishRemote": result.get("publishRemote", publish_remote if auto_publish else ""),
                "publishBranch": result.get("publishBranch", publish_branch if auto_publish else ""),
                "publishCommitMessage": result.get("publishCommitMessage", ""),
                "publishTarget": result.get("publishTarget", ""),
                "publishPagesUrl": result.get("publishPagesUrl", ""),
                "publishCloudflarePagesUrl": result.get("publishCloudflarePagesUrl", ""),
                **fallback_payload,
                "logPath": str(log_path),
            },
        )
        progress_window.finish_success(build_success_message(result, started_at, finished_at, log_path))
        result_holder["exit_code"] = 0

    worker_thread = threading.Thread(target=worker, daemon=True, name="scheduled-update-runner")
    worker_thread.start()
    try:
        progress_window.run()
        worker_thread.join()
        return int(result_holder["exit_code"])
    finally:
        lock.release()


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    show_start_message, show_finish_message = resolve_message_visibility(
        args.mode,
        suppress_start_message=args.suppress_start_message,
        suppress_finish_message=args.suppress_finish_message,
    )
    return run_scheduled_update(
        mode=args.mode,
        business_date_text=args.business_date,
        headless=not args.headed,
        keep_runtime=args.keep_runtime,
        show_start_message=show_start_message,
        show_finish_message=show_finish_message,
        auto_publish=args.auto_publish,
        publish_remote=args.publish_remote,
        publish_branch=args.publish_branch,
        publish_commit_message=args.publish_commit_message,
        fallback_only=args.fallback_only,
    )


if __name__ == "__main__":
    raise SystemExit(main())
