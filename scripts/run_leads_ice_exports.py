"""Export both national ICE periods directly from the E3S report page."""
from __future__ import annotations

import argparse
import errno
import os
import re
import subprocess
import sys
from calendar import monthrange
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4
from zipfile import BadZipFile

if __package__:
    from .ice_daily_files import read_export
else:
    from ice_daily_files import read_export


TARGET_REPORT_KEY = "ice_national_daily"
SAME_PERIOD_REPORT_KEY = "ice_national_daily_same_period"
REPORT_NAMES = {TARGET_REPORT_KEY: "全国按日ICE", SAME_PERIOD_REPORT_KEY: "全国按日ICE-同期"}
BROWSERS = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
)


def platform_executable() -> Path:
    return Path(os.environ["LOCALAPPDATA"]) / "Programs/FetchConfigPlatform/FetchConfigPlatform.exe"


def periods(day: date) -> dict[str, tuple[date, date]]:
    previous = day.replace(day=1) - timedelta(days=1)
    same = day.replace(year=day.year - 1, day=1)
    return {
        TARGET_REPORT_KEY: (previous.replace(day=1), day),
        SAME_PERIOD_REPORT_KEY: (same, same.replace(day=monthrange(same.year, same.month)[1])),
    }


def run_platform(cmd: list[str], base: Path) -> None:
    try:
        result = subprocess.run(
            cmd, cwd=base, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=1200, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("取数平台导出超过 20 分钟，请检查登录状态和网络。") from exc

    # Never forward raw platform logs, URLs or login details to the workbench.
    output = result.stdout.decode("utf-8", errors="replace")
    if re.search(r"\b403 (?:Client Error:\s*)?Forbidden\b|HTTP(?:/\d\.\d)? 403\b", output, re.I):
        raise PermissionError("取数平台内置报表请求被拒绝（HTTP 403），已停止，本次未回填。")
    if "WinError 5" in output:
        raise PermissionError("Windows 拒绝取数平台运行（WinError 5），请在已登录的桌面环境中运行。")
    if "PermissionError" in output:
        raise PermissionError("取数平台当前无权执行导出，请检查平台账号与本机目录权限。")
    if result.returncode:
        if "ManualVerificationRequired" in output or "人工验证" in output:
            raise PermissionError("取数平台需要人工验证，请在取数平台完成验证。")
        raise RuntimeError(f"取数平台导出 ICE 报表失败（退出码 {result.returncode}），请检查平台账号和网络。")


def native_export(folder: Path, day: date, end: date) -> Path:
    # Only the platform's native national report is valid, even for the comparison period.
    suffixes = {"", f"-{day:%m%d}", f"-{end:%m%d}"}
    candidates = [
        path for path in folder.glob("*.xlsx")
        if path.is_file() and not path.name.startswith("~$")
    ]
    if len(candidates) != 1:
        raise RuntimeError(f"取数平台未导出唯一的全国按日 ICE 报表，实际 {len(candidates)} 个文件。")
    path = candidates[0]
    if path.stem not in {name + suffix for name in ("全国按日ICE", "全国按日-ICE") for suffix in suffixes}:
        raise ValueError(f"取数平台返回了非预期报表 {path.name}。")
    return path


def resolve_browser(chrome_path: str | None) -> Path:
    browser = Path(chrome_path).resolve() if chrome_path else next((p for p in BROWSERS if p.is_file()), None)
    if not browser or not browser.is_file():
        raise FileNotFoundError("未找到桌面 Chrome 或 Edge，请用 --chrome-path 指定浏览器。")
    return browser


def export(day: date, keys: list[str], target: Path, headless: bool, chrome_path: str | None) -> None:
    exe = platform_executable()
    base = exe.parent / "_internal"
    runner = base / "主机厂交叉分析统计报表平台/getdata.py"
    for path in (exe, runner):
        if not path.is_file():
            raise FileNotFoundError(f"当前 Windows 用户缺少取数平台文件 {path}，请核对平台安装。")
    browser = resolve_browser(chrome_path)

    # The platform handles the report URL, filters, query, export and postprocessing.
    # Both periods use the same preset. Keep their identically named files apart.
    attempt = target.parent / f"platform-{uuid4().hex[:12]}"
    attempt.mkdir(parents=True)
    ranges = periods(day)
    command = [
        str(exe), "--internal-script", str(runner), "--report-key", TARGET_REPORT_KEY,
        "--business-date", day.isoformat(), "--export-date", date.today().isoformat(),
        "--headless" if headless else "--headed", "--credential-account", "dealer",
        "--chrome-path", str(browser), "--process-date-columns", "--output-dir", str(attempt),
    ]
    checked = []
    for key in keys:
        name = REPORT_NAMES[key]
        start, end = ranges[key]
        print(f"平台内置报表 · {name}  {start} 至 {end}", flush=True)
        try:
            run_platform([
                *command, "--start-date", start.isoformat(), "--end-date", end.isoformat(),
                "--output-folder-name", key,
            ], base)
            path = native_export(attempt / key, day, end)
            table = read_export(path, start, end)
        except PermissionError as exc:
            raise PermissionError(f"{name}（{start} 至 {end}）{exc}") from exc
        except (ValueError, BadZipFile) as exc:
            raise ValueError(f"{name} 校验失败，{exc}") from exc
        except RuntimeError as exc:
            raise RuntimeError(f"{name}（{start} 至 {end}）{exc}") from exc
        checked.append((path, f"{name}-{day:%m%d}.xlsx"))
        print(f"{name} 已核对 {len(table.days)} 天及 5 项合计", flush=True)
    target.mkdir(parents=True, exist_ok=True)
    for path, filename in checked:
        path.replace(target / filename)
        print(f"已导出 {filename}", flush=True)


def browser_export(day: date, keys: list[str], target: Path, headless: bool, chrome_path: str | None) -> None:
    if __package__:
        from .ice_daily_browser import export_browser
    else:
        from ice_daily_browser import export_browser
    browser = resolve_browser(chrome_path)
    attempt = target.parent / f"browser-{uuid4().hex[:12]}"
    attempt.mkdir(parents=True)
    ranges = periods(day)
    jobs = [(f"{REPORT_NAMES[key]}-{day:%m%d}.xlsx", *ranges[key]) for key in keys]
    export_browser(day, jobs, attempt, browser, headless)
    target.mkdir(parents=True, exist_ok=True)
    for filename, _, _ in jobs:
        (attempt / filename).replace(target / filename)
        print(f"已导出 {filename}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="通过 E3S 网页导出 ICE 全国按日与去年同期")
    parser.add_argument("--business-date", type=date.fromisoformat, default=date.today() - timedelta(days=1))
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parents[1] / ".runtime/ice")
    parser.add_argument("--output-folder-name")
    parser.add_argument("--report-keys", default=",".join(REPORT_NAMES))
    parser.add_argument("--chrome-path")
    parser.add_argument("--source", choices=("browser", "platform"), default="browser")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--headless", dest="headless", action="store_true", default=True)
    mode.add_argument("--headed", dest="headless", action="store_false")
    args = parser.parse_args()
    keys = [key.strip() for key in args.report_keys.split(",")]
    if len(keys) != len(set(keys)) or any(key not in REPORT_NAMES for key in keys):
        parser.error("请指定不重复的全国按日 ICE 报表 key。")
    folder = args.output_folder_name or f"数据源{args.business_date:%m%d}"
    try:
        run = browser_export if args.source == "browser" else export
        run(args.business_date, keys, args.output_dir.resolve() / folder, args.headless, args.chrome_path)
    except PermissionError as exc:
        print(str(exc), flush=True)
        return errno.EACCES
    except (OSError, RuntimeError, ValueError, KeyError) as exc:
        print(f"ICE 全国按日取数失败，{exc}", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
