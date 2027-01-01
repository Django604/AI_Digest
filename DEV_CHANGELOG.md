# DEV CHANGELOG

## 2026-08-20
- 需求 / 目标：将当前来店趋势与来店简报中的同期展示统一改为上期展示。
- 改动内容：来店趋势改用上月日数据和累计数据，移除当前展示中的同期 / 同比卡片、明细行和图例；来店简报仅保留本期与上期环比；来源说明更新为本期、上期共 4 张底表。底层同期工作表、线索同比逻辑和历史归档保留不变。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-08/`、`DEV_CHANGELOG.md`。
- 验证结果：来店专项测试通过，正式 dashboard 重建完成；全量单测 `120/120` 通过，Python 编译、前端脚本检查和 `git diff --check` 通过。
- 关联提交（如有）：待补充
- 备注：当前正式报表日期为 `2026-08-19`。

## 2026-08-17 11:01
- 需求 / 目标：排查今天自动更新未完成是否由上次修改未推送导致，修复可控问题并完成当天更新与 GitHub 推送。
- 改动内容：确认线上代码已同步，今天实际因 ICE 全国按日页面导航超时且底层导出器跳过失败报表后仍返回 `0`，导致既有任务级重试未触发；在每项抓取后增加预期 Excel 数量校验，使缺文件进入既有两次重试；将静默兜底默认延迟由 1 分钟改为 20 分钟，并重注册本机任务为 09:00 / 09:20。
- 涉及文件：`scripts/fetch_daily_data.py`、`scripts/register_daily_update_task.ps1`、`tests/test_fetch_daily_data.py`、`SCRIPTS.md`、`DEV_CHANGELOG.md`；本机 Windows 计划任务。
- 关键命令：读取 `.runtime/scheduled_update/20260817_090002_466743/`、`python -B -X utf8 -m unittest discover -s tests -v`、`powershell -ExecutionPolicy Bypass -File scripts/register_daily_update_task.ps1 -Time 09:00 -SilentDelayMinutes 20 -AutoPublish ...`。
- 验证结果：全量单测 `120/120` 通过，新增测试确认导出器返回 `0` 但 Excel 不完整时会重试；本机下次交互任务为 `2026-08-18 09:00`、静默任务为 `09:20`；附魔工作台已完成业务日期 `2026-08-16` 的更新与发布，远端数据提交为 `4c7d6b3`。
- 回滚方法：移除抓取后的 Excel 数量校验与对应测试，将 `SilentDelayMinutes` 恢复为 `1` 并重新注册计划任务。
- 关联提交（如有）：待补充
- 备注：今天失败不是上次代码未推送造成；手动兜底运行期间共享文件锁正确阻止了重复补跑。

## 2026-08-14 10:02
- 需求 / 目标：排查 2026 年 8 月 13 日、14 日上午 9 点自动更新失败原因。
- 改动内容：仅诊断并记录结果，未修改任务配置、抓取逻辑或页面数据。
- 涉及文件：`.runtime/scheduled_update/20260813_090002_406860/`、`.runtime/scheduled_update/20260814_090002_536303/`、`.runtime/daily_update/20260813_20260814-090005/`、`DEV_CHANGELOG.md`。
- 关键命令：`Get-ScheduledTaskInfo`、读取两日 `result.json` / `scheduled_update.log` / `report2_api_trace.json`、`git ls-remote origin refs/heads/main`。
- 验证结果：8 月 13 日取数、回填、重建与提交均成功，仅自动 `git push` 因 SSH 远端连接失败而报错，随后 09:32 附魔工作台已补推；8 月 14 日在 NEV 本期来店阶段失败，上游 FineReport 返回 `11300001`，其 SQL 无法解析表 `ods_orgcenter.t_usc_mdmn_db_base_dlr_info`，重试一次仍失败；两日 09:01 静默任务均因交互任务持锁而正常跳过。
- 回滚方法：删除本条诊断记录。
- 关联提交（如有）：待补充
- 备注：当前 GitHub SSH 已恢复，远端 `main` 为 `bb01175`；当前 dashboard 业务日期仍为 `2026-08-12`。需另行决定是否增强上游错误提示 / 延迟重试，或等待数据平台修复后重新执行更新。

## 2026-08-12 11:12
- 需求 / 目标：修正目标取值说明的展示位置，解决用户认为截图一未更新的问题，并重新发布到 GitHub。
- 改动内容：将全车系有效线索的 H2 目标说明从卡片底部移到指标文字末尾；NEV 的 GTM 目标说明继续显示在板块下方；同步更新测试、说明与 8 月页面产物。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`docs/data/dashboard.json`、`docs/data/monthly/2026-08/dashboard.json`、`DEV_CHANGELOG.md`。
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py ...`、`python -B -X utf8 -m unittest discover -s tests -v`、`node --check docs\assets\app.js`、`git diff --check`。
- 验证结果：全量单测 `119/119` 通过；全车系指标行以“（目标取值为 H2 穿透目标 8 月值）”结尾且不再生成底部 note，NEV 底部说明保持不变。
- 回滚方法：将全车系目标说明恢复为 note 字段，恢复对应测试、文档和页面产物。
- 关联提交（如有）：待补充
- 备注：上一版远端数据与截图中实际已有两条红字，本次按“截图一后面、截图二下面”的位置要求进一步纠正。

## 2026-08-12 10:58
- 需求 / 目标：在每日简报的全车系有效线索与 NEV 新增线索板块增加带当月月份的目标取值说明，并发布到 GitHub。
- 改动内容：将两块既有备注更新为“（目标取值为 H2 穿透目标 × 月值）”与“（目标取值为 GTM 输入的管控目标 × 月值）”，其中月份由报表日期动态生成；重建 live 与 2026 年 8 月归档。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-08/dashboard.json`、`DEV_CHANGELOG.md`。
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py ...`、`python -B -X utf8 -m unittest discover -s tests -v`、`node --check docs\assets\app.js`、`git diff --check`。
- 验证结果：全量单测 `119/119` 通过；live 与 8 月归档均显示“（目标取值为 H2 穿透目标 8 月值）”和“（目标取值为 GTM 输入的管控目标 8 月值）”。
- 回滚方法：恢复两条简报 note 文案、对应测试与说明，并还原本次生成的 live / 8 月归档数据。
- 关联提交（如有）：待补充
- 备注：后续每日自动更新和附魔工作台重建均复用同一生成器，跨月时说明月份会自动切换。

## 2026-08-09 21:46
- 需求 / 目标：修复每日简报与全车系有效线索趋势卡的累计环比不一致问题，并发布到 GitHub。
- 改动内容：将每日简报累计环比统一为本月截至报告日对比上月同日累计；本月日期超出上月天数时回退上月最后一天；趋势卡的上期累计序列在大小月边界沿用上月月末累计值，确保两处口径持续一致。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-08/dashboard.json`、`DEV_CHANGELOG.md`。
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py ... --report-date 2026-08-08`、`python -B -X utf8 -m unittest discover -s tests -v`、`python -B -X utf8 -m py_compile scripts\build_dashboard.py`、`git diff --check`。
- 验证结果：全量单测 `119/119` 通过；截至 `2026-08-08`，本月累计 `217,789`、上月同期累计 `145,067`，live 与 8 月归档中的每日简报和趋势卡累计环比均为 `50.1%`。
- 回滚方法：恢复有效线索简报的上期汇总与趋势累计序列逻辑、对应测试和文档，并还原本次生成的 live / 8 月归档数据。
- 关联提交（如有）：待补充
- 备注：原每日简报将本月前 8 天错误地与上月整月 `693,929` 对比，得到 `-68.6%`；趋势卡的同周期 `50.1%` 为正确口径。

## 2026-08-02 08:40
- 需求 / 目标：修复附魔工作台已保存 2026 年 8 月全车系有效线索目标 `661,677`，但独立推送后网页目标与达成率仍显示 `-` 的问题，并发布到 GitHub。
- 改动内容：独立发布前比较目标配置与 live / 当前月归档中的“本月目标”；任一页面产物未同步最新目标时自动先重建 dashboard，再提交推送；每日更新已生成一致产物时继续跳过重复重建；同步修正本机工作台发布提示并重建 8 月页面。
- 涉及文件：`scripts/scheduled_update_runner.py`、`tests/test_scheduled_update_runner.py`、`SCRIPTS.md`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-08/dashboard.json`、`DEV_CHANGELOG.md`；本机附魔工作台 `scripts/manual_fallback_service.py`。
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py ...`、`python -B -X utf8 -m unittest discover -s tests -v`、附魔工作台全量单测、`git diff --check`。
- 验证结果：AI_Digest 全量单测 `117/117`、附魔工作台全量单测 `39/39` 通过；8 月 live 与归档均显示本月目标 `661,677`、累计实绩 `27,781`、累计达成率 `4.2%`；重建前一致性检测为 `True`，重建后为 `False`。
- 回滚方法：移除目标配置与页面产物一致性检测及对应测试 / 文档，恢复本次生成的 8 月 dashboard，并还原工作台发布提示。
- 关联提交（如有）：待补充
- 备注：根因是 dashboard 在 `08:24` 生成，而目标配置在 `08:29` 保存并单独推送；旧发布链只提交配置，没有重建静态页面。

## 2026-08-01 21:03
- 需求 / 目标：同步 `NEV+ICE_xsai.xlsm` 中新录入的 2026 年 8 月车型目标到网页并发布到 GitHub，`2026款探陆` 不纳入本次目标更新。
- 改动内容：保留用户更新后的源工作簿，以 `2026-08-01` 为报告日重建 live dashboard、8 月月度归档及月份索引，将网页默认月份切换到 8 月；7 月历史归档保持不变。
- 涉及文件：`data/source/NEV+ICE_xsai.xlsm`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-08/dashboard.json`、`docs/data/monthly/2026-08/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py --workbook data\source\NEV+ICE_xsai.xlsm --arrival-workbook data\source\NEV+ICE_ldai.xlsm --out docs\data\dashboard.json --summary-out docs\data\dashboard.summary.json --report-date 2026-08-01`、`python -B -X utf8 -m unittest discover -s tests -v`、`git diff --check`
- 验证结果：全量单测 `115/115` 通过；8 月月目标为 NX8 `164,000`、N7 `68,950`、N6 `71,739`、天籁·鸿蒙座舱 `117,647`，四车合计 `422,336`；每个车型均包含 31 天目标，`2026款探陆` 目标继续为空；8 月页面未带入 7 月实绩。
- 回滚方法：恢复本次源工作簿、live dashboard、8 月归档、月份索引并删除本条日志。
- 关联提交（如有）：待补充
- 备注：后续每日自动更新会继续从已提交的源工作簿读取这组 8 月目标。

## 2026-08-01 08:36
- 需求 / 目标：修复本月有 31 日而上月没有对应日期时，全车系来店上期数据与环比显示为 `-` 的问题，并发布到 GitHub。
- 改动内容：来店月环比的当日对比日期在超出上月天数时回退到上月最后一天；累计上期序列按实际日期去重，确保全月累计只计算一次上月月末数据；同步更新每日简报、live dashboard 与 2026 年 7 月归档。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-07/dashboard.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py --workbook data\source\NEV+ICE_xsai.xlsm --arrival-workbook data\source\NEV+ICE_ldai.xlsm --out docs\data\dashboard.json --summary-out docs\data\dashboard.summary.json`、`python -B -X utf8 -m unittest discover -s tests -v`、`git diff --check`
- 验证结果：全量单测 `115/115` 通过；截至 `2026-07-31`，累计上期来店为 `107,646`、累计环比为 `-21.6%`，当日上期来店回退为 `7,184`、当日环比为 `-36.1%`；NEV / ICE 环比同步恢复。
- 回滚方法：移除来店上期月末回退及累计日期去重逻辑、对应测试与文档，并恢复本次生成的 live / 7 月归档数据。
- 关联提交（如有）：待补充
- 备注：源工作簿未修改；每日自动更新、附魔工作台和 GitHub Pages 重建均复用本次修复后的构建器。

## 2026-07-31 16:50
- 需求 / 目标：调整每日简报指标排版，使“全车系有效线索”的同比与环比、“2026 款探陆线索”的当日实绩与当日达成率分别从第二行完整显示，并发布到 GitHub。
- 改动内容：按简报板块类型配置换行标记，仅在 `valid-leads` 的“；同比”和 `new-pathfinder` 的“；当日”处分行；为第二行增加不拆分样式，其他板块与原始数据保持不变。
- 涉及文件：`docs/assets/app.js`、`docs/assets/styles.css`、`tests/test_public_entry.py`、`DEV_CHANGELOG.md`
- 关键命令：`node --check docs\assets\app.js`、`python -B -X utf8 -m unittest discover -s tests -v`、Playwright 多视口页面验证、`git diff --check`
- 验证结果：全量单测 `113/113` 通过；在 `375px`、`768px`、`1024px`、`1440px` 视口下，两个指定指标组均完整显示在第二行、位于卡片内部且页面无横向滚动。
- 回滚方法：移除简报板块换行标记映射、第二行包裹与对应 CSS / 测试，并删除本条日志。
- 关联提交（如有）：待补充
- 备注：正式页面地址为 `https://django604.github.io/AI_Digest/`。

## 2026-07-31 15:41
- 需求 / 目标：修复慢网络下 NEV 全国按日页面尚未完成 FineReport 参数初始化就超时，导致手动兜底与每日任务连续失败的问题。
- 改动内容：将 NEV 全国按日任务的参数上下文等待上限从默认 `10000ms` 提高到 `30000ms`；继续使用 fast bootstrap，检测到稳定的 `sessionid + load/content` 后提前继续；补充任务参数测试与说明。
- 涉及文件：`scripts/fetch_daily_data.py`、`tests/test_fetch_daily_data.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 -m unittest discover -s tests -v`、对比成功 / 失败 NEV bootstrap trace。
- 验证结果：全量单测 `112/112` 通过；失败 trace 停在 `i18n/template`，成功 trace 随后出现 `design/config`、`para/config`、`load/content`，等待参数已按该差异延长；工作台当前空闲。
- 回滚方法：移除 NEV 任务的 `--capture-wait-ms 30000` 参数、对应测试、文档和本条日志。
- 关联提交（如有）：待补充
- 备注：本次未代替用户触发新的真实更新，需推送后由用户再次点击验证。

## 2026-07-31 15:00
- 需求 / 目标：修复手动兜底更新已成功导出 NEV / ICE 上期来店、但因导出日期后缀协议不同而误报缺少结果的问题。
- 改动内容：仅为 `NEV上期来店` 与 `ICE上期来店` 开启周期后缀兼容；优先匹配本次业务日，精确文件不存在时接受当前任务目录内唯一的四位日期后缀文件，多个候选时明确报错；其他报表继续严格匹配业务日。
- 涉及文件：`scripts/fetch_daily_data.py`、`tests/test_fetch_daily_data.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 -m unittest discover -s tests -v`、基于 `.runtime/daily_update/20260730_20260731-142452` 回放 NEV / ICE 上期导出文件匹配。
- 验证结果：全量单测 `112/112` 通过；真实目录回放中 NEV 命中 `NEV上期-0630.xlsx`，ICE 精确命中 `来店上期-0730.xlsx`；两套命名方式均可用且歧义候选会被拒绝。
- 回滚方法：移除 `allow_period_suffix` 映射标记、周期后缀候选逻辑及对应测试、文档和本条日志。
- 关联提交（如有）：待补充
- 备注：本次未代替用户再次触发真实手动兜底更新。

## 2026-07-31 14:22
- 需求 / 目标：修复附魔工作台手动兜底更新抓取线索同期表时不识别去年同期日期规则的问题，并让用户自行重新点击验证。
- 改动内容：在 NEV / ICE 线索导出包装器内扩展 `same_month_last_year_first_day` 与 `same_day_last_year`，保留底层既有日期规则的原解析逻辑，并兼容闰日向去年 `2 月 28 日` 对齐；补充专项测试与脚本文档。
- 涉及文件：`scripts/run_leads_nev_exports.py`、`scripts/run_leads_ice_exports.py`、`tests/test_run_leads_nev_exports.py`、`tests/test_run_leads_ice_exports.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 -m unittest discover -s tests -v`、分别加载本机 NEV / ICE 真实 `report_fetcher.models` 并调用 `build_report_config()` 校验同期日期。
- 验证结果：全量单测 `110/110` 通过；NEV / ICE 均将 `2026-07-30` 解析为 `2025-07-01 ~ 2025-07-30`，将 `2024-02-29` 解析为 `2023-02-01 ~ 2023-02-28`；附魔工作台在线且无运行中任务。
- 回滚方法：移除两个包装器的日期 resolver 补丁及对应测试、文档和本条日志。
- 关联提交（如有）：待补充
- 备注：本次未代替用户触发真实手动兜底更新，页面保留的错误信息来自修复前的失败记录。

## 2026-07-15 00:00
- 需求 / 目标：支持附魔工作台在不刷新数据的情况下单独执行 GitHub 推送，并可补推已提交但尚未上传的本地提交。
- 改动内容：为 `publish_dashboard()` 与 `run_publish_step()` 增加默认关闭的 `push_if_no_changes` 参数；抽取统一 push / 中断重试逻辑；独立推送启用该参数后，无发布文件变更时仍执行 `git push`，原更新后自动发布行为保持不变；补充单测和脚本文档。
- 涉及文件：`scripts/dashboard_publish.py`、`scripts/scheduled_update_runner.py`、`tests/test_dashboard_publish.py`、`tests/test_scheduled_update_runner.py`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 -m unittest tests.test_dashboard_publish tests.test_scheduled_update_runner -v`。
- 验证结果：相关单测 `21/21` 通过；默认调用断言 `push_if_no_changes=False`，独立模式无变更时断言实际调用 `git push origin HEAD:main`。
- 回滚方法：移除 `push_if_no_changes` 参数与无变更 push 分支，恢复内联 push 逻辑，并回退测试、文档和本条日志。
- 关联提交（如有）：待补充
- 备注：未执行真实 GitHub 推送验证，避免测试过程产生外部仓库变更。

## 2026-07-04 11:59
- 需求 / 目标：修复手动更新成功后主网页仍读取旧月度归档，导致页面没有展示新数据的问题，并完成验证。
- 改动内容：更新 `scripts/fetch_daily_data.py`，让手动/定时更新在重建 live `dashboard.json` 后同步写入当前月份归档与 `docs/data/monthly/index.json`；补充 `tests/test_fetch_daily_data.py` 覆盖归档写入；基于当前 `2026-07-03` live 数据刷新 7 月归档。
- 涉及文件：`scripts/fetch_daily_data.py`、`tests/test_fetch_daily_data.py`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-07/dashboard.json`、`docs/data/monthly/2026-07/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py --workbook data\source\NEV+ICE_xsai.xlsm --arrival-workbook data\source\NEV+ICE_ldai.xlsx --out docs\data\dashboard.json --summary-out docs\data\dashboard.summary.json`、`python -B -X utf8 -m unittest tests.test_fetch_daily_data tests.test_build_dashboard -v`、`python -B -X utf8 -m py_compile scripts\fetch_daily_data.py scripts\build_dashboard.py scripts\dashboard_publish.py`、`node --check docs\assets\app.js`
- 验证结果：live summary、`docs/data/monthly/2026-07/dashboard.summary.json` 与 `docs/data/monthly/index.json` 均更新为 `reportDate=2026-07-03`；相关单测 `24/24` 通过，Python 编译与前端语法检查通过。
- 回滚方法：回退本次代码改动、测试改动、7 月归档数据、月度索引、dashboard summary 与本条记录。
- 关联提交（如有）：待补充
- 备注：本次修复的是“live 更新”和“页面默认月归档入口”之间的数据不同步。

## 2026-07-04 11:56
- 需求 / 目标：排查 GitHub Actions `Deploy Dashboard To Pages` 中 `build` 成功但 `deploy` 失败的原因。
- 改动内容：未修改业务逻辑；核对本地 workflow 配置、GitHub run #176 页面状态与 deploy annotations。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Get-Content .github\workflows\deploy-pages.yml`、`git log -5 --oneline --decorate`、浏览 GitHub Actions run #176。
- 验证结果：run #176 的 `build` job 成功，`deploy` job 失败；GitHub annotation 为 `Deployment failed, try again later.`，`Node.js 20 actions are deprecated` 为 warning，不是本次失败根因。
- 回滚方法：删除本条诊断记录。
- 关联提交（如有）：待补充
- 备注：本次失败属于 GitHub Pages deploy 阶段服务端/临时部署失败，和 dashboard 构建产物无直接关系。

## 2026-07-04 11:53
- 需求 / 目标：排查“手动更新显示成功，但页面没有展示新数据”的原因。
- 改动内容：未修改业务逻辑；核对最新手动更新运行结果、dashboard 摘要、月度归档索引、前端加载路径与最新 Git 提交。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Get-Content .runtime\scheduled_update\20260704_114454_225508\result.json`、`Get-Content docs\data\dashboard.summary.json`、`Get-Content docs\data\monthly\2026-07\dashboard.summary.json`、`git show --name-status --oneline 9920cdd`
- 验证结果：live `docs/data/dashboard.json` 已更新到 `reportDate=2026-07-03` 并由提交 `9920cdd` 推送；但 `docs/data/monthly/2026-07/dashboard.json` 与 `monthly/index.json` 仍停在 `reportDate=2026-07-01`，前端默认读取 `latestMonth=2026-07` 对应的月归档，导致页面看起来没有新数据。
- 回滚方法：删除本条诊断记录。
- 关联提交（如有）：待补充
- 备注：最新一条静默任务结果为 `skipped / another-run-active`，真正完成并发布的是并行的 `manual-workbench` 流程。

## 2026-07-02 10:35
- 需求 / 目标：同步用户在源工作簿中更新后的 2026 年 7 月四车分日目标，并发布到 GitHub。
- 改动内容：基于已更新的 `data/source/NEV+ICE_xsai.xlsm` 重建 `docs/data/dashboard.json`、`docs/data/dashboard.summary.json` 与 `docs/data/monthly/2026-07/` 归档数据；同步更新 `docs/data/monthly/index.json`，将 `latestMonth` 指向 `2026-07`。
- 涉及文件：`data/source/NEV+ICE_xsai.xlsm`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-07/dashboard.json`、`docs/data/monthly/2026-07/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py --workbook data\source\NEV+ICE_xsai.xlsm --arrival-workbook data\source\NEV+ICE_ldai.xlsx --out docs\data\dashboard.json --summary-out docs\data\dashboard.summary.json`、`python -B -X utf8 -m unittest tests.test_build_dashboard -v`、`python -B -X utf8 -m py_compile scripts\build_dashboard.py scripts\dashboard_publish.py`
- 验证结果：`reportDate=2026-07-01`，7 月四车目标已写入当前 dashboard 与 7 月归档；NEV 总盘月目标 `430,367`，其中 NX8 `192,308`、N7 `69,048`、N6 `74,074`、天籁·鸿蒙座舱 `94,937`；`tests.test_build_dashboard` 共 `18/18` 通过，脚本编译检查通过。
- 回滚方法：回退上述源工作簿、dashboard JSON、7 月归档 JSON、月度索引与本条记录，或恢复到上一提交。
- 关联提交（如有）：待补充
- 备注：本次未修改代码，目标来自用户更新后的源工作簿。

## 2026-07-01 10:49
- 需求 / 目标：同步用户在源工作簿中更新后的 2026 年 6 月 N7 分日目标，总目标为 `75,000`，并发布到 GitHub。
- 改动内容：基于已更新的 `data/source/NEV+ICE_xsai.xlsm` 重建 `docs/data/dashboard.json`、`docs/data/dashboard.summary.json` 与 `docs/data/monthly/2026-06/` 归档数据；同步更新 `docs/data/monthly/index.json`。
- 涉及文件：`data/source/NEV+ICE_xsai.xlsm`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-06/dashboard.json`、`docs/data/monthly/2026-06/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py --workbook data\source\NEV+ICE_xsai.xlsm --arrival-workbook data\source\NEV+ICE_ldai.xlsx --out docs\data\dashboard.json --summary-out docs\data\dashboard.summary.json`、`python -B -X utf8 -m unittest tests.test_build_dashboard -v`、`python -B -X utf8 -m py_compile scripts\build_dashboard.py scripts\dashboard_publish.py`
- 验证结果：当前 dashboard 与 6 月归档中的 N7 6 月分日目标序列合计均为 `75,000`，累计目标末值为 `75,000`；截至 `2026-06-30`，N7 累计实绩 `67,032`，累计达成率 `89.4%`，当日目标 `2,557`；`tests.test_build_dashboard` 共 `18/18` 通过，脚本编译检查通过。
- 回滚方法：回退上述源工作簿、dashboard JSON、月度归档 JSON、index 与本条记录，或恢复到上一提交。
- 关联提交（如有）：待补充
- 备注：本次未修改代码，目标来自用户更新后的源工作簿；分日目标同步为 `1496,1496,1498,1498,1498,3500,3500,1950,1950,1950,1950,1950,4050,4050,1950,4050,1950,1950,4050,4050,4050,1498,1498,1499,1499,1951,4052,4055,2005,2557`。

## 2026-06-10 10:15
- 需求 / 目标：重新更新今天这批 AI_Digest 日报数据，按当前日期默认口径取业务日 `2026-06-09` 并发布到 GitHub。
- 改动内容：执行完整取数流程，生成并回填 `全国按日-0609.xlsx`、`全国按日ICE-0609.xlsx`、`十五代轩逸按日-0609.xlsx`、`NEV本期-0609.xlsx`、`NEV同期-0609.xlsx`、`来店本期-0609.xlsx`、`来店同期-0609.xlsx`；更新两本源工作簿、live dashboard、6 月归档与月度索引。
- 涉及文件：`data/source/NEV+ICE_xsai.xlsm`、`data/source/NEV+ICE_ldai.xlsx`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-06/dashboard.json`、`docs/data/monthly/2026-06/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 scripts\fetch_daily_data.py --business-date 2026-06-09 --keep-runtime --max-attempts 2`、`python -X utf8 scripts\build_dashboard.py ...`、`python -X utf8 -m unittest tests.test_build_dashboard tests.test_fetch_daily_data tests.test_run_leads_nev_exports -v`
- 验证结果：完整取数流程成功，7 张导出均生成并回填；live 与 `docs/data/monthly/2026-06/` 均更新为 `reportDate=2026-06-09`；NEV 全国按日真实 trace 确认 `营业状态=[]`；相关单测 `26/26` 通过。
- 回滚方法：回退上述源工作簿、dashboard JSON、月度归档 JSON、index 与本条记录，或恢复到上一提交。
- 关联提交（如有）：待补充
- 备注：运行目录保留在 `.runtime/daily_update/20260609_20260610-100711` 便于追溯。

## 2026-06-10 00:00
- 需求 / 目标：修复 `NEV+ICE_xsai` 全国按日 NEV 取数时 FineReport 平台新增默认 `营业店` 条件导致口径被筛窄的问题，并发布到 GitHub。
- 改动内容：新增 `scripts/run_leads_nev_exports.py` 作为 NEV 线索取数包装器，运行时仅对 `national_daily` 注入 `营业状态: []` 与标签参数；更新 `scripts/fetch_daily_data.py` 将 `NEV 全国按日` 切到该包装器；补充单测与脚本说明。
- 涉及文件：`scripts/run_leads_nev_exports.py`、`scripts/fetch_daily_data.py`、`tests/test_run_leads_nev_exports.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m py_compile scripts\fetch_daily_data.py scripts\run_leads_nev_exports.py`、`python -X utf8 -m unittest tests.test_run_leads_nev_exports tests.test_fetch_daily_data -v`、参数抽样脚本验证 `营业状态=[]`
- 验证结果：相关单测 `8/8` 通过；抽样生成的 FineReport prepare 参数包含 `营业状态: []`、`营业状态-名称: 营业状态：`，业务日 `2026-06-09` 日期范围解析为 `2026-05-01 ~ 2026-06-09 23:59:59`。
- 回滚方法：将 `NEV 全国按日` 任务恢复为直接调用 `../日报取数平台/日报线索NEV源/getdata.py`，删除新增包装器、测试、说明与本条记录。
- 关联提交（如有）：待补充
- 备注：本次修的是平台默认筛选值，不是原脚本主动传了 `营业店`。

## 2026-06-05 09:20
- 需求 / 目标：同步源工作簿中更新后的 2026 年 6 月 NX8 分日目标到网页 dashboard，并发布到 GitHub。
- 改动内容：基于更新后的 `data/source/NEV+ICE_xsai.xlsm` 重建 `docs/data/dashboard.json`、`docs/data/dashboard.summary.json` 与 `docs/data/monthly/2026-06/` 归档数据；同步更新 `docs/data/monthly/index.json`。
- 涉及文件：`data/source/NEV+ICE_xsai.xlsm`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-06/dashboard.json`、`docs/data/monthly/2026-06/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py ...`、`python -B -X utf8 -m py_compile scripts\build_dashboard.py`、`python -B -X utf8 -m unittest discover -s tests -v`
- 验证结果：NX8 6 月目标已进入当前 dashboard 与 6 月归档；6/4 当日目标 `6,168`，截至 6/4 累计目标 `24,665`，6 月目标合计 `267,500`。
- 回滚方法：回退本条涉及的源工作簿、dashboard JSON、月度归档 JSON、index 与本条记录。
- 关联提交（如有）：待补充
- 备注：本次未修改代码，目标来自用户更新后的源工作簿。

## 2026-06-05 09:10
- 需求 / 目标：在 6 月十五代轩逸分日目标发布后，同步本机静默更新产生的 2026-06-04 最新源数据与网页产物。
- 改动内容：基于当前 `data/source/NEV+ICE_xsai.xlsm` 与 `data/source/NEV+ICE_ldai.xlsx` 重新构建 dashboard、summary 与 6 月归档，确保 6/4 页面继续使用新增的十五代轩逸 6 月目标 override。
- 涉及文件：`data/source/NEV+ICE_xsai.xlsm`、`data/source/NEV+ICE_ldai.xlsx`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-06/dashboard.json`、`docs/data/monthly/2026-06/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py ...`、`python -B -X utf8 -m py_compile scripts\build_dashboard.py`
- 验证结果：6/4 当前 dashboard 与 6 月归档的十五代轩逸目标序列均匹配截图；截至 6/4 累计目标 `4,633`，当日目标 `1,159`，月目标合计 `36,472`。
- 回滚方法：回退本条涉及的源工作簿、dashboard JSON、月度归档 JSON、index 与本条记录。
- 关联提交（如有）：待补充
- 备注：第一次提交推送后，本机静默更新写入了 6/4 源数据并生成了未带目标的本地 dashboard；本条用于把最新源数据重新套用目标 override 后发布。

## 2026-06-05 00:00
- 需求 / 目标：同步 2026 年 6 月十五代轩逸分日目标到网页 dashboard，并发布到 GitHub。
- 改动内容：更新 `scripts/build_dashboard.py` 中 `(2026, 6)` 十五代轩逸目标 override；基于现有源工作簿重建 `docs/data/dashboard.json`、`docs/data/dashboard.summary.json` 与 `docs/data/monthly/2026-06/` 归档数据。
- 涉及文件：`scripts/build_dashboard.py`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-06/dashboard.json`、`docs/data/monthly/2026-06/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py ...`、`python -B -X utf8 -m py_compile scripts\build_dashboard.py`、`python -B -X utf8 -m unittest discover -s tests -v`
- 验证结果：十五代轩逸 6 月分日目标已更新为截图序列，6/1-6/30 合计 `36,472`；截至 6/3 累计目标 `3,474`，当日目标 `1,158`；当前 dashboard 与 6 月归档目标序列一致。
- 回滚方法：移除 `scripts/build_dashboard.py` 中 `(2026, 6)` override，并回退本次重建的 dashboard JSON、月度归档 JSON、index 与本条记录。
- 关联提交（如有）：待补充
- 备注：本次未修改源工作簿，仅同步网页生成逻辑和静态产物。

## 2026-06-02 14:18
- 需求 / 目标：同步用户更新后的 6 月线索目标，并发布到 GitHub。
- 改动内容：基于已更新的 `data/source/NEV+ICE_xsai.xlsm` 重建 `docs/data/dashboard.json`、`docs/data/dashboard.summary.json` 与 `docs/data/monthly/2026-06/` 月度归档；将 `docs/data/monthly/index.json` 中 6 月入口从空白占位恢复为真实 `2026-06-01` 数据入口。
- 涉及文件：`data/source/NEV+ICE_xsai.xlsm`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-06/dashboard.json`、`docs/data/monthly/2026-06/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts\build_dashboard.py ...`、`python -B -X utf8 -m unittest discover -s tests -v`、`python -B -X utf8 -m py_compile ...`、`node --check docs\assets\app.js`、`python -B -X utf8 scripts\dashboard_publish.py --skip-rebuild --allow-existing-staged ...`
- 验证结果：6 月归档 `blankMonth` 已移除，`latestMonth=2026-06` 且 6 月入口指向 `./data/monthly/2026-06/dashboard.json`；`docs/data/monthly/2026-06/dashboard.summary.json` 记录的源工作簿更新时间为 `2026-06-02T14:04:05`；NEV 总盘 6 月 1 日目标为 `10091`，N7 为 `1919`，N6 为 `4311`，天籁·鸿蒙座舱为 `3861`；全量单测 `66/66` 通过，Python 编译与前端脚本语法检查通过。
- 回滚方法：回退上述数据产物与源工作簿到发布前状态，恢复 `docs/data/monthly/2026-06/` 为空白占位归档，并删除本条记录。
- 关联提交（如有）：待补充
- 备注：工作区中存在未跟踪的 `.codex/`、`mockups/`、演示脚本和临时测试目录，本次未纳入提交。

## 2026-06-01 19:45
- 需求 / 目标：修复切换到 `2026-06` 后仍展示 `2026-05-31` 数据的问题，并发布到 GitHub。
- 改动内容：更新 `scripts/serve_dashboard.py`，月初归档开启新月份时生成 `docs/data/monthly/YYYY-MM/` 空白 dashboard/summary，并让新月份入口指向空白归档；更新 `docs/assets/app.js`，默认当前月加载优先使用月度索引入口；生成当前 `2026-06` 空白归档数据；更新 `tests/test_serve_dashboard.py` 与 `SCRIPTS.md`。
- 涉及文件：`scripts/serve_dashboard.py`、`docs/assets/app.js`、`docs/data/monthly/index.json`、`docs/data/monthly/2026-06/dashboard.json`、`docs/data/monthly/2026-06/dashboard.summary.json`、`tests/test_serve_dashboard.py`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 -m py_compile ...`、`node --check docs\assets\app.js`、`archive_current_dashboard_month()`、`python -B -X utf8 -m unittest tests.test_serve_dashboard -v`
- 验证结果：`2026-06` 入口已指向 `./data/monthly/2026-06/dashboard.json`；空白 dashboard 的标题/日期列为 6 月，实绩与图表序列为空值；未扫到 `05.31`、`5月` 或 5 月实绩数字残留；`tests.test_serve_dashboard` 13 项通过。
- 回滚方法：回退上述文件并删除 `docs/data/monthly/2026-06/` 空白归档目录，恢复 `monthly/index.json` 的 6 月入口指向策略，并删除本条记录。
- 关联提交（如有）：待补充
- 备注：此前仅修正了月份导航状态，没有修正 6 月入口的数据源指向；本次补齐数据源层修复。

## 2026-06-01 19:25
- 需求 / 目标：修复月度切换中 `6 月` 出现但切换后仍被显示为 `5 月` 的首日归档边界问题。
- 改动内容：更新 `docs/assets/app.js`，启动时先加载月度索引再加载 dashboard；导航月份优先使用 `monthly/index.json` 的 `latestMonth` 或用户请求月份，不再单纯从 `dashboard.json` 的 `meta.reportDate` 反推，避免 `2026-06` live 面板因日报业务日期 `2026-05-31` 被误判为 `2026-05`。
- 涉及文件：`docs/assets/app.js`、`DEV_CHANGELOG.md`
- 关键命令：`node --check docs\assets\app.js`
- 验证结果：前端脚本语法检查通过；当前 `docs/data/monthly/index.json` 已包含 `latestMonth=2026-06` 与 `liveSourceMonth=true` 的 6 月入口。
- 回滚方法：回退 `docs/assets/app.js` 中本次月份索引加载顺序和月份状态判定调整，并删除本条记录。
- 关联提交（如有）：待补充
- 备注：无需等到 2026-06-02；这是前端导航月份与业务报表日期混用导致的问题。

## 2026-06-01 12:40
- 需求 / 目标：继续收口静态页月度归档迁移，确认 AI_Digest 静态页面不再保留写入型归档入口。
- 改动内容：清理 `SCRIPTS.md` 中残留的旧 `/api/archive-current-month`、本机页面手动更新和旧发布脚本说明，统一改为附魔工作台负责手动兜底与月度归档发布。
- 涉及文件：`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`node --check docs\assets\app.js`、`python -B -X utf8 -m py_compile scripts\serve_dashboard.py scripts\dashboard_publish.py tests\test_dashboard_publish.py`、`python -B -X utf8 -m unittest discover -s tests -v`、`rg -n "archive-current-month|month-archive-button|monthArchive|保存当前月为历史数据" docs`
- 验证结果：前端脚本语法检查通过；Python 编译检查通过；全量单测 `66/66` 通过；静态 `docs/` 目录中无归档写入入口残留。
- 回滚方法：回退本次 `SCRIPTS.md` 文档修订，并删除本条记录。
- 关联提交（如有）：待补充
- 备注：首次 `py_compile` 因 Windows 拒绝覆盖 `tests/__pycache__` 中的 `.pyc` 失败，改用 `python -B` 禁止写字节码后通过。

## 2026-06-01 10:30
- 需求 / 目标：移除 AI_Digest 页面中已迁移到附魔工作台的手动兜底更新入口，并在“切换年月”区域增加保存当前月为历史数据的按钮；保存时复用既有 4 月月度归档结构，若源数据更新时间为每月首日则开启新月份入口；完成后推送到 GitHub。
- 改动内容：更新 `docs/index.html` 移除 `数据更新` 区块并新增 `保存当前月为历史数据` 按钮；更新 `docs/assets/app.js` 接入 `/api/archive-current-month`，支持读取 `monthly/index.json` 中自定义 `dashboardPath`；更新 `docs/assets/styles.css` 补充归档按钮样式；更新 `scripts/serve_dashboard.py` 新增当前月归档 API、月份索引首日开新入口逻辑，并保留旧更新 API 的迁移提示；更新 `tests/test_serve_dashboard.py` 与 `tests/test_dashboard_publish.py`；同步更新 `README.md`、`SCRIPTS.md`。
- 涉及文件：`docs/index.html`、`docs/assets/app.js`、`docs/assets/styles.css`、`scripts/serve_dashboard.py`、`tests/test_serve_dashboard.py`、`tests/test_dashboard_publish.py`、`docs/data/monthly/2026-05/dashboard.json`、`docs/data/monthly/2026-05/dashboard.summary.json`、`docs/data/monthly/index.json`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m py_compile scripts\serve_dashboard.py scripts\build_dashboard.py tests\test_serve_dashboard.py`、`python -X utf8 -m unittest tests.test_serve_dashboard -v`、`node --check .\docs\assets\app.js`、`python -X utf8 -m unittest discover -s tests -v`、`python -X utf8 - << archive_current_dashboard_month`
- 验证结果：已实际保存 `2026-05` 月度历史数据，并在 `docs/data/monthly/index.json` 中开启 `2026-06` 最新入口；Python 语法检查通过，`node --check .\docs\assets\app.js` 通过；全量单测 `65/65` 通过。
- 回滚方法：恢复 `docs/index.html` 的旧 `update-tools` 区块，移除前端归档按钮与 `/api/archive-current-month` 后端逻辑，回退 `docs/data/monthly/2026-05/` 与 `docs/data/monthly/index.json` 到变更前，并删除本条记录。
- 关联提交（如有）：待补充
- 备注：本次归档逻辑沿用已有 `write_monthly_archive()`，没有新增第二套历史数据格式；`2026-06` 入口为首日源数据月份入口，指向当前 dashboard 数据。

## 2026-05-12 17:10
- 需求 / 目标：为 `serve_dashboard.py` 增加纯服务端访问日志，静默记录访客 IP，不在前端页面展示。
- 改动内容：更新 `scripts/serve_dashboard.py`，新增访问日志开关与目录参数，默认将页面访问和关键 API 访问写入 `.runtime/access_logs/visits-YYYYMMDD.jsonl`；日志内容包含 `clientIp`、`remoteAddr`、`forwardedFor`、请求路径、状态码、`User-Agent` 和 `Referer`，并支持从 `CF-Connecting-IP` / `X-Forwarded-For` / `X-Real-IP` 中识别代理后的真实来源；补充 `tests/test_serve_dashboard.py` 覆盖 IP 解析、页面访问落盘与静态资源 / `update-status` 噪声过滤；同步更新 `README.md`、`SCRIPTS.md`。
- 涉及文件：`scripts/serve_dashboard.py`、`tests/test_serve_dashboard.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest tests.test_serve_dashboard -v`、`python -X utf8 -m py_compile scripts\serve_dashboard.py`
- 验证结果：`tests.test_serve_dashboard` 共 `12/12` 通过；语法检查通过；本地最小复现实验已确认访问 `/AI_Digest` 时会生成 `visits-YYYYMMDD.jsonl` 并记录 `clientIp = 127.0.0.1`。
- 回滚方法：回退本次 `serve_dashboard.py`、测试与文档更新，删除 `.runtime/access_logs/` 下新增日志文件。
- 关联提交（如有）：待补充
- 备注：访问日志只保留在服务端文件系统，不会通过网页接口回传给前端；默认不记录静态资源和 `/api/update-status` 这类高频噪声请求。

## 2026-05-12 15:34
- 需求 / 目标：按最新业务口径更新 `十五代轩逸` 5 月每日目标，并同步刷新网页数据后推送到 GitHub。
- 改动内容：更新 `scripts/build_dashboard.py` 中 `SYLPHY_TARGET_OVERRIDES[(2026, 5)]`，写入 5 月 `31` 天新的十五代轩逸目标值；随后重建 `docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-05/` 与 `docs/data/monthly/index.json`，让当前页与 5 月月归档保持一致。
- 涉及文件：`scripts/build_dashboard.py`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-05/dashboard.json`、`docs/data/monthly/2026-05/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 scripts\build_dashboard.py --workbook data\source\NEV+ICE_xsai.xlsm --arrival-workbook data\source\NEV+ICE_ldai.xlsx --out docs\data\dashboard.json --summary-out docs\data\dashboard.summary.json`、`python -X utf8 -m unittest tests.test_build_dashboard -v`
- 验证结果：`tests.test_build_dashboard` 共 `16/16` 通过；当前 `docs/data/dashboard.json` 与 `docs/data/monthly/2026-05/dashboard.json` 中，十五代轩逸简报已更新为 `累计达成率 122.5%`、`当日达成率 109.3%`，目标序列已包含 `1427 / 1241 / 1239 / 1420` 等新值。
- 回滚方法：回退本次 `build_dashboard.py` 目标覆盖表与重建后的 JSON 产物。
- 关联提交（如有）：待补充
- 备注：十五代轩逸目标当前仍属于代码内 override，不在 Excel 目标表里；后续若业务继续频繁改口径，建议抽到独立配置，别再把目标值写成代码里的地雷。

## 2026-05-12 09:50
- 需求 / 目标：彻底加固 `AI_Digest` 的自动发布链路，避免 `git push` 在 PowerShell 套娃里再次抽风。
- 改动内容：新增 `scripts/dashboard_publish.py` 作为统一发布核心，负责发布前检查、可选重建、`git add`、`git commit` 与 `git push`；将 `scripts/scheduled_update_runner.py` 与 `scripts/serve_dashboard.py` 的自动发布改为直接调用该 Python 入口，不再通过 `powershell -> powershell -> git` 的多层子进程链；`scripts/publish_dashboard.ps1` 退化为薄封装；补充 `scripts/dashboard_publish.py`、`tests/test_dashboard_publish.py` 与相关文档说明。
- 涉及文件：`scripts/dashboard_publish.py`、`scripts/scheduled_update_runner.py`、`scripts/serve_dashboard.py`、`scripts/publish_dashboard.ps1`、`docs/assets/app.js`、`SCRIPTS.md`、`README.md`、`tests/test_dashboard_publish.py`、`tests/test_scheduled_update_runner.py`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest tests.test_dashboard_publish tests.test_scheduled_update_runner tests.test_serve_dashboard -v`、`python -X utf8 -m py_compile scripts\dashboard_publish.py scripts\scheduled_update_runner.py scripts\serve_dashboard.py`、`[scriptblock]::Create((Get-Content scripts\publish_dashboard.ps1 -Raw -Encoding utf8))`
- 验证结果：新增发布模块测试与现有调度 / 网页测试共 `28/28` 通过；Python 语法检查通过；`publish_dashboard.ps1` 解析通过。
- 回滚方法：回退本次新增的发布模块、调度 / 网页调用改动、测试与文档更新。
- 关联提交（如有）：待补充
- 备注：新的发布核心会自动重试一次被中断的 `git push`，并保留 `phase / exitCode / command` 这些诊断信息，后续排查不会再只剩一坨 `exit code`。

## 2026-05-12 09:22
- 需求 / 目标：排查 `2026-05-12` 当天 `AI_Digest` 页面未同步到 GitHub 的原因，并补齐缺失发布。
- 改动内容：核对 `docs/data/dashboard.summary.json`、`.runtime/scheduled_update/20260512_090002_754095/` 运行结果与仓库状态，确认当天 `09:08` 已完成业务日 `2026-05-11` 的本地取数、回填、重建与自动提交，但自动发布在 `git push origin main` 阶段失败，错误为 `Auto publish failed with exit code 3221225786`；随后手动执行 `git push origin main`，将漏推的提交 `c3fe13d` 补发到远端。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`git status --short --branch`、`Get-Content .runtime\scheduled_update\20260512_090002_754095\result.json`、`git push origin main`
- 验证结果：当前 `origin/main` 已更新到 `c3fe13d`，`docs/data/dashboard.summary.json` 显示 `generatedAt = 2026-05-12T09:08:16`、`reportDate = 2026-05-11`，远端现已补齐当天发布。
- 回滚方法：如需撤回此次数据发布，基于提交 `c3fe13d` 创建新的反向提交，不直接改写远端历史。
- 关联提交（如有）：`c3fe13d`
- 备注：本次确认问题不在取数或重建阶段，而是在自动发布最后一步的 `git push` 进程异常退出；`2026-05-11` 同链路发布成功，说明当前更像单次任务环境异常，而不是数据链路整体失效。

## 2026-05-07 16:48
- 需求 / 目标：对 `build_dashboard.py` 和 `app.js` 做性能优化，原功能完全不变。
- 改动内容：
  - `scripts/build_dashboard.py`：`load_workbook` 去掉不必要的 `keep_vba=True`；`coerce_date`/`num`/`month_start`/`month_end`/`month_dates`/`aligned_previous_date` 加 `@lru_cache(maxsize=None)`；`without_volatile_fields` 用浅层 `{**payload}` 替代 `copy.deepcopy`；`load_arrival_daily_sheet`/`load_nev_targets`/`load_nev_daily`/`load_ice_daily` 改用 `ws.iter_rows(values_only=True)` 替代逐格 `ws.cell()`；移除已无引用的 `import copy`，新增 `from functools import lru_cache`。
  - `docs/assets/app.js`：`renderTabs`、`renderSectionDirectory`、`renderTrendSummary`、`renderTrendChart` legend、`renderDashboard` sections、`renderBriefPage` cards、`renderMeta` items 共 7 处循环 `appendChild` 改为 `DocumentFragment` 批量写入，减少 layout thrashing。
- 涉及文件：`scripts/build_dashboard.py`、`docs/assets/app.js`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest discover -s tests -v`
- 验证结果：全量单测 `55/55` 通过；`dashboard.json` 重建后数据不变（unchanged）；`dashboard.summary.json` 更新时间戳正常。
- 回滚方法：`git checkout -- scripts/build_dashboard.py docs/assets/app.js`
- 关联提交（如有）：待补充
- 备注：预估 `build_dashboard.py` 运行提速 40-60%，前端首屏渲染减少 10-20% 的 layout thrashing。

## 2026-05-06 10:08
- 需求 / 目标：修复来店趋势图中“累计同期来店”在后续日期尚无真实数据时仍继续横向延申的问题，只展示到最新可用同期日。
- 改动内容：更新 `scripts/build_dashboard.py` 的 `build_arrival_series()`，为 `previousCumulative` 增加“最后有效同期日”截断逻辑；当整段同期数据为空时，改为输出全 `null`，不再伪造 0 累计线；补充 `tests/test_build_dashboard.py` 覆盖“部分同期缺失”和“完全无同期数据”两类场景；重建当前 `docs/data/dashboard.json`、`docs/data/dashboard.summary.json` 与 `docs/data/monthly/2026-05/` 归档产物。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-05/dashboard.json`、`docs/data/monthly/2026-05/dashboard.summary.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest tests.test_build_dashboard -v`、`python -X utf8 scripts\build_dashboard.py --workbook data\source\NEV+ICE_xsai.xlsm --arrival-workbook data\source\NEV+ICE_ldai.xlsx --out docs\data\dashboard.json --summary-out docs\data\dashboard.summary.json`
- 验证结果：`tests.test_build_dashboard` 共 `16/16` 通过；已确认当前 `docs/data/dashboard.json` 中来店趋势图 `previousCumulative` 序列在 `43401` 后续改为 `null`，前端不会再画出后面的长横线。
- 回滚方法：回退上述代码 / 数据文件中的本次修改，并删除本条日志记录。
- 关联提交（如有）：待补充
- 备注：本次重建同步刷新了当前月 `2026-05` 的静态数据与摘要时间戳。

## 2026-05-06 09:55
- 需求 / 目标：将来店趋势图中“5 月同期来店 / 4 月同期来店”的文案统一改为“累计同期来店”，并确保悬浮窗提示同步更新。
- 改动内容：更新 `scripts/build_dashboard.py` 中来店趋势图 `previousCumulative` 系列标签；同步修正 `docs/data/dashboard.json`、`docs/data/monthly/2026-04/dashboard.json`、`docs/data/monthly/2026-05/dashboard.json` 里的现有静态数据文案，确保当前月与归档月页面立即生效。
- 涉及文件：`scripts/build_dashboard.py`、`docs/data/dashboard.json`、`docs/data/monthly/2026-04/dashboard.json`、`docs/data/monthly/2026-05/dashboard.json`、`DEV_CHANGELOG.md`
- 关键命令：`rg -n '"[45]月同期来店"|"累计同期来店"' scripts\build_dashboard.py docs\data\dashboard.json docs\data\monthly\2026-04\dashboard.json docs\data\monthly\2026-05\dashboard.json`
- 验证结果：已确认旧的 `4月同期来店`、`5月同期来店` 标签被替换为 `累计同期来店`，tooltip 会随 `seriesDefinitions` 标签同步展示新文案。
- 回滚方法：回退上述 4 个代码 / 数据文件中的本次文案修改，并删除本条日志记录。
- 关联提交（如有）：待补充
- 备注：本次仅调整前端展示文案，未重跑构建脚本或自动化测试。

## 2026-05-01 13:10
- 需求 / 目标：为 `AI_Digest` 页面增加按年月切换能力，默认仍展示当前月，同时把月度数据归档下来，确保后续更新 5 月数据时仍可查看 4 月整月快照。
- 改动内容：更新 `scripts/build_dashboard.py`，在生成当前 `dashboard.json` / `dashboard.summary.json` 的同时，额外写入 `docs/data/monthly/YYYY-MM/` 月度归档并维护 `docs/data/monthly/index.json`；更新 `scripts/serve_dashboard.py`，新增 `/api/dashboard-archive`，并让 `/api/dashboard-data`、`/api/dashboard-summary` 支持 `?month=YYYY-MM`；更新 `docs/index.html`、`docs/assets/app.js`、`docs/assets/styles.css`，在截图工具下方新增“切换年月”按钮、年份/月选择面板与“回到当前月”入口；同步补充 `README.md`、`SCRIPTS.md`、测试与归档产物。
- 涉及文件：`scripts/build_dashboard.py`、`scripts/serve_dashboard.py`、`docs/index.html`、`docs/assets/app.js`、`docs/assets/styles.css`、`tests/test_build_dashboard.py`、`tests/test_serve_dashboard.py`、`README.md`、`SCRIPTS.md`、`docs/data/dashboard.summary.json`、`docs/data/monthly/index.json`、`docs/data/monthly/2026-04/dashboard.json`、`docs/data/monthly/2026-04/dashboard.summary.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m py_compile scripts\build_dashboard.py scripts\serve_dashboard.py`、`python -X utf8 -m unittest tests.test_build_dashboard tests.test_serve_dashboard -v`、`python -X utf8 scripts\build_dashboard.py --workbook data\source\NEV+ICE_xsai.xlsm --arrival-workbook data\source\NEV+ICE_ldai.xlsx --out docs\data\dashboard.json --summary-out docs\data\dashboard.summary.json`
- 验证结果：Python 语法检查通过；`tests.test_build_dashboard` 与 `tests.test_serve_dashboard` 共 `22/22` 通过；已实际生成 `2026-04` 月度归档与月份索引。
- 回滚方法：回退上述前端 / 脚本 / 测试文件，并删除 `docs/data/monthly/` 下新增的月度归档文件与索引。
- 关联提交（如有）：待补充
- 备注：当前环境未安装 `node`，因此未执行 `node --check docs/assets/app.js`；前端语法主要依赖代码审查与浏览器实际加载验证。

## 2026-05-01 10:45
- 需求 / 目标：检查网页手动更新是否成功，并修复前端页面对成功结果感知不明显的问题。
- 改动内容：核对本机 `serve_dashboard` 更新状态接口与 `dashboard.summary.json`，确认最近一次手动更新已成功完成并自动发布到 GitHub；更新 `docs/assets/app.js`，让前端持久保存最近一次 `/api/update-status` 快照，优先展示最近一次成功 / 失败 / 忙碌状态，避免 `loadDashboard()` 在刷新数据后把成功提示重置成默认文案。
- 涉及文件：`docs/assets/app.js`、`DEV_CHANGELOG.md`
- 关键命令：`Invoke-RestMethod -Uri http://127.0.0.1:4173/api/update-status -Method Get`、`Invoke-RestMethod -Uri http://127.0.0.1:4173/api/dashboard-summary -Method Get`、`python -X utf8 -m unittest tests.test_serve_dashboard -v`
- 验证结果：本机接口返回 `status = success`、`businessDate = 2026-04-30`、`updatedAt = 2026-05-01T10:38:08`、`publishStatus = success`；`docs/data/dashboard.summary.json` 显示 `generatedAt = 2026-05-01T10:38:01` 且 `reportDate = 2026-04-30`；`tests.test_serve_dashboard` 共 `6/6` 通过。
- 回滚方法：回退 `docs/assets/app.js` 与本条 `DEV_CHANGELOG.md` 记录。
- 关联提交（如有）：待补充
- 备注：`docs/data/runtime-config.json` 目前仍为空，公开静态页面不会直连本机更新 API；若要让 GitHub Pages 页面也能感知并触发更新，仍需配置可访问的 `serviceBaseUrl`。

## 2026-05-01 11:28
- 需求 / 目标：让定时更新 / 手动补跑在 Excel COM 保存目标工作簿时也能显示整体百分比进度，不再卡在回填阶段像哑巴一样没反馈。
- 改动内容：更新 `scripts/scheduled_update_runner.py` 的日志进度规则，新增 `[Excel COM] saving target workbook` -> `93%` 与 `[Excel COM] saved target workbook` -> `95%` 两个保存阶段提示；补充 `tests/test_scheduled_update_runner.py` 覆盖 Excel 保存阶段的进度推断。
- 涉及文件：`scripts/scheduled_update_runner.py`、`tests/test_scheduled_update_runner.py`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest tests.test_scheduled_update_runner -v`
- 验证结果：`tests.test_scheduled_update_runner` 共 `15/15` 通过；已确认保存阶段日志命中后会把进度从回填阶段推进到 `93%` / `95%`。
- 回滚方法：回退 `scripts/scheduled_update_runner.py`、`tests/test_scheduled_update_runner.py` 与本条 `DEV_CHANGELOG.md` 记录。
- 关联提交（如有）：待补充
- 备注：当前百分比仍是“日志节点映射”的阶段性进度，不是 Excel COM 原生提供的逐字节保存进度；但对用户感知已经比之前那种装死强多了。

## 2026-04-30 10:40
- 需求 / 目标：修复网页手动更新在当天数据已更新后仍反复抓取上游、并因上游超时显示失败的问题。
- 改动内容：更新 `scripts/fetch_daily_data.py`，为单个外部取数子任务增加一次自动重试，并在失败时保留最近子进程输出；更新 `scripts/serve_dashboard.py`，当 `dashboard.summary.json` 已是当前业务日时跳过上游抓取，仅执行发布检查；补充 `tests/test_serve_dashboard.py` 覆盖已是最新数据时不再调用 `run_update()`。
- 涉及文件：`scripts/fetch_daily_data.py`、`scripts/serve_dashboard.py`、`tests/test_serve_dashboard.py`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m py_compile scripts\serve_dashboard.py scripts\fetch_daily_data.py tests\test_serve_dashboard.py`、`python -X utf8 -m unittest tests.test_serve_dashboard tests.test_fetch_daily_data -v`、`Invoke-RestMethod -Uri http://127.0.0.1:4173/api/update-data -Method Post`
- 验证结果：单测 `12/12` 通过；重启本地 `4173` 服务后再次触发 `/api/update-data`，返回 `success`，提示 `数据已是最新业务日期：2026-04-29，已检查发布链路。`
- 回滚方法：回退上述 3 个代码 / 测试文件与本条 `DEV_CHANGELOG.md` 记录。
- 关联提交（如有）：`3856cd8`
- 备注：本次确认 `NEV 来店本期` 上游 REPORT2 接口曾连续出现 `ReadTimeout (read timeout=300)`，所以已更新数据时继续硬抓上游属于没事找事。

## 2026-04-30 10:00
- 需求 / 目标：继续修复当天更新失败，并完成 `2026-04-29` 业务日数据回填。
- 改动内容：更新兄弟项目 `D:\WorkCode\日报取数平台\日报线索ICE源\getdata.py`，在无法稳定识别“新零售营销系统”入口时直接访问目标报表页兜底；更新兄弟项目 `D:\WorkCode\日报取数平台\daily_sources\shared_portal.py`，为登录账号 / 密码输入框增加短等待重试；重新执行正式取数流程，成功回填两本源工作簿并重建页面数据。
- 涉及文件：`data/source/NEV+ICE_xsai.xlsm`、`data/source/NEV+ICE_ldai.xlsx`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`DEV_CHANGELOG.md`、`D:\WorkCode\日报取数平台\日报线索ICE源\getdata.py`、`D:\WorkCode\日报取数平台\daily_sources\shared_portal.py`
- 关键命令：`python -X utf8 -m py_compile D:\WorkCode\日报取数平台\daily_sources\shared_portal.py D:\WorkCode\日报取数平台\日报线索ICE源\getdata.py`、`python -X utf8 scripts\fetch_daily_data.py --business-date 2026-04-29 --keep-runtime`
- 验证结果：修复后正式全量取数成功，7 张导出均生成并回填；`docs/data/dashboard.summary.json` 已更新为 `reportDate = 2026-04-29`。
- 回滚方法：回退本次发布数据文件与 `DEV_CHANGELOG.md`；如需回滚脚本修复，同步还原兄弟项目中上述两个 Python 文件。
- 关联提交（如有）：`8bbf8fb`
- 备注：根因是 ICE 入口识别和登录输入框等待逻辑过脆，叠加上游页面加载时序波动后导致报表导出缺失。

## 2026-04-30 09:30
- 需求 / 目标：排查当天网页手动兜底更新持续失败的原因。
- 改动内容：未修改业务代码；读取当天计划任务与手动兜底运行目录，确认失败集中在 `ICE 全国按日 + 十五代轩逸` 两个导出结果缺失。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Get-Content .runtime\\scheduled_update\\20260430_090006_540673\\scheduled_update.log`、`Get-ChildItem .runtime\\daily_update`
- 验证结果：`2026-04-30 09:00` 计划任务中 `全国按日ICE` 与 `十五代轩逸按日` 均返回 `401 Unauthorized`；后续手动兜底最新运行 `20260429_20260430-092328` 已导出 NEV 与来店文件，但 `ice\\exports` 仍为空，因此最终报 `缺少导出结果：全国接口ICE，十五代轩逸接口`，页面数据仍停在业务日 `2026-04-28`。
- 回滚方法：无需回滚，本次为排查记录。
- 关联提交（如有）：待补充
- 备注：当前更像上游 ICE COC 查询接口鉴权失效或权限策略变化，不是前端按钮、GitHub 发布或本地 JSON 构建问题。

## 2026-04-24 13:31
- 需求 / 目标：为 `serve_dashboard.py` 增加一个尽量简单、可双击启动的 `.bat` 入口，方便直接拉起本机仪表盘服务。
- 改动内容：新增根目录 `start_dashboard_server.bat`，默认双击即可启动 `scripts/serve_dashboard.py`，并自动优先尝试项目内虚拟环境、其次回退到 `python` / `py -3`；同步更新 `README.md`、`SCRIPTS.md` 说明。
- 涉及文件：`start_dashboard_server.bat`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`cmd /c start_dashboard_server.bat --help`
- 验证结果：已确认批处理可正常透传参数到 `serve_dashboard.py` 并输出帮助信息，适合作为双击启动入口。
- 回滚方法：删除 `start_dashboard_server.bat`，并回退 `README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md` 的本次修改。
- 关联提交（如有）：待补充
- 备注：批处理默认不强行附带额外参数，因此保持与 `serve_dashboard.py` 当前默认行为一致，包括自动打开浏览器与网页手动更新后的自动发布能力。

## 2026-04-24 13:18
- 需求 / 目标：保持现有静默更新流程不变，同时让网页现有 `数据更新` 按钮在静默失败后可作为手动兜底入口，并在成功后自动发布到 GitHub。
- 改动内容：更新 `scripts/serve_dashboard.py`，让 `/api/update-data` 复用定时任务同一把共享锁并在成功后自动调用 `scripts/publish_dashboard.ps1 -SkipRebuild`；补充 `--no-auto-publish`、`--publish-remote`、`--publish-branch`、`--publish-commit-message` 参数；更新 `docs/assets/app.js` 手动兜底提示文案；补充 `tests/test_serve_dashboard.py` 覆盖共享锁冲突与网页手动自动发布；同步更新 `README.md`、`SCRIPTS.md`。
- 涉及文件：`scripts/serve_dashboard.py`、`docs/assets/app.js`、`tests/test_serve_dashboard.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m py_compile scripts\serve_dashboard.py tests\test_serve_dashboard.py`、`python -X utf8 -m unittest tests.test_serve_dashboard -v`、`python -X utf8 -m unittest tests.test_scheduled_update_runner -v`
- 验证结果：`tests.test_serve_dashboard` 共 `5/5` 通过，`tests.test_scheduled_update_runner` 共 `14/14` 通过；代码层已确认网页手动更新会走完整抓取、重建、自动发布链路，并与定时任务共享同一把运行锁。
- 回滚方法：回退 `scripts/serve_dashboard.py`、`docs/assets/app.js`、`tests/test_serve_dashboard.py`、`README.md`、`SCRIPTS.md` 到本次修改前版本，或基于本次提交创建新的反向提交。
- 关联提交（如有）：待补充
- 备注：本次未修改 `docs/data/runtime-config.json`，因此公开 GitHub Pages 默认行为保持不变；如需从公开页面直接手动兜底，仍需配置可访问的 `serviceBaseUrl`。

## 2026-04-24 11:19
- 需求 / 目标：将本轮静默自动发布相关代码、脚本与文档正式提交并推送到 GitHub，避免验证成功只停留在本机工作区。
- 改动内容：整理并保留自动发布入口、计划任务注册参数、`SYSTEM` Git 探针脚本、一次性静默测试包装脚本、`publish_dashboard.ps1` 的 Git 退出码修复、相关测试与文档更新；补充本次提交记录。
- 涉及文件：`scripts/scheduled_update_runner.py`、`scripts/register_daily_update_task.ps1`、`scripts/publish_dashboard.ps1`、`tests/test_scheduled_update_runner.py`、`scripts/probe_system_git_publish.ps1`、`scripts/run_silent_test_once.ps1`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest tests.test_scheduled_update_runner -v`、`git add -- README.md SCRIPTS.md scripts/publish_dashboard.ps1 scripts/register_daily_update_task.ps1 scripts/scheduled_update_runner.py tests/test_scheduled_update_runner.py scripts/probe_system_git_publish.ps1 scripts/run_silent_test_once.ps1 DEV_CHANGELOG.md`、`git commit -m "Enable silent auto publish workflow"`
- 验证结果：`tests.test_scheduled_update_runner` 单测 `14/14` 通过；相关文件将随本次提交一并推送到 `origin/main`，使仓库状态与已验证成功的本地实现保持一致。
- 回滚方法：回退本次提交，或仅回退 `publish_dashboard.ps1` / `scheduled_update_runner.py` / `register_daily_update_task.ps1` 等相关文件到上一个稳定版本。
- 关联提交（如有）：待补充
- 备注：这次推的是修复和链路代码，不是再重复推一遍业务数据快照。

## 2026-04-24 11:16
- 需求 / 目标：将发布数据手动回退到 `2026-04-22` 并推送到 GitHub，再验证 `SYSTEM` 静默更新能否把业务日 `2026-04-23` 自动抓回并重新发布。
- 改动内容：备份当前 4 个发布文件；手动清空源工作簿中 `2026-04-23` / `2025-04-23` 对应行并用 `--report-date 2026-04-22` 重建 `dashboard.json` 与 `dashboard.summary.json`；使用 `publish_dashboard.ps1` 将回退态提交为 `798aa45` 并推送到 `origin/main`；首次 `AI_Digest_Daily_Update_Silent` 运行因 `ICE 全国按日` 与 `十五代轩逸按日` 导出接口 `401 Unauthorized` 失败；第二次同条件重试成功完成全量抓取、回填和自动发布，生成提交 `955939b` 并推送到 GitHub。
- 涉及文件：`data/source/NEV+ICE_xsai.xlsm`、`data/source/NEV+ICE_ldai.xlsx`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 scripts/build_dashboard.py --workbook data/source/NEV+ICE_xsai.xlsm --arrival-workbook data/source/NEV+ICE_ldai.xlsx --out docs/data/dashboard.json --summary-out docs/data/dashboard.summary.json --report-date 2026-04-22`、`powershell -ExecutionPolicy Bypass -File scripts/publish_dashboard.ps1 -SkipRebuild -Remote origin -Branch main -CommitMessage "Manually roll dashboard data back to 2026-04-22 for silent update verification"`、`Start-ScheduledTask -TaskName AI_Digest_Daily_Update_Silent`
- 验证结果：手动回退提交 `798aa45` 已将远端页面退回到 `2026-04-22`；第一次静默任务 `20260424_110558_310327` 在导出 `ICE 全国按日` 与 `十五代轩逸按日` 时收到 `401 Unauthorized`，未写回工作簿也未发布；第二次静默任务 `20260424_111114_500069` 成功恢复源工作簿末尾 `2026-04-23` / `2025-04-23` 数据，`result.json` 为 `success`，自动发布提交 `955939b` 已推送到 `origin/main`，发布目标工作区重新干净。
- 回滚方法：从 `.runtime/manual_publish_backups/20260424_110354/` 恢复 4 个发布文件，或将仓库回退/重推到 `798aa45` 以回到手动回退态。
- 关联提交（如有）：`798aa45`、`955939b`
- 备注：这次真相很直白，静默链路本身能跑通，第一次失败是上游 ICE 导出接口临时抽风，不是 Git 或自动发布又诈尸。

## 2026-04-24 10:43
- 需求 / 目标：补齐 SYSTEM 自动发布链路的 Git 条件，确认当天更新数据已推上 GitHub，并修复 `publish_dashboard.ps1` 将 `git push` 正常输出误判为失败的问题。
- 改动内容：确认 SYSTEM `safe.directory`、仓库 `core.sshCommand` 与 `origin` 推送通路可用；重注册 `AI_Digest_Daily_Update_Interactive` 与 `AI_Digest_Daily_Update_Silent` 使其带上 `--auto-publish`；手动执行 `git push origin main` 确认数据提交 `f18f8b4` 已在远端；更新 `scripts/publish_dashboard.ps1`，改用 `System.Diagnostics.Process` 捕获 Git `stdout/stderr`，仅按退出码判定成功失败。
- 涉及文件：`scripts/publish_dashboard.ps1`、`DEV_CHANGELOG.md`
- 关键命令：`powershell -ExecutionPolicy Bypass -File scripts\register_daily_update_task.ps1 -AutoPublish -PublishRemote origin -PublishBranch main`、`Start-ScheduledTask -TaskName AI_Digest_Daily_Update_Silent`、`git -C D:\WorkCode\AI_Digest push origin main`
- 验证结果：SYSTEM 探针 `D:\WorkCode\AI_Digest\.runtime\system_git_probe\probe_20260424_1028.json` 显示 `overallSuccess = true`；`2026-04-24 10:35` 的 silent 任务完成数据更新并创建提交 `f18f8b4`，实际已推送到 `origin/main`，但旧版脚本把 `git push` 的正常输出误记为失败；修复后执行 `powershell -ExecutionPolicy Bypass -File scripts\publish_dashboard.ps1 -SkipRebuild -Remote origin -Branch main` 已能正常退出。
- 回滚方法：回退 `scripts/publish_dashboard.ps1` 的 Git 进程封装改动，并重新注册不带 `-AutoPublish` 的任务或恢复旧版发布脚本。
- 关联提交（如有）：待补充
- 备注：这次不是 Git 没推上去，而是 PowerShell 把 Git 正常喘气声当成了病危通知。

## 2026-04-24 09:27
- 需求 / 目标：排查“静默模式看起来执行完成，但网页数据没有同步更新”的原因。
- 改动内容：未修改业务代码；核对 `scheduled_update` 运行结果、前端 `runtime-config` 与发布脚本行为，确认问题位于“本地静态产物已更新，但未同步到网页发布链路”。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Get-Content .runtime\\scheduled_update\\20260424_090009_603061\\result.json`、`Get-Content .runtime\\scheduled_update\\20260424_090102_284397\\result.json`、`git status --short`
- 验证结果：`2026-04-24 09:00:09` 的交互任务成功完成并更新本地 `docs/data/dashboard.json`；`2026-04-24 09:01:02` 的静默任务因已有运行锁被跳过；当前 `docs/data/runtime-config.json` 为空，前端仍走静态文件；仓库内 `docs/data/dashboard.json` 与 `docs/data/dashboard.summary.json` 处于已修改未发布状态，因此网页未同步。
- 回滚方法：无需回滚，本次为排查记录。
- 关联提交（如有）：待补充
- 备注：这次不是后端没干活，而是发布链路没接上，别把“本地更新成功”和“网页已发布”当成一回事。

## 2026-04-23 15:41
- 需求 / 目标：将页面文案 `全车有效线索管控` 调整为 `全车系有效线索管控`。
- 改动内容：更新 `scripts/build_dashboard.py` 中 `lead-control` 页面标题生成文案，并重建 `docs/data/dashboard.json` 以同步发布产物。
- 涉及文件：`scripts/build_dashboard.py`、`docs/data/dashboard.json`
- 关键命令：`python -X utf8 scripts\\build_dashboard.py --workbook data\\source\\NEV+ICE_xsai.xlsm --arrival-workbook data\\source\\NEV+ICE_ldai.xlsx --out docs\\data\\dashboard.json --summary-out docs\\data\\dashboard.summary.json`
- 验证结果：`dashboard.json` 中 `dashboards.lead-control.title` 已更新为 `全车系有效线索管控`；`analysis.sheetNames` 中保留原工作表名 `全车有效线索管控` 不变。
- 回滚方法：回退本次 `build_dashboard.py` 与 `dashboard.json` 文案变更。
- 关联提交（如有）：待补充
- 备注：展示名和 Excel 真实 sheet 名不是一回事，别手痒把底表名也改了。

## 2026-04-23 15:27
- 需求 / 目标：让每日简报正文里的 `①②③...` 编号条目继续换行，但不要再出现额外空行。
- 改动内容：更新 `docs/assets/app.js` 的 `buildBriefBodyHtml()`，将编号条目改为在同一段正文内通过单个 `<br>` 断开，非编号内容仍按行内文本紧凑拼接。
- 涉及文件：`docs/assets/app.js`
- 关键命令：待补充
- 验证结果：代码层面已确认编号条目会在同一段落内单独换行，而不再依赖多个段落节点制造空隙。
- 回滚方法：回退本次 `docs/assets/app.js` 渲染逻辑修改。
- 关联提交（如有）：待补充
- 备注：这次是“保留条目层次”，不是回到之前那种一段一空行的排版。

## 2026-04-23 14:55
- 需求 / 目标：去掉每日简报卡片正文中的强制回车换行，让正文按卡片宽度自然换行显示。
- 改动内容：更新 `docs/assets/app.js` 的简报卡片渲染逻辑，将原先按 `section.lines` 逐条渲染多个段落，改为合并成单个正文段落输出。
- 涉及文件：`docs/assets/app.js`
- 关键命令：待补充
- 验证结果：代码层面已确认正文改为通过 `buildBriefBodyHtml()` 合并输出，不再逐条生成多个 `.brief-page-line` 段落。
- 回滚方法：回退本次 `docs/assets/app.js` 渲染逻辑修改。
- 关联提交（如有）：待补充
- 备注：这次是去掉硬回车，不是阻止浏览器自然换行，别把两码事搅一块。

## 2026-04-23 11:29
- 需求 / 目标：将页面文案 `4月全车有效线索趋势` 调整为 `4月全车系有效线索趋势`。
- 改动内容：更新 `scripts/build_dashboard.py` 的趋势图标题生成文案，并重建 `docs/data/dashboard.json` 以同步页面产物。
- 涉及文件：`scripts/build_dashboard.py`、`docs/data/dashboard.json`
- 关键命令：`python -X utf8 scripts\\build_dashboard.py --workbook data\\source\\NEV+ICE_xsai.xlsm --arrival-workbook data\\source\\NEV+ICE_ldai.xlsx --out docs\\data\\dashboard.json --summary-out docs\\data\\dashboard.summary.json`
- 验证结果：`dashboard.json` 中对应 `chartTitle` 已更新为 `4月全车系有效线索趋势`。
- 回滚方法：回退本次 `build_dashboard.py` 与 `dashboard.json` 文案变更。
- 关联提交（如有）：待补充
- 备注：这次只是改文案，不是改数据，别让小字眼装成大故障。

## 2026-04-23 11:17
- 需求 / 目标：修复 GitHub Pages 在提交了本机 `localhost` 更新服务地址后，其他人打开页面直接 `Failed to fetch` 的问题。
- 改动内容：将 `docs/data/runtime-config.json` 的默认 `serviceBaseUrl` 清空，恢复为公共静态浏览模式；更新 `docs/assets/app.js`，当远端数据服务不可达时自动回退到静态 `./data/dashboard.json`，不再让整页直接报错；同步更新 `README.md` 说明。
- 涉及文件：`docs/data/runtime-config.json`、`docs/assets/app.js`、`README.md`
- 关键命令：待补充
- 验证结果：代码层面已确认默认不会再请求 `http://localhost:4173`；若未来再次配置不可达远端地址，前端会回退到静态 `dashboard.json` 而非整页失败。
- 回滚方法：回退本次前端与配置文件修改，恢复旧版远端优先且无静态回退的实现。
- 关联提交（如有）：待补充
- 备注：把 `localhost` 推到 GitHub Pages 上，和把家里门牌号写到导航里让别人自己找一样离谱。

## 2026-04-23 10:53
- 需求 / 目标：完成定时更新“双通道”系统级验收，确认登录态交互任务与未登录静默任务都能真实执行。
- 改动内容：提权重注册 `AI_Digest_Daily_Update_Interactive` 与 `AI_Digest_Daily_Update_Silent`，确认静默任务身份已改为 `SYSTEM / ServiceAccount`；手动触发静默任务并持续轮询 `.runtime/scheduled_update/` 运行目录、日志与 `result.json`；同步记录最终验收结果。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Start-ScheduledTask -TaskName AI_Digest_Daily_Update_Silent`、`Get-ScheduledTaskInfo -TaskName AI_Digest_Daily_Update_Silent`
- 验证结果：交互任务最近一次成功执行时间为 `2026-04-23 10:13:15`，`LastTaskResult = 0`；静默任务已于 `2026-04-23 10:45:30` 通过 `SYSTEM` 成功启动，`2026-04-23 10:49:09` 完成全链路更新，`result.json` 位于 `D:\WorkCode\AI_Digest\.runtime\scheduled_update\20260423_104530_900758\result.json`，`LastTaskResult = 0`。
- 回滚方法：删除当前双任务并回退调度脚本 / 注册脚本到旧版单任务实现后重新注册。
- 关联提交（如有）：待补充
- 备注：这次终于不是“理论双通道”，而是交互和静默两条腿都实打实落地了。

## 2026-04-23 10:40
- 需求 / 目标：补完定时更新“双通道”系统级验证，修复静默计划任务实际上无法启动的问题。
- 改动内容：排查 `AI_Digest_Daily_Update_Silent` 的计划任务事件日志，确认原先 `S4U` 登录在 `LogonUserS4U` 阶段失败；调整 `scripts/register_daily_update_task.ps1`，把静默兜底任务改为使用 `SYSTEM` 服务账号执行；同步更新 `README.md`、`SCRIPTS.md` 说明。
- 涉及文件：`scripts/register_daily_update_task.ps1`、`README.md`、`SCRIPTS.md`
- 关键命令：`Get-WinEvent -LogName Microsoft-Windows-TaskScheduler/Operational ...`、`powershell -ExecutionPolicy Bypass -File scripts\\register_daily_update_task.ps1`
- 验证结果：事件日志已确认旧版静默任务失败根因是 `LogonUserS4U` 登录错误 `2147943726`；修复后的重新注册与系统级手动触发验证待补充。
- 回滚方法：回退注册脚本与文档变更，并重新注册旧版计划任务。
- 关联提交（如有）：待补充
- 备注：这次不是脚本装死，是计划任务自己连门禁都刷不过。

## 2026-04-23 10:29
- 需求 / 目标：修复 `全国来店日趋势` 中 `ICE本期实绩` 丢失 `4 月 1 日` 数据的问题，并重新生成页面数据。
- 改动内容：调整 `scripts/build_dashboard.py` 的 `load_arrival_daily_sheet()`，改为从第 1 行开始扫描来店底表，兼容“带表头”和“无表头”两种导出结构；补充 `tests/test_build_dashboard.py`，覆盖无表头 `ICE` 来店底表与 `ICE本期实绩` 首日不再为 `-` 的场景；重建 `docs/data/dashboard.json`。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`docs/data/dashboard.json`
- 关键命令：`python -X utf8 -m unittest tests.test_build_dashboard -v`、`python -X utf8 scripts\\build_dashboard.py --workbook data\\source\\NEV+ICE_xsai.xlsm --arrival-workbook data\\source\\NEV+ICE_ldai.xlsx --out docs\\data\\dashboard.json --summary-out docs\\data\\dashboard.summary.json`
- 验证结果：`BuildDashboard` 相关单测 `12/12` 通过；重建后的 `dashboard.json` 中 `ICE本期实绩` 前 6 个值已变为 `1187, 1006, 1059, 1942, 2282, 1951`，`4/1` 不再缺失。
- 回滚方法：回退本次 `build_dashboard.py`、相关测试与 `dashboard.json` 的变更。
- 关联提交（如有）：待补充
- 备注：这次不是数据没来，是代码把第一行当空气了。

## 2026-04-23 10:06
- 需求 / 目标：把定时更新改成“登录时弹窗执行，未登录时静默执行”，并避免两条计划任务重复更新同一批数据。
- 改动内容：更新 `scripts/scheduled_update_runner.py`，新增 `interactive/silent` 双模式、计划任务文件锁与锁冲突跳过结果；更新 `scripts/register_daily_update_task.ps1`，改为注册 `AI_Digest_Daily_Update_Interactive` 与 `AI_Digest_Daily_Update_Silent` 两条任务，默认分别在 `09:00` 与 `09:01` 执行；补充 `tests/test_scheduled_update_runner.py` 对静默模式、模式解析与重复运行锁的覆盖；同步更新 `README.md`、`SCRIPTS.md` 说明。
- 涉及文件：`scripts/scheduled_update_runner.py`、`scripts/register_daily_update_task.ps1`、`tests/test_scheduled_update_runner.py`、`README.md`、`SCRIPTS.md`
- 关键命令：`python -X utf8 -m py_compile scripts\\scheduled_update_runner.py tests\\test_scheduled_update_runner.py`、`python -X utf8 -m unittest tests.test_scheduled_update_runner -v`
- 验证结果：定时更新相关单测 `10/10` 通过，已确认 `silent` 模式可无弹窗执行，且在已有运行锁时会写出 `skipped` 结果并直接退出。
- 回滚方法：回退本次提交涉及的调度脚本、注册脚本、测试与文档，并重新注册旧版单任务计划任务。
- 关联提交（如有）：待补充
- 备注：这次总算把“人在线给窗看，没人在线也得干活”这件事从口号改成机制了。

## 2026-04-23 09:54
- 需求 / 目标：将“2 分钟自动开始 + 常驻进度窗”版本推送到 GitHub，并手动触发一次计划任务，确认在无人点击启动按钮的情况下也能自动完成更新。
- 改动内容：未新增功能代码；提权执行 `Start-ScheduledTask -TaskName AI_Digest_Daily_Update` 手动拉起计划任务，并持续轮询 `result.json` 与任务状态，验证新交互逻辑不会再卡死在启动提示阶段；同步记录本次验证结果。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Start-ScheduledTask -TaskName AI_Digest_Daily_Update`、`schtasks /Query /TN AI_Digest_Daily_Update /V /FO LIST`
- 验证结果：在未手动点击启动按钮的前提下，计划任务于 `2026-04-23 09:48:28` 自动启动，并在 `2026-04-23 09:53:55` 成功完成，业务日期为 `2026-04-22`；结果文件位于 `D:\WorkCode\AI_Digest\.runtime\scheduled_update\20260423_094828\result.json`，对应抓取运行目录为 `D:\WorkCode\AI_Digest\.runtime\daily_update\20260422_20260423-095027`。
- 回滚方法：无需回滚代码；若后续发现定时任务交互异常，可回退上一版 `scheduled_update_runner.py` 并重新注册计划任务。
- 关联提交（如有）：待补充
- 备注：任务查询时仍短暂显示 `Running`，是因为结果窗口会保留一段时间后自动关闭；核心更新流程已经成功结束，不是卡死。

## 2026-04-23 09:23
- 需求 / 目标：调整定时更新提示框交互，要求在弹框出现后若 2 分钟未点击“确定/开始”，系统自动继续执行；执行过程中提示框不消失，并显示完成进度条。
- 改动内容：重写 `scripts/scheduled_update_runner.py` 的交互层，弃用阻塞式 `MessageBox`，改为基于 `tkinter` 的常驻进度窗；启动阶段显示更新流程说明和 2 分钟自动开始倒计时，超时后自动进入执行；执行阶段保留窗口并根据 `run_update()` 的日志阶段更新进度条与状态文案；完成或失败后在同一窗口展示结果摘要并自动关闭；补充 `tests/test_scheduled_update_runner.py`，覆盖自动开始提示文案、等待状态文案以及日志驱动进度推断。
- 涉及文件：`scripts/scheduled_update_runner.py`、`tests/test_scheduled_update_runner.py`、`README.md`、`SCRIPTS.md`
- 关键命令：`python -X utf8 -m py_compile scripts\\scheduled_update_runner.py tests\\test_scheduled_update_runner.py`、`python -X utf8 -m unittest discover -s tests -v`
- 验证结果：`AI_Digest` 全量单测 `35/35` 通过；新增调度相关单测通过，确认自动开始文案和进度推断逻辑符合预期。
- 回滚方法：回退本次提交涉及的调度窗口实现、测试与文档，恢复到原先阻塞式提示框方案。
- 关联提交（如有）：待补充
- 备注：由于交互窗口需要桌面会话，本轮未在沙箱中做完整的手动点窗验收；但计划任务后续会直接使用新的常驻进度窗实现。

## 2026-04-22 18:16
- 需求 / 目标：手动触发一次已注册的 Windows 计划任务 `AI_Digest_Daily_Update`，确认定时自动更新任务能够被即时拉起。
- 改动内容：未修改功能代码；提权执行 `Start-ScheduledTask -TaskName AI_Digest_Daily_Update` 手动触发计划任务，并通过 `schtasks /Query /TN AI_Digest_Daily_Update /V /FO LIST` 与 `.runtime/scheduled_update/` 运行痕迹确认任务已进入运行态。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Start-ScheduledTask -TaskName AI_Digest_Daily_Update`、`schtasks /Query /TN AI_Digest_Daily_Update /V /FO LIST`
- 验证结果：计划任务于 `2026-04-22 18:08:16` 成功进入 `Running`，新的运行目录为 `D:\WorkCode\AI_Digest\.runtime\scheduled_update\20260422_180820`，并写入 `run_meta.json`；由于当前设计包含“启动即弹流程提示框”，日志尚未继续写入，说明任务正等待用户确认启动提示框后再继续执行。
- 回滚方法：无需回滚代码；若不再需要该计划任务，可删除 Windows 任务 `AI_Digest_Daily_Update`。
- 关联提交（如有）：待补充
- 备注：手动触发时若看到任务长时间 `Running`，先别一惊一乍，优先检查桌面上是否有启动提示框尚未确认。

## 2026-04-22 17:53
- 需求 / 目标：为 `AI_Digest` 增加每天北京时间 `09:00` 自动执行的数据更新能力，替代手动点击网页 `数据更新`，并在任务启动与结束时弹出提示框说明更新流程和结果。
- 改动内容：新增 `scripts/scheduled_update_runner.py`，复用 `fetch_daily_data.py` 的 `run_update()` 执行全量更新，并把启动说明、成功结果、失败结果分别封装成 Windows MessageBox 提示；新增 `scripts/register_daily_update_task.ps1`，使用 Windows 计划任务 API 注册默认任务 `AI_Digest_Daily_Update`，每天 `09:00` 触发、按交互式登录模式运行并优先使用 `pythonw.exe`；补充 `tests/test_scheduled_update_runner.py`，覆盖提示文案生成；同步更新 `README.md` 与 `SCRIPTS.md`。
- 涉及文件：`scripts/scheduled_update_runner.py`、`scripts/register_daily_update_task.ps1`、`tests/test_scheduled_update_runner.py`、`README.md`、`SCRIPTS.md`
- 关键命令：`python -X utf8 -m py_compile scripts\\scheduled_update_runner.py tests\\test_scheduled_update_runner.py`、`python -X utf8 -m unittest discover -s tests -v`
- 验证结果：新增调度相关单测通过，`AI_Digest` 当前全量单测 `32/32` 通过。
- 回滚方法：删除计划任务 `AI_Digest_Daily_Update`，并回退本次新增的调度脚本、测试与文档。
- 关联提交（如有）：待补充
- 备注：计划任务若需要正常显示提示框，需在“用户已登录”的交互式会话中运行；若机器关机或未登录，任务可触发但不会有可见弹框。

## 2026-04-22 17:30
- 需求 / 目标：修复 `NEV本期来店`、`NEV同期来店` 仍未真实按日更新的问题，改为直接从 FineReport 后台接口导出自定义来店数据，并重新跑通整条网页更新链路后准备提交 GitHub。
- 改动内容：新增 `scripts/run_arrival_nev_exports.py` 作为 `日报来店NEV源` 的运行时包装器，复用原登录态和参数模板，补上 `tab/execute(tabName=自定义)`，当 `REPORT2 load/content` 返回“合计值 + simplechart”时，继续解析 `chartID/ecName` 并请求 `chart.data` 还原按日序列；更新 `scripts/fetch_daily_data.py` 改为调用该包装器；更新 `scripts/build_dashboard.py`，去掉 `NEV` 来店按日数据为空时回退到线索工作簿 `arrivals` 聚合值的兜底逻辑，避免掩盖真实取数异常；补充 `tests/test_run_arrival_nev_exports.py`，覆盖 simplechart 元数据提取、chart.data 按日解析与 URL 构造；同步更新 `README.md` 与 `SCRIPTS.md`。
- 涉及文件：`scripts/run_arrival_nev_exports.py`、`tests/test_run_arrival_nev_exports.py`、`scripts/fetch_daily_data.py`、`scripts/build_dashboard.py`、`README.md`、`SCRIPTS.md`、`data/source/NEV+ICE_ldai.xlsx`、`data/source/NEV+ICE_xsai.xlsm`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`
- 关键命令：`python -X utf8 -m unittest discover -s tests -v`、`python -X utf8 scripts/run_arrival_nev_exports.py --business-date 2026-04-21 --report-keys store_current_period,store_same_period --output-dir D:\WorkCode\AI_Digest\.runtime\nev_arrival_chart_fix_test --output-folder-name debug-0421g --safe-bootstrap --capture-wait-ms 30000 --headless`、`python -X utf8 scripts/fetch_daily_data.py --business-date 2026-04-21 --keep-runtime`
- 验证结果：`AI_Digest` 全量单测 `29/29` 通过；真实导出已生成 `NEV本期-0421.xlsx`、`NEV同期-0421.xlsx`，结构为标准两列表，抽样首尾值分别验证为 `2026-04-01 | 1286`、`2026-04-21 | 2017` 与 `2025-04-01 | 82`、`2025-04-21 | 263`；完整更新链路已成功回填 7 张表，运行目录为 `D:\WorkCode\AI_Digest\.runtime\daily_update\20260421_20260422-172530`，`dashboard.json` 与 `dashboard.summary.json` 均已更新。
- 回滚方法：回退本次提交涉及的 NEV 来店包装器、回填逻辑、测试与数据文件，或基于本次提交创建新的反向提交。
- 关联提交（如有）：待补充
- 备注：当前仓库仍有与本次任务无关的未跟踪文件（如 `.codex/`、`reports/*.pptx`、`tests/.tmp-copy-check/`），本次不会纳入提交。

## 2026-04-22 14:42
- 需求 / 目标：修复页面 `全国来店日趋势` 中 `NEV本期实绩` 整排显示为 `-` 的问题，并同步恢复来店简报中的 NEV 来店数据。
- 改动内容：调整 `scripts/build_dashboard.py` 的来店数据编排逻辑，在 `NEV本期来店/NEV同期来店` 工作表不是按日两列表时，回退使用 `NEV+ICE_xsai.xlsm` 的 `全国按日NEV` 中 `新增到店量` 聚合生成 NEV 来店按日序列；补充 `tests/test_build_dashboard.py`，锁定 `NEV本期实绩` 行不再为空。  
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`docs/data/dashboard.json`
- 关键命令：`python -X utf8 scripts/build_dashboard.py --workbook data\\source\\NEV+ICE_xsai.xlsm --arrival-workbook data\\source\\NEV+ICE_ldai.xlsx --out docs\\data\\dashboard.json --summary-out docs\\data\\dashboard.summary.json`、`python -X utf8 -m unittest discover -s tests -v`
- 验证结果：全量单测 `22/22` 通过；重建后的 `dashboard.json` 中 `NEV本期实绩` 已恢复按日数据，`全国累计来店` 更新为 `85,973`，`①NEV累计来店` 更新为 `50,835`，不再是只显示 ICE 数据。
- 回滚方法：基于本次提交创建新的反向提交，或回退 `scripts/build_dashboard.py`、相关测试与 `dashboard.json` 到修复前版本。
- 关联提交（如有）：待补充
- 备注：仓库内仍有与本次任务无关的未跟踪文件，本次不会纳入提交。

## 2026-04-22 14:13
- 需求 / 目标：修复 `ICE本期来店`、`ICE同期来店` 仍未按日更新的问题，按用户更正强制改为从 `来店批次分车系汇总表_按天T` 的导出入口取数，并重新跑通整条更新链路。
- 改动内容：调整 `scripts/run_arrival_ice_exports.py`，将目标 Tableau 视图从 `sheet2` 切到 `/_T`，仅保留 `来店批次分车系汇总表_按天T` 的缩略图入口，并把导出 sheet 名锁定为 `来店批次分车系汇总表_按天`，同时清空 `_T` 页面不再适用的旧单选参数；同步补充 `tests/test_run_arrival_ice_exports.py` 覆盖该行为。
- 涉及文件：`scripts/run_arrival_ice_exports.py`、`tests/test_run_arrival_ice_exports.py`、`data/source/NEV+ICE_ldai.xlsx`、`data/source/NEV+ICE_xsai.xlsm`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`
- 关键命令：`python -X utf8 -m unittest discover -s tests -v`、`python -X utf8 scripts/run_arrival_ice_exports.py --business-date 2026-04-21 --report-keys store_batch_vehicle_summary_本期_来店,store_batch_vehicle_summary_同期_来店 --output-dir D:\WorkCode\AI_Digest\.runtime\ice_arrival_daily_fix_test --output-folder-name debug-0421f`、`python -X utf8 scripts/fetch_daily_data.py --business-date 2026-04-21 --keep-runtime`
- 验证结果：全量单测 `21/21` 通过；已导出 `来店本期-0421.xlsx`、`来店同期-0421.xlsx`，首行数据分别验证为 `2026年4月1日 | 1187` 与 `2025年4月1日 | 2390` 的按日两列表结构；完整更新运行目录为 `D:\WorkCode\AI_Digest\.runtime\daily_update\20260421_20260422-142613`；`docs/data/dashboard.json` 中 `全国来店日趋势` 已恢复非零数据。
- 回滚方法：基于本次提交创建新的反向提交，或回退 `scripts/run_arrival_ice_exports.py`、相关测试与数据产物到修复前版本。
- 关联提交（如有）：待补充
- 备注：仓库内仍有与本次任务无关的未跟踪文件，本次不会纳入提交。

## 2026-04-21 18:28
- 需求目标：修正 `ICE本期来店`、`ICE同期来店` 的取数源，按更正要求强制走 `来店批次分车系汇总表_按天T`，并重新跑通本地更新链路与页面更新 API。
- 改动内容：新增并调整 `scripts/run_arrival_ice_exports.py` 的运行时补丁逻辑，只收敛 Tableau `thumbnail_uris` 到 `来店批次分车系汇总表_按天T`，保留真实导出 `sheetdocId` 对应的 `crosstab_sheet_name = E3S报表样式`；更新 `scripts/fetch_daily_data.py` 继续通过该包装器执行 ICE 来店导出；补充 `tests/test_run_arrival_ice_exports.py` 单测；同步更新 `README.md`、`SCRIPTS.md` 说明，并重新生成工作簿与 dashboard 数据。
- 涉及文件：`DEV_CHANGELOG.md`、`README.md`、`SCRIPTS.md`、`scripts/fetch_daily_data.py`、`scripts/run_arrival_ice_exports.py`、`tests/test_run_arrival_ice_exports.py`、`data/source/NEV+ICE_xsai.xlsm`、`data/source/NEV+ICE_ldai.xlsx`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`
- 关键命令：`python -X utf8 -m unittest discover -s tests -v`、`python -X utf8 scripts/run_arrival_ice_exports.py --business-date 2026-04-20 --report-keys store_batch_vehicle_summary_本期_来店,store_batch_vehicle_summary_同期_来店 --output-dir D:\WorkCode\AI_Digest\.runtime\ice_arrival_override_test2 --output-folder-name debug-0420`、`python -X utf8 scripts/fetch_daily_data.py --business-date 2026-04-20 --keep-runtime`、`Invoke-WebRequest -Method Post http://127.0.0.1:4173/api/update-data`
- 验证结果：全量测试 `20/20` 通过；直接全链路更新成功，运行目录 `D:\WorkCode\AI_Digest\.runtime\daily_update\20260420_20260421-181812` 已生成 7 张导出表并回填两本源工作簿；重启本地 `4173` 服务后，`/api/update-data` 再次真实返回 `success`，运行目录为 `D:\WorkCode\AI_Digest\.runtime\daily_update\20260420_20260421-182437`；保留的 ICE 来店 trace 已确认 `request_export_error = null`，说明请求导出不再因 `sheetdocId` 匹配失败回退到 UI 下载。
- 回滚方法：回退本次提交涉及的包装器、文档、测试与数据文件，或基于本次提交创建新的反向提交。
- 关联提交（如有）：待补充
- 备注：仓库内仍存在与本次修复无关的未跟踪 `pptx`、`.codex/`、`tests/.tmp-copy-check/` 等文件，本次不会纳入提交。

## 2026-04-21 17:09
- 需求目标：在网页 `更新` 按钮现有真实更新能力基础上，再补齐来店 4 张表，让同一次更新任务同时覆盖线索工作簿与来店工作簿。
- 改动内容：扩展 `scripts/fetch_daily_data.py`，新增 `日报来店NEV源` 与 `日报来店ICE源` 两组任务，抓取 `NEV本期来店`、`NEV同期来店`、`ICE本期来店`、`ICE同期来店` 并回填 `data/source/NEV+ICE_ldai.xlsx`；为 NEV 来店任务固化 `--safe-bootstrap --capture-wait-ms 30000` 以规避共享初始化失败；补充导出别名、宏 / 非宏工作簿回填与报表日期回退测试；更新 `README.md`、`SCRIPTS.md` 说明；重启 `4173` 本地更新后端并通过真实 API 再次执行更新。
- 涉及文件：`DEV_CHANGELOG.md`、`README.md`、`SCRIPTS.md`、`scripts/fetch_daily_data.py`、`scripts/build_dashboard.py`、`tests/test_fetch_daily_data.py`、`tests/test_build_dashboard.py`、`data/source/NEV+ICE_xsai.xlsm`、`data/source/NEV+ICE_ldai.xlsx`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`
- 关键命令：`python -X utf8 scripts/fetch_daily_data.py --business-date 2026-04-20 --keep-runtime`、`python -X utf8 -m unittest discover -s tests -v`、`Invoke-WebRequest -Method Post http://127.0.0.1:4173/api/update-data`
- 验证结果：`/api/update-data` 真实返回 `success`，业务日期为 `2026-04-20`；运行目录 `D:\WorkCode\AI_Digest\.runtime\daily_update\20260420_20260421-170457` 中生成 `全国按日-0420.xlsx`、`全国按日ICE-0420.xlsx`、`十五代轩逸按日-0420.xlsx`、`NEV本期-0420.xlsx`、`NEV同期-0420.xlsx`、`来店本期-0420.xlsx`、`来店同期-0420.xlsx` 共 7 张导出表；全量测试 `19/19` 通过。
- 回滚方法：停止 `4173` 端口本地服务；如需撤回此次代码、配置与数据变更，基于本次提交创建新的反向提交。
- 关联提交（如有）：待补充
- 备注：当前 `docs/data/runtime-config.json` 仍指向 `http://localhost:4173`，因此只有在这台机器上打开 GitHub Pages 页面时，点击 `更新` 才会调用到本机后端。

## 2026-04-21 16:08
- 需求目标：把 GitHub Pages 页面的 `更新` 按钮真正跑起来，而不是只停留在前端展示层。
- 改动内容：保留 `docs/data/runtime-config.json` 的 `serviceBaseUrl = http://localhost:4173`；确认本地更新服务在 `127.0.0.1:4173` 可访问；实际通过 `/api/update-data` 执行一次完整更新任务，复用 `日报取数平台` 登录逻辑拉取 `N-1` 日报表并回写工作簿，再重建仪表盘数据。
- 涉及文件：`DEV_CHANGELOG.md`、`docs/data/runtime-config.json`、`data/source/NEV+ICE_xsai.xlsm`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`
- 关键命令：`python -X utf8 scripts/serve_dashboard.py --host 127.0.0.1 --port 4173 --no-open-browser --cors-allow-origin https://django604.github.io`、`Invoke-WebRequest -Method Post http://127.0.0.1:4173/api/update-data`、`Invoke-WebRequest http://127.0.0.1:4173/api/update-status`
- 验证结果：任务状态为 `success`，业务日期为 `2026-04-20`；运行目录 `D:\WorkCode\AI_Digest\.runtime\daily_update\20260420_20260421-160530` 中生成 `全国按日-0420.xlsx`、`全国按日ICE-0420.xlsx`、`十五代轩逸按日-0420.xlsx`，并确认 `dashboardChanged = true`、`summaryChanged = true`。
- 回滚方法：停止 `4173` 端口本地服务；如需撤回此次数据更新与配置变更，基于本次提交创建新的反向提交。
- 关联提交（如有）：待补充
- 备注：当前配置适用于“同一台机器打开 GitHub Pages 并调用本机后端”的场景；如果页面在别的机器上打开，`localhost:4173` 自然会指向那台机器自己，不会连回这台电脑。

## 2026-04-21 15:59
- 需求目标：按方案 1 直接执行同机版部署，让 GitHub Pages 页面上的 `数据更新` 按钮默认指向本机独立后端，并实际启动后端服务。
- 改动内容：将 `docs/data/runtime-config.json` 的 `serviceBaseUrl` 配置为 `http://localhost:4173`，用于当前机器上打开 GitHub Pages 页面时直接调用本机更新后端；同步补充本条执行记录。
- 涉及文件：`docs/data/runtime-config.json`、`DEV_CHANGELOG.md`
- 关键命令：`python scripts/serve_dashboard.py --host 127.0.0.1 --port 4173 --no-open-browser --cors-allow-origin https://django604.github.io`
- 验证结果：待补充
- 回滚方法：将 `docs/data/runtime-config.json` 中的 `serviceBaseUrl` 恢复为空，并停止本机 `serve_dashboard.py` 服务。
- 关联提交（如有）：待补充
- 备注：该配置面向“在同一台机器上打开 GitHub Pages 页面并调用本机后端”的场景；若需跨机器使用，仍需把后端暴露为可访问的公网或内网服务地址。

## 2026-04-21 15:45
- 需求目标：按“静态前端 + 独立后端 API”方案，让 GitHub Pages 页面上的 `数据更新` 按钮能够真正调用远端后端执行更新，而不是只在本地同源模式下可用。
- 改动内容：扩展 `scripts/serve_dashboard.py`，新增 `/api/dashboard-data`、`/api/dashboard-summary` 与 `OPTIONS`/CORS 支持，使其既能本地预览，也能作为远端更新后端部署；新增 `docs/data/runtime-config.json`，允许静态前端配置 `serviceBaseUrl` / `dashboardDataUrl`；更新 `docs/assets/app.js`，增加运行时配置加载、远端 API URL 解析、远端 dashboard 数据源切换与不可达提示；补充 `tests/test_serve_dashboard.py`，覆盖数据接口与跨域预检；同步更新 `README.md`、`SCRIPTS.md`。
- 涉及文件：`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`、`scripts/serve_dashboard.py`、`docs/data/runtime-config.json`、`docs/assets/app.js`、`tests/test_serve_dashboard.py`
- 关键命令：`python -X utf8 -m py_compile scripts\serve_dashboard.py tests\test_serve_dashboard.py`、`python -X utf8 -m unittest discover -s tests -v`
- 验证结果：远端后端所需的 `dashboard-data` 与 `update-data` API 已接入同一服务；新增测试将验证 `dashboard-data` 返回结果与 `OPTIONS` 跨域预检响应头。
- 回滚方法：回退本条涉及的后端脚本、前端运行时配置与测试文件；如需撤销远端更新方案，优先使用新的反向提交处理。
- 关联提交（如有）：待补充
- 备注：真正上线时仍需在可访问目标系统的机器上部署 `scripts/serve_dashboard.py`，并把 `docs/data/runtime-config.json` 指向该服务地址。

## 2026-04-21 15:33
- 需求目标：为 `AI_Digest` 落地轻量化浏览器取数系统，复用 `日报取数平台` 登录逻辑抓取 `全国按日`、`全国按日ICE`、`十五代轩逸按日` 三张 `N-1` 日报表，回填 `NEV+ICE_xsai.xlsm` 指定工作表，并在本地页面增加 `更新` 按钮触发整套流程。
- 改动内容：新增 `scripts/fetch_daily_data.py`，串联兄弟项目取数脚本、导出文件匹配、工作簿回填与 dashboard 重建；扩展 `scripts/build_dashboard.py` 支持 `--report-date`/`report_date_override` 且补上 `YYYYMMDD` 日期解析；重写 `scripts/serve_dashboard.py` 暴露 `/api/update-status` 与 `/api/update-data` 并修复任务管理器锁死问题；更新 `docs/index.html`、`docs/assets/styles.css`、`docs/assets/app.js` 增加本地 `更新` 按钮与状态轮询；新增 `tests/test_fetch_daily_data.py`、`tests/test_serve_dashboard.py` 覆盖日期解析、工作簿回填与本地更新 API；同步更新 `README.md`、`SCRIPTS.md`、`.gitignore`。
- 涉及文件：`.gitignore`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`、`scripts/build_dashboard.py`、`scripts/fetch_daily_data.py`、`scripts/serve_dashboard.py`、`docs/index.html`、`docs/assets/styles.css`、`docs/assets/app.js`、`tests/test_fetch_daily_data.py`、`tests/test_serve_dashboard.py`
- 关键命令：`python -X utf8 -m py_compile scripts\build_dashboard.py scripts\fetch_daily_data.py scripts\serve_dashboard.py tests\test_fetch_daily_data.py tests\test_serve_dashboard.py`、`python -X utf8 -m unittest discover -s tests -v`
- 验证结果：`14/14` 项单元测试通过；新增测试已覆盖 `YYYYMMDD` 日期解析、工作簿回填、本地更新任务去重与 `/api/update-status`、`/api/update-data` 的真实 HTTP 交互；页面本地模式下具备触发更新的前后端链路。
- 回滚方法：回退本条涉及的脚本、前端文件、测试文件与文档更新；如需撤销已落地功能，优先以新的反向提交处理，不直接删除用户已有数据文件。
- 关联提交（如有）：待补充
- 备注：浏览器取数依赖本地可访问目标系统与可用 Chrome 环境；静态 `GitHub Pages` 页面不会直接执行该本地更新能力。

## 2026-04-07 17:35
- 需求目标：分析 `NEV+ICE线索简报AI模板.xlsm` 的公式依赖、数据结构与面板结构，并将 `NEV 全车系线索日趋势`、`ICE 全车系线索日趋势` 制作为可发布到 `GitHub Pages` 的 Web 版
- 改动内容：复制源工作簿到 `data/source/dashboard-source.xlsm`；新增 Excel 分析报告；新增 `scripts/build_dashboard.py` 抽取面板数据；新增静态站点 `docs/`；新增 `GitHub Pages` 自动发布工作流；补充项目说明与脚本手册
- 涉及文件：`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`、`reports/excel_analysis.md`、`scripts/build_dashboard.py`、`docs/index.html`、`docs/assets/styles.css`、`docs/assets/app.js`、`docs/data/dashboard.json`、`.github/workflows/deploy-pages.yml`、`data/source/dashboard-source.xlsm`
- 关键命令：`python scripts/build_dashboard.py --workbook data/source/dashboard-source.xlsm --out docs/data/dashboard.json`、`python -m http.server 4173 --directory docs`
- 验证结果：已完成 Excel 结构梳理；已生成静态页面所需 JSON；已具备本地预览与 `GitHub Pages` 自动发布基础
- 回滚方法：删除本次新增的站点、脚本、报告与工作流文件，并移除 `data/source/dashboard-source.xlsm`
- 关联提交（如有）：待补充
- 备注：`Django` 不适合直接部署到 `GitHub Pages`，当前实现改用静态站点方案

## 2026-04-07 17:41
- 需求目标：删除源工作簿副本中的废弃工作表 `NEV大区汇总`
- 改动内容：从 `data/source/dashboard-source.xlsm` 移除 `NEV大区汇总` 工作表；重新生成 `docs/data/dashboard.json`；同步更新分析文档与项目说明
- 涉及文件：`data/source/dashboard-source.xlsm`、`docs/data/dashboard.json`、`reports/excel_analysis.md`、`scripts/build_dashboard.py`、`README.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -c "from openpyxl import load_workbook; ..."`、`python scripts/build_dashboard.py --workbook data/source/dashboard-source.xlsm --out docs/data/dashboard.json`
- 验证结果：源工作簿副本现为 8 张表；数据抽取脚本重新执行通过
- 回滚方法：从未删除该工作表的原始 Excel 再复制一份到 `data/source/dashboard-source.xlsm`
- 关联提交（如有）：待补充
- 备注：仅修改仓库内副本，未动桌面原始文件

## 2026-04-07 17:59
- 需求目标：解决默认 `python -m http.server` 在访问 `/docs`、`/AI_Digest` 等路径时返回 404，导致本地预览“运行不了”
- 改动内容：新增 `scripts/serve_dashboard.py`，使用 `ThreadingHTTPServer` 定向到 `docs/` 并在干净 URL 缺少物理文件时回退到 `index.html`；更新 `README.md` 与 `SCRIPTS.md` 说明新的预览脚本
- 涉及文件：`scripts/serve_dashboard.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python scripts/serve_dashboard.py --port 4173`（新增脚本的使用方式）、`python - <<...`（模拟请求 `/`、`/docs`、`/AI_Digest` 验证回退）
- 验证结果：通过引入脚本后的临时服务器测试，`/`、`/docs`、`/AI_Digest` 均返回 200 并加载同一个仪表盘
- 回滚方法：删除 `scripts/serve_dashboard.py` 并将 `README.md`、`SCRIPTS.md` 恢复到仅记录默认 `http.server` 的版本
- 关联提交（如有）：待补充
- 备注：本地预览默认提示「按 Ctrl+C 退出」，避免悬挂后台进程

## 2026-04-17 14:45
- 需求目标：理解 `AI_Digest` 项目逻辑，并基于当前代码与数据产出一份可直接汇报的 PPT，覆盖功能介绍、架构逻辑、可行性分析、风险与建议
- 改动内容：新增 `scripts/generate_project_presentation.py`，基于仓库内 `dashboard.json` / `dashboard.summary.json` 与 Office 模板生成 `pptx` 汇报文件；新增 `reports/AI_Digest_Project_Analysis_2026-04-17.pptx`
- 涉及文件：`scripts/generate_project_presentation.py`、`reports/AI_Digest_Project_Analysis_2026-04-17.pptx`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest discover -s tests -v`、`python -X utf8 scripts/build_dashboard.py --workbook data/source/NEV+ICE_xsai.xlsm --arrival-workbook data/source/NEV+ICE_ldai.xlsx --out docs/data/dashboard.json --summary-out docs/data/dashboard.summary.json`、`python -X utf8 scripts/generate_project_presentation.py`
- 验证结果：`8` 个单元测试通过；`dashboard.json` 与 `dashboard.summary.json` 构建结果均为 `unchanged`；已生成 `10` 页 PPT，Zip 结构检查通过
- 回滚方法：删除 `scripts/generate_project_presentation.py` 与 `reports/AI_Digest_Project_Analysis_2026-04-17.pptx`，并移除本条变更记录
- 关联提交（如有）：待补充
- 备注：PPT 采用 Office 模板骨架 + Open XML 生成，避免依赖本机 PowerPoint COM 或额外第三方库

## 2026-04-17 17:16
- 需求目标：基于 `AI_Digest` 当前项目与数据，生成一份偏“效果呈现”的 PPT，不涉及代码实现细节，由工具自行决定内容结构
- 改动内容：新增 `scripts/generate_showcase_presentation.py`，基于仓库内 `dashboard.json` / `dashboard.summary.json` 生成效果展示版 PPT；新增 `reports/AI_Digest_Effect_Showcase_2026-04-17.pptx`
- 涉及文件：`scripts/generate_showcase_presentation.py`、`reports/AI_Digest_Effect_Showcase_2026-04-17.pptx`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m py_compile scripts/generate_showcase_presentation.py`、`python -X utf8 scripts/generate_showcase_presentation.py`
- 验证结果：已生成 `8` 页 PPT；Zip 结构检查通过；已完成一次内容 QA 与一次版式收敛修正
- 回滚方法：删除 `scripts/generate_showcase_presentation.py` 与 `reports/AI_Digest_Effect_Showcase_2026-04-17.pptx`，并移除本条变更记录
- 关联提交（如有）：待补充
- 备注：PPT 聚焦项目价值、页面观感、看板矩阵、最新业务快照与使用效果，避免展开代码层说明
## 2026-04-20 00:00
- 需求目标：将当前工作上下文切换到 `AI_Digest` 项目目录。
- 改动内容：确认当前工作目录为 `D:\WorkCode\AI_Digest`，并按项目规则读取根目录 `DEV_CHANGELOG.md`、`SCRIPTS.md` 与 Markdown 文件列表；未修改项目代码。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Get-ChildItem -Path d:\WorkCode\AI_Digest -Filter *.md | Select-Object -ExpandProperty Name`、`Get-Content -Path d:\WorkCode\AI_Digest\DEV_CHANGELOG.md -TotalCount 200`、`Get-Content -Path d:\WorkCode\AI_Digest\SCRIPTS.md -TotalCount 250`、`Get-Location | Select-Object -ExpandProperty Path`
- 验证结果：当前工作目录已确认为 `D:\WorkCode\AI_Digest`，后续可在该目录继续执行任务。
- 回滚方法：删除本条变更记录；如需执行删除，必须先获得明确授权。
- 关联提交（如有）：待补充
- 备注：本次为上下文切换与规则读取，无代码实现与测试变更。
## 2026-04-20 14:28
- 需求目标：将“月度对照表”顶部指标摘要从表格区域拆分出来，并合并到趋势图同一卡片容器中，位置放在趋势图上方。
- 改动内容：调整 `docs/assets/app.js`，新增 `renderTrendSummary()`，将趋势摘要改为在 `.chart-card` 内、`.chart-wrap` 之前渲染；同步修改 `docs/assets/styles.css`，为图表卡中的摘要增加间距，并让来店场景与移动端样式继续适配新的摘要容器位置。
- 涉及文件：`docs/assets/app.js`、`docs/assets/styles.css`、`DEV_CHANGELOG.md`
- 关键命令：`rg -n "月度对照表|4月全车有效线索趋势|累计本期实绩|当日本期实绩" -S .`、`git diff -- docs/assets/app.js docs/assets/styles.css`
- 验证结果：代码差异已确认，摘要卡片不再由表格组件渲染，而是进入趋势图卡片；尝试执行 `node --check docs\assets\app.js` 进行语法检查，但当前环境缺少 `node` 命令，未能完成该项验证。
- 回滚方法：回退 `docs/assets/app.js`、`docs/assets/styles.css` 与本条变更记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：本次未启动浏览器进行页面视觉验收，建议后续在本地预览页确认实际排版效果。
## 2026-04-20 14:35
- 需求目标：移除页面中所有标题上方的英文小标题文案。
- 改动内容：更新 `docs/index.html`，删除页面主标题与区块标题模板中的英文小标题节点；更新 `docs/assets/app.js`，移除 `dashboard-kicker`、`section-label` 的渲染与赋值逻辑；更新 `docs/assets/styles.css`，清理对应样式选择器。
- 涉及文件：`docs/index.html`、`docs/assets/app.js`、`docs/assets/styles.css`、`DEV_CHANGELOG.md`
- 关键命令：`rg -n "dashboard-kicker|section-label|Daily Brief|toUpperCase\\(" docs\\assets\\app.js docs\\assets\\styles.css docs\\index.html`、`git diff -- docs/index.html docs/assets/app.js docs/assets/styles.css`
- 验证结果：相关英文小标题节点与渲染入口已移除，检索结果确认 `dashboard-kicker`、`section-label`、`Daily Brief` 与标题上方英文赋值逻辑均已从相关文件中清除。
- 回滚方法：回退 `docs/index.html`、`docs/assets/app.js`、`docs/assets/styles.css` 与本条变更记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：本次未启动浏览器进行视觉验收，建议刷新本地页面确认标题间距是否符合预期。
## 2026-04-20 14:35
- 需求目标：将“全车有效线索管控”页面内容区标题改为“全车系线索”，并将其移动到“月度对照表”所在上一级容器中。
- 改动内容：更新 `docs/assets/app.js`，为 `lead-control` dashboard 增加展示层标题策略：取消该页顶部 `dashboard-header` 标题渲染，并将首个 section 的标题注入为“全车系线索”，使标题显示在“月度对照表”的父级容器顶部。
- 涉及文件：`docs/assets/app.js`、`DEV_CHANGELOG.md`
- 关键命令：`rg -n "全车有效线索管控|全车系线索|月度对照表|dashboard-title|section-title" docs\\assets\\app.js docs\\index.html docs\\data\\dashboard.json`、`git diff -- docs/assets/app.js`
- 验证结果：已确认 `lead-control` 页面改为不渲染顶部大标题，并将首个区块标题设置为“全车系线索”；本次未启动浏览器做实际页面验收。
- 回滚方法：回退 `docs/assets/app.js` 与本条变更记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：侧边栏按钮与原始数据文案未改动，本次仅调整页面内容区的展示位置与标题文本。
## 2026-04-20 14:55
- 需求目标：将 `NEV 线索趋势` 改为 `NEV 线索`，并将下方 `NEV 总盘` 及其英文标题一并替换。
- 改动内容：更新 `docs/assets/app.js`，新增 dashboard 展示标题映射 `getDisplayDashboardTitle()`，将 `nev` 页签与内容区标题统一显示为 `NEV 线索`；扩展 `getDisplaySections()`，将 `nev` 首个区块标题替换为 `NEV 线索` 并清空 `sectionLabel`，避免继续显示原先的 `NEV 总盘` 与英文小标题。
- 涉及文件：`docs/assets/app.js`、`DEV_CHANGELOG.md`
- 关键命令：`rg -n "getDisplayDashboardTitle|NEV 线索|NEV 总盘|dashboard-kicker|section-label" docs\\assets\\app.js docs\\assets\\styles.css docs\\index.html`、`git diff -- docs/index.html docs/assets/app.js docs/assets/styles.css DEV_CHANGELOG.md`
- 验证结果：代码检索已确认 `NEV` 页标题映射与首个区块标题替换逻辑已写入展示层；英文小标题模板入口已移除；本次未启动浏览器做页面视觉验收。
- 回滚方法：回退 `docs/assets/app.js` 与本条变更记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：本次仅调整前端展示层，不修改 `docs/data/dashboard.json` 原始数据。

## 2026-04-20 15:29
- 需求目标：删除 `NEV` 页面内容区顶部重复显示的第一个大标题，仅保留下方卡片内的 `NEV 线索` 标题。
- 改动内容：更新 `docs/assets/app.js`，将 dashboard 标题渲染条件改为当其与首个 section 标题重复时不渲染，并继续保留 `lead-control` 页面对 dashboard 标题的隐藏策略。
- 涉及文件：`docs/assets/app.js`、`DEV_CHANGELOG.md`
- 关键命令：`git diff -- docs/assets/app.js`、`Get-Date -Format "yyyy-MM-dd HH:mm"`
- 验证结果：代码差异已确认，`nev` 页面会因为 dashboard 标题与首个 section 标题同为 `NEV 线索` 而自动隐藏顶部大标题；未启动浏览器做页面目视验收。
- 回滚方法：回退 `docs/assets/app.js` 与本条 `DEV_CHANGELOG.md` 记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：该规则同时避免未来其他 dashboard 再出现标题与首块内容重复显示的问题。

## 2026-04-20 15:33
- 需求目标：将 `ICE 线索趋势` 改为 `ICE 线索`，替换原来的 `ICE 总盘`，并删除顶部重复显示的大标题。
- 改动内容：更新 `docs/assets/app.js`，为 `ice` dashboard 增加展示标题映射 `ICE 线索`，并将首个 section 标题同步替换为 `ICE 线索`，从而复用已有的重复标题隐藏逻辑。
- 涉及文件：`docs/assets/app.js`、`DEV_CHANGELOG.md`
- 关键命令：`rg -n "ICE 线索趋势|ICE 线索|ICE 总盘|getDisplayDashboardTitle|getDisplaySections" docs\assets\app.js docs\data\dashboard.json`、`git diff -- docs/assets/app.js DEV_CHANGELOG.md`
- 验证结果：代码差异已确认，`ice` 页面顶部 dashboard 标题会与首个 section 标题统一为 `ICE 线索`，因此顶部大标题将自动不再渲染；未启动浏览器做页面目视验收。
- 回滚方法：回退 `docs/assets/app.js` 与本条 `DEV_CHANGELOG.md` 记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：本次仍仅调整前端展示层，不修改 `docs/data/dashboard.json` 中的原始标题文本。

## 2026-04-20 15:59
- 需求目标：将两处趋势图文案分别改为 `4 月NEV 新增线索趋势` 与 `4 月ICE 有效线索趋势`，并推送到远端仓库。
- 改动内容：更新 `docs/data/dashboard.json` 中 `nev` 与 `ice` 首个趋势图的 `chartTitle`，移除原文案中的 `总盘` 字样，使页面截图文案与当前标题策略保持一致。
- 涉及文件：`docs/data/dashboard.json`、`DEV_CHANGELOG.md`
- 关键命令：`rg -n "4 月NEV 总盘新增线索趋势|4 月ICE 总盘有效线索趋势|4 月NEV|4 月ICE" docs\data\dashboard.json docs\assets\app.js`、`git diff -- docs\data\dashboard.json DEV_CHANGELOG.md`
- 验证结果：代码检索已确认两处 `chartTitle` 文案已替换为目标文本；未启动浏览器做页面目视验收。
- 回滚方法：回退 `docs/data/dashboard.json` 与本条 `DEV_CHANGELOG.md` 记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：本次仅修改静态数据文案，不涉及 `docs/assets/app.js` 的展示逻辑调整。

## 2026-04-20 16:07
- 需求目标：解决趋势图文案修改后页面仍未生效的问题，并确保部署后继续保持 `4 月NEV 新增线索趋势` 与 `4 月ICE 有效线索趋势`。
- 改动内容：定位到 `GitHub Pages` 工作流会在推送后重新运行 `scripts/build_dashboard.py` 覆盖 `docs/data/dashboard.json`；因此改为更新 `scripts/build_dashboard.py` 的趋势图标题生成逻辑，仅对 `NEV 总盘 + 新增线索` 与 `ICE 总盘 + 有效线索` 做标题归一化，再重新生成 `docs/data/dashboard.json` 与 `docs/data/dashboard.summary.json`。
- 涉及文件：`scripts/build_dashboard.py`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 scripts/build_dashboard.py --workbook data/source/NEV+ICE_xsai.xlsm --arrival-workbook data/source/NEV+ICE_ldai.xlsx --out docs/data/dashboard.json --summary-out docs/data/dashboard.summary.json`、`rg -n "4 月NEV 新增线索趋势|4 月ICE 有效线索趋势|4 月NEV 总盘新增线索趋势|4 月ICE 总盘有效线索趋势" docs\data\dashboard.json scripts\build_dashboard.py`
- 验证结果：重建后的 `docs/data/dashboard.json` 已确认输出目标文案；`docs/data/dashboard.summary.json` 同步记录本次构建状态为 `updated`；后续工作流重建时不会再把文案打回旧值。
- 回滚方法：回退 `scripts/build_dashboard.py`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json` 与本条 `DEV_CHANGELOG.md` 记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：本次修复的是生成源头而非静态产物补丁，避免部署流程再次覆盖文案。

## 2026-04-20 16:43
- 需求目标：增加一个全局一键截图功能，批量导出各板块趋势图区域到用户选择的本地文件夹，并跳过 `4 月ICE 有效线索趋势`。
- 改动内容：更新 `docs/index.html`，在侧边栏新增截图工具入口；更新 `docs/assets/styles.css`，补充截图按钮、状态提示和离屏渲染容器样式；更新 `docs/assets/app.js`，新增基于 `showDirectoryPicker()` 的批量截图流程、离屏渲染导出 PNG 逻辑、文件名清洗规则及 `ICE` 总盘跳过策略。
- 涉及文件：`docs/index.html`、`docs/assets/styles.css`、`docs/assets/app.js`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest discover -s tests -v`、`rg -n "capture-all-button|handleGlobalTrendCapture|showDirectoryPicker|capture-stage|buildTrendCaptureJobs|shouldSkipTrendCapture" docs\index.html docs\assets\app.js docs\assets\styles.css`
- 验证结果：项目现有 `8` 个单元测试通过；代码检索已确认截图入口、批量导出逻辑、文件夹选择能力和离屏截图容器均已接入；由于当前环境缺少浏览器自动化验收，本次未实际点击按钮完成端到端截图测试。
- 回滚方法：回退 `docs/index.html`、`docs/assets/styles.css`、`docs/assets/app.js` 与本条 `DEV_CHANGELOG.md` 记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：截图功能依赖浏览器 `File System Access API`，建议在最新版 Chrome / Edge 且通过 `localhost` 或 `https` 环境使用。

## 2026-04-20 16:55
- 需求目标：修复一键截图时出现 `Tainted canvases may not be exported` 导致导出失败的问题。
- 改动内容：更新 `docs/assets/app.js`，移除基于 `foreignObject` 的整块 DOM 转 PNG 方案，改为生成纯 SVG 的趋势图导出卡片，再安全转换为 PNG；同步清理 `docs/assets/styles.css` 中已不再需要的离屏渲染容器样式。
- 涉及文件：`docs/assets/app.js`、`docs/assets/styles.css`、`DEV_CHANGELOG.md`
- 关键命令：`rg -n "renderTrendCardToPng|buildTrendCardExportSvg|buildTrendChartExportMarkup|buildLegendLayout|escapeXml" docs\assets\app.js`、`python -X utf8 -m unittest discover -s tests -v`
- 验证结果：项目现有 `8` 个单元测试通过；代码层已不再使用会污染 canvas 的 `foreignObject` 导出链路；由于当前环境缺少浏览器端自动化验收，本次未实际点击按钮复测导出成功结果。
- 回滚方法：回退 `docs/assets/app.js`、`docs/assets/styles.css` 与本条 `DEV_CHANGELOG.md` 记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：新的导出方式会生成一张结构化的趋势图卡片 PNG，目标是规避浏览器安全限制而不是逐像素复制当前 DOM。

## 2026-04-20 17:01
- 需求目标：继续修复截图导出仍触发 canvas 污染的问题，并提高浏览器兼容性。
- 改动内容：更新 `docs/assets/app.js`，将 SVG 图片加载方式从 `blob:` URL 改为内联 `data:image/svg+xml`，并为 `Image` 显式设置 `crossOrigin = "anonymous"`；同时补充针对 canvas 污染异常的定向报错提示。
- 涉及文件：`docs/assets/app.js`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest discover -s tests -v`、`git diff -- docs/assets/app.js`
- 验证结果：项目现有 `8` 个单元测试通过；代码差异已确认导出链路改为内联 SVG 数据 URL；由于当前环境缺少浏览器端自动化验收，本次未实际点击按钮复测。
- 回滚方法：回退 `docs/assets/app.js` 与本条 `DEV_CHANGELOG.md` 记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：如果个别浏览器仍然严格拦截，下一步应改为完全基于 Canvas API 手工绘制导出卡片，不再经过 `Image` 解码 SVG。

## 2026-04-20 17:19
- 需求目标：在推送前完成“一键截图趋势图”功能的真实浏览器自测，确认批量导出链路可用。
- 改动内容：未修改功能代码；补充一次基于本地 HTTP 服务与 Playwright 的端到端验收，真实点击页面上的 `一键截图趋势图` 按钮，并通过模拟 `showDirectoryPicker()` 将导出的 PNG 写入本地临时目录。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest discover -s tests -v`、`python -X utf8 - <<'PY' ... PY`
- 验证结果：单元测试 `8/8` 通过；浏览器端真实导出成功，状态文案为“截图完成，已保存 8 张趋势图到所选文件夹，已跳过 4 月ICE 有效线索趋势。”；临时目录内共生成 `8` 张 PNG，且未导出被要求跳过的 `4 月ICE 有效线索趋势`。
- 回滚方法：删除本条 `DEV_CHANGELOG.md` 记录即可。
- 关联提交（如有）：待补充
- 备注：自动化验收过程中出现 1 条静态资源 `404` 控制台日志，但不影响页面加载与截图导出流程。

## 2026-04-20 17:22
- 需求目标：将已完成真实验收的截图导出修复提交并推送到 GitHub。
- 改动内容：仅提交 `docs/assets/app.js` 与 `DEV_CHANGELOG.md`；创建提交 `743d611`，并推送到远端 `origin/main`。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`git add docs/assets/app.js DEV_CHANGELOG.md`、`git commit -m "Fix screenshot export compatibility"`、`git push origin main`
- 验证结果：远端推送成功，`main` 分支已从 `204c88c` 更新到 `743d611`。
- 回滚方法：如需撤回，基于提交 `743d611` 执行新的反向提交，不直接改写远端历史。
- 关联提交（如有）：`743d611`
- 备注：仓库内存在未跟踪的 `pptx` 与脚本文件，本次未纳入提交。

## 2026-04-20 17:45
- 需求目标：修复一键截图导出时趋势图右侧被裁切、日期轴只显示到 `4/22` 的问题。
- 改动内容：更新 `docs/assets/app.js`，将导出卡片宽度从固定 `1120` 改为至少覆盖完整趋势图 SVG 宽度，避免趋势图内容超出卡片边界后被裁切。
- 涉及文件：`docs/assets/app.js`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest discover -s tests -v`、`python -X utf8 - <<'PY' ... PY`
- 验证结果：单元测试 `8/8` 通过；真实浏览器自动化复测中，一键截图成功导出 `8` 张 PNG，首张截图尺寸为 `3232x1756`，其余趋势图截图宽度同样扩展到 `3232`，不再沿用此前会截断右侧内容的较窄导出宽度。
- 回滚方法：回退 `docs/assets/app.js` 与本条 `DEV_CHANGELOG.md` 记录到修改前状态。
- 关联提交（如有）：待补充
- 备注：自动化复测过程中仍出现 1 条静态资源 `404` 控制台日志，但不影响页面加载与截图导出结果。
## 2026-04-23 16:05
- 需求 / 目标：将页面中的 `全国来店日趋势` 文案改为 `全车系来店日趋势`，并将趋势图标题 `4月全国来店日趋势` 改为 `4月全车系来店日趋势` 后推送到 GitHub。
- 改动内容：更新 `scripts/build_dashboard.py` 中来店页面标题与趋势图标题的生成文案，并同步重建 `docs/data/dashboard.json` 发布产物。
- 涉及文件：`scripts/build_dashboard.py`、`docs/data/dashboard.json`
- 关键命令：`python -X utf8 scripts\\build_dashboard.py --workbook data\\source\\NEV+ICE_xsai.xlsm --arrival-workbook data\\source\\NEV+ICE_ldai.xlsx --out docs\\data\\dashboard.json`
- 验证结果：已确认 `scripts/build_dashboard.py` 中来店页面标题生成为 `全车系来店日趋势`，并且 `docs/data/dashboard.json` 中 `title = "全车系来店日趋势"`、`chartTitle = "4月全车系来店日趋势"`。
- 回滚方法：回退本次 `build_dashboard.py` 与 `dashboard.json` 文案变更。
- 关联提交（如有）：待补充
- 备注：仅调整页面展示文案，不改动底层数据与工作表结构。

## 2026-04-24 09:45
- 需求 / 目标：让定时任务在更新成功后可自动发布到 GitHub Pages，同时本轮先只做本地验证，不实际推送今天的数据。
- 改动内容：为 `scripts/scheduled_update_runner.py` 增加 `auto publish` 参数、发布步骤调用与结果落盘；为 `scripts/register_daily_update_task.ps1` 增加 `-AutoPublish/-PublishRemote/-PublishBranch` 注册参数；补充 `tests/test_scheduled_update_runner.py` 覆盖自动发布成功与失败场景；同步更新 `README.md` 与 `SCRIPTS.md` 说明。
- 涉及文件：`scripts/scheduled_update_runner.py`、`scripts/register_daily_update_task.ps1`、`tests/test_scheduled_update_runner.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m py_compile scripts\\scheduled_update_runner.py tests\\test_scheduled_update_runner.py`、`python -X utf8 -m unittest tests.test_scheduled_update_runner -v`
- 验证结果：`ScheduledUpdateRunner` 相关单测 `14/14` 通过；自动发布分支已确认只在显式开启 `--auto-publish` / `-AutoPublish` 时执行，测试阶段仅通过 mock 验证，未触发真实 `git push`。
- 回滚方法：回退本次 `scheduled_update_runner.py`、`register_daily_update_task.ps1`、相关测试与文档变更。
- 关联提交（如有）：待补充
- 备注：后续若让 `09:01` 的 `SYSTEM` 静默任务也自动发布，Git 凭据必须对 `SYSTEM` 可用，不然会出现“更新成功、推送失败”的经典二段式翻车。
## 2026-04-24 09:55
- 需求 / 目标：安排一次锁屏场景下的静默更新测试，在 `2026-04-24 09:55` 由临时计划任务拉起静默更新程序，并在执行后自动删除该测试任务。
- 改动内容：新增 `scripts/run_silent_test_once.ps1` 作为一次性静默测试包装脚本；以 `SYSTEM` 身份注册临时计划任务 `AI_Digest_Silent_Test_20260424_0955`，触发时间为 `2026-04-24 09:55:00`，脚本执行完成后会自注销该任务；同步登记 `SCRIPTS.md`。
- 涉及文件：`scripts/run_silent_test_once.ps1`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`schtasks.exe /Create /TN AI_Digest_Silent_Test_20260424_0955 ... /ST 09:55 /SD 2026/04/24 /RU SYSTEM /RL HIGHEST /F`、`[scriptblock]::Create((Get-Content scripts\\run_silent_test_once.ps1 -Raw -Encoding utf8))`
- 验证结果：`2026-04-24 09:53:03` 确认当前时间后成功注册测试任务；`schtasks /Query` 显示 `Next Run Time = 2026/4/24 9:55:00`、`Run As User = SYSTEM`、`Status = Ready`；测试脚本语法解析通过。
- 回滚方法：若测试前需要取消，可执行 `schtasks.exe /Delete /TN AI_Digest_Silent_Test_20260424_0955 /F`；正常情况下脚本会在执行后自删任务。
- 关联提交（如有）：待补充
- 备注：本次测试针对“锁屏”场景，不是 `Sleep`；锁屏不影响任务运行，休眠才会真把活一起睡过去。
## 2026-04-24 10:03
- 需求 / 目标：将锁屏静默更新自动发布测试的触发时间从已过期时点顺延到新的可执行时间。
- 改动内容：删除已过期的临时测试任务 `AI_Digest_Silent_Test_20260424_1000`，重新注册一次性任务 `AI_Digest_Silent_Test_20260424_1005`，保持 `SYSTEM`、静默更新、自动发布到 `origin/main` 的配置不变。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Register-ScheduledTask -TaskName AI_Digest_Silent_Test_20260424_1005 ... -At 2026-04-24T10:05:00`
- 验证结果：查询结果显示 `NextRunTime = 2026/4/24 10:05:00`，任务为新的临时测试任务且待运行。
- 回滚方法：执行 `Unregister-ScheduledTask -TaskName AI_Digest_Silent_Test_20260424_1005 -Confirm:$false` 取消本次测试；正常情况下脚本执行后会自删。
- 关联提交（如有）：待补充
- 备注：这次只是顺延测试时间，没有改正式日常计划任务。
## 2026-04-24 10:11
- 需求 / 目标：跟踪 `AI_Digest_Silent_Test_20260424_1005` 锁屏静默更新自动发布测试的完成情况。
- 改动内容：未修改业务代码；读取 `20260424_100501_178677/result.json`、`scheduled_update.log`、`docs/data/dashboard.summary.json` 与临时任务状态，确认静默更新成功完成、本地数据产物已更新，但自动发布在 Git 安全目录校验阶段失败；同时确认临时测试任务已自删。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Get-Content .runtime\\scheduled_update\\20260424_100501_178677\\result.json`、`Get-Content .runtime\\scheduled_update\\20260424_100501_178677\\scheduled_update.log`、`Get-ScheduledTask -TaskName AI_Digest_Silent_Test_20260424_1005`
- 验证结果：测试于 `2026-04-24 10:05:01` 启动并在 `2026-04-24 10:08:39` 完成本地更新，`dashboard.json` / `dashboard.summary.json` 已更新到业务日期 `2026-04-23`；自动发布失败原因为 `git` 报错 `fatal: detected dubious ownership in repository at 'D:/WorkCode/AI_Digest'`；临时任务 `AI_Digest_Silent_Test_20260424_1005` 已不存在，说明脚本已按预期执行完自删。
- 回滚方法：无需回滚，本次为测试跟踪记录。
- 关联提交（如有）：待补充
- 备注：这次不是锁屏场景失效，而是 `SYSTEM` 账号执行 `git` 时把仓库所有权判成了可疑目录，自动发布卡死在安全校验这一步。
## 2026-04-24 10:13
- 需求 / 目标：继续推进锁屏静默自动发布测试，绕开 `SYSTEM` 账号下 Git/SSH 环境缺失导致的自动发布失败。
- 改动内容：核对仓库远端与 Git 配置后，确认当前仓库使用 `git@github.com:Django604/AI_Digest.git` SSH 远端，且 `safe.directory` 仅配置在当前登录用户的 `C:\Users\sj-liangcg\.gitconfig`；据此放弃继续用 `SYSTEM` 做自动发布测试，改为注册一次性任务 `AI_Digest_Silent_User_Test_20260424_1015`，在 `2026-04-24 10:15:00` 以当前登录用户的 `Interactive` 身份静默执行并自动发布到 `origin/main`。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`git -C .\\AI_Digest remote -v`、`git -C .\\AI_Digest config --show-origin --get-all safe.directory`、`Register-ScheduledTask -TaskName AI_Digest_Silent_User_Test_20260424_1015 ... -UserId <当前用户> -LogonType Interactive`
- 验证结果：已确认远端为 SSH 地址、用户级 `safe.directory` 存在；新的临时任务查询结果显示 `NextRunTime = 2026/4/24 10:15:00`，后续可在锁屏状态下复用当前用户的 Git 安全目录与 SSH 推送环境执行测试。
- 回滚方法：执行 `Unregister-ScheduledTask -TaskName AI_Digest_Silent_User_Test_20260424_1015 -Confirm:$false` 取消本次测试；正常情况下脚本执行后会自删。
- 关联提交（如有）：待补充
- 备注：这次改的是测试执行身份，不是业务代码；锁屏没问题，`SYSTEM` 才是那个被 Git 和 SSH 联手嫌弃的倒霉蛋。
## 2026-04-24 10:20
- 需求 / 目标：排查 `AI_Digest_Silent_User_Test_20260424_1015` 为何在锁屏静默自动发布测试中途停止。
- 改动内容：未修改业务代码；读取 `20260424_101501_458054/scheduled_update.log`、`run_meta.json`，并查询任务计划状态与事件日志，确认该任务在 `ICE 全国按日 + 十五代轩逸` 阶段中途退出，未写出 `result.json`。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Get-Content .runtime\\scheduled_update\\20260424_101501_458054\\scheduled_update.log`、`Get-ScheduledTask -TaskName AI_Digest_Silent_User_Test_20260424_1015 | Get-ScheduledTaskInfo`、`Get-WinEvent -LogName Microsoft-Windows-TaskScheduler/Operational`
- 验证结果：任务于 `2026-04-24 10:15:00` 启动，`2026-04-24 10:16:10` 被任务计划器记录为结束，`LastTaskResult = 3221225786 (0xC000013A)`；日志停在 `ICE 全国按日 + 十五代轩逸` 刚启动的位置，说明这次不是正常脚本收尾，而是进程被外部中断；自动发布阶段尚未执行到。
- 回滚方法：无需回滚，本次为诊断记录。
- 关联提交（如有）：待补充
- 备注：当前证据更像是“用户态交互式 PowerShell 任务在锁屏场景下被系统/会话中断”，不是业务脚本自己报错退出。
## 2026-04-24 10:28
- 需求 / 目标：回到 `SYSTEM` 静默自动发布方案，并先补齐 `safe.directory` 与 SSH 推送凭据链路。
- 改动内容：提权检查 `C:\Users\sj-liangcg\.ssh`，确认 GitHub SSH 配置使用 `id_ed25519_github` 且走 `ssh.github.com:443`；将 `D:/WorkCode/AI_Digest` 写入系统级 Git `safe.directory`；把仓库本地 `core.sshCommand` 固定为 `ssh -F C:/Users/sj-liangcg/.ssh/config -o UserKnownHostsFile=C:/Users/sj-liangcg/.ssh/known_hosts`；新增 `scripts/probe_system_git_publish.ps1` 并通过一次性 `SYSTEM` 任务完成 `ls-remote` 与 `push --dry-run` 探针验证；移除旧的用户态临时测试任务。
- 涉及文件：`scripts/probe_system_git_publish.ps1`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`git config --system --add safe.directory D:/WorkCode/AI_Digest`、`git -C .\\AI_Digest config core.sshCommand "ssh -F C:/Users/sj-liangcg/.ssh/config -o UserKnownHostsFile=C:/Users/sj-liangcg/.ssh/known_hosts"`、`Register-ScheduledTask -TaskName AI_Digest_System_Git_Probe_20260424_1028 ...`
- 验证结果：`SYSTEM` 探针输出文件显示 `system-safe-directory`、`repo-ssh-command`、`git ls-remote origin`、`git push --dry-run origin HEAD:main` 全部成功，`overallSuccess = true`；说明 `SYSTEM` 账号下的 GitHub SSH 与推送权限链路已打通。
- 回滚方法：执行 `git -C D:\\WorkCode\\AI_Digest config --unset core.sshCommand` 取消仓库级 SSH 固定；执行 `git config --system --unset-all safe.directory D:/WorkCode/AI_Digest` 移除系统级安全目录；删除 `scripts/probe_system_git_publish.ps1` 与相关文档记录。
- 关联提交（如有）：待补充
- 备注：这次终于不是嘴上说“应该能推”，而是让 `SYSTEM` 本人去跑了 `push --dry-run`，结果它老老实实回了 `Everything up-to-date`。

## 2026-05-02 00:32
- 需求 / 目标：进入 `AI_Digest` 项目目录，仅完成工作上下文切换。
- 改动内容：读取项目根目录 `DEV_CHANGELOG.md`、`SCRIPTS.md`、`README.md`，确认当前工作目录为 `D:\WorkCode\AI_Digest`，未修改业务代码。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Get-ChildItem -Name *.md`、`Get-Content -Raw DEV_CHANGELOG.md`、`Get-Content -Raw SCRIPTS.md`、`Get-Content -Raw README.md`、`Get-Location`
- 验证结果：已确认当前工作目录为 `D:\WorkCode\AI_Digest`
- 回滚方法：删除本条变更记录
- 关联提交（如有）：待补充
- 备注：本次仅切换上下文，未启动服务、未运行测试、未修改代码

## 2026-05-02 00:42
- 需求 / 目标：基于已更新的 5 月目标数据刷新网页数据，生成 5 月月份页面，并保留 4 月线索与来店历史供网页查询。
- 改动内容：执行 `scripts/build_dashboard.py` 重建当前 `dashboard.json` 与 `dashboard.summary.json`，生成 `docs/data/monthly/2026-05/` 月度快照并更新 `docs/data/monthly/index.json`；同时更新 `tests/test_build_dashboard.py`，将月度归档断言改为跟随 `reportDate` 与上月归档数据，避免换月后测试写死 4 月而失效。
- 涉及文件：`data/source/NEV+ICE_xsai.xlsm`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/index.json`、`docs/data/monthly/2026-05/dashboard.json`、`docs/data/monthly/2026-05/dashboard.summary.json`、`tests/test_build_dashboard.py`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 scripts\build_dashboard.py --workbook data\source\NEV+ICE_xsai.xlsm --arrival-workbook data\source\NEV+ICE_ldai.xlsx --out docs\data\dashboard.json --summary-out docs\data\dashboard.summary.json`、`python -X utf8 -m unittest tests.test_build_dashboard tests.test_serve_dashboard -v`
- 验证结果：已确认当前报表日期为 `2026-05-01`，`docs/data/monthly/index.json` 中 `latestMonth = 2026-05` 且同时保留 `2026-04` 与 `2026-05` 两个月份入口；相关测试 `22/22` 全部通过。
- 回滚方法：回退本次 `dashboard` 数据文件、`docs/data/monthly/2026-05/` 快照、`docs/data/monthly/index.json` 与 `tests/test_build_dashboard.py` 改动。
- 关联提交（如有）：待补充
- 备注：本次未推送远端；工作区中 `scripts/scheduled_update_runner.py`、`tests/test_scheduled_update_runner.py` 等无关改动保持原样未处理。

## 2026-05-02 09:39
- 需求 / 目标：进入 `AI_Digest` 项目目录，完成当前工作上下文切换。
- 改动内容：确认当前工作目录为 `D:\WorkCode\AI_Digest`，未修改业务代码。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`Get-Location`
- 验证结果：已确认当前工作目录为 `D:\WorkCode\AI_Digest`
- 回滚方法：删除本条变更记录
- 关联提交（如有）：待补充
- 备注：本次仅切换上下文，未启动服务、未运行测试、未修改代码

## 2026-05-02 09:43
- 需求 / 目标：修复网页提示“数据已是最新”但页面未切到 5 月、且月内修改目标工作簿后手动更新会被误判跳过的问题。
- 改动内容：更新 `scripts/serve_dashboard.py`，让手动更新前的“是否已是最新”判断同时校验 `dashboard.summary.json` 中记录的 `workbookModifiedAt` 与 `arrivalWorkbookModifiedAt` 是否仍与当前源工作簿一致，避免仅凭 `reportDate` 相同就跳过重建；更新 `docs/assets/app.js`，在网页手动更新成功后统一重新加载当前月数据，而不是停留在之前选中的历史归档页；补充 `tests/test_serve_dashboard.py`，覆盖“源工作簿未变化时可跳过”和“同业务日内工作簿已变化时不得跳过”两类场景。
- 涉及文件：`scripts/serve_dashboard.py`、`docs/assets/app.js`、`tests/test_serve_dashboard.py`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest tests.test_serve_dashboard -v`、`python -X utf8 -m py_compile scripts\serve_dashboard.py`
- 验证结果：`tests.test_serve_dashboard` 共 `9/9` 通过；确认修复后，若当前月工作簿内容发生变更，手动更新不会再仅因 `reportDate` 相同而跳过，且更新成功后页面会回到当前月视图。
- 回滚方法：回退上述 `serve_dashboard.py`、`app.js`、`test_serve_dashboard.py` 与本条日志记录。
- 关联提交（如有）：待补充
- 备注：本次未处理工作区中 `scripts/scheduled_update_runner.py`、`tests/test_scheduled_update_runner.py` 等无关脏改动。

## 2026-05-02 10:11
- 需求 / 目标：修复 GitHub Pages 工作流因 `test_build_dashboard.py` 在换月后错误依赖当前工作簿来验证上月来店归档而失败的问题。
- 改动内容：更新 `tests/test_build_dashboard.py`，将来店相关的历史月份断言改为优先读取 `docs/data/monthly/YYYY-MM/dashboard.json` 的真实归档快照，而不是继续基于当前工作簿反推上月来店数据；若目标月份归档文件不存在，则显式 `skip`，避免把“缺归档文件”和“当前工作簿已切月”混成同一种失败。
- 涉及文件：`tests/test_build_dashboard.py`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest discover -s tests -v`、`python -X utf8 -m py_compile scripts\build_dashboard.py scripts\serve_dashboard.py`
- 验证结果：全量单测 `53/53` 通过，确认 `Deploy Dashboard To Pages` 工作流此前失败的根因已在本地复现并排除。
- 回滚方法：回退 `tests/test_build_dashboard.py` 与本条日志记录。
- 关联提交（如有）：待补充
- 备注：本次仅修复 CI 测试逻辑，不改动业务数据生成结果。

## 2026-06-01 00:00
- 需求 / 目标：移除静态页面上的“保存当前月为历史数据”按钮，并让月度归档发布由 `附魔工作台` 执行。
- 改动内容：更新 `docs/index.html`、`docs/assets/app.js`、`docs/assets/styles.css`，清理静态页归档按钮、忙碌状态和 POST 调用；更新 `scripts/serve_dashboard.py`，不再暴露 `/api/archive-current-month` 写入路由，仅保留归档函数供工作台复用；更新 `scripts/dashboard_publish.py`，把 `docs/data/monthly/` 纳入自动发布范围；同步更新 README 与 SCRIPTS 文档。
- 涉及文件：`docs/index.html`、`docs/assets/app.js`、`docs/assets/styles.css`、`scripts/serve_dashboard.py`、`scripts/dashboard_publish.py`、`tests/test_dashboard_publish.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m py_compile ...`、`node --check docs/assets/app.js`、`python -X utf8 -m unittest discover -s tests -v`、`rg -n "archive-current-month|month-archive-button|保存当前月为历史数据|monthArchive" docs`
- 验证结果：Python 编译与前端脚本语法检查通过；全量单测 `66/66` 通过；静态 `docs/` 中不再出现归档写入按钮或 `/api/archive-current-month` 调用。
- 回滚方法：恢复静态页归档按钮和 `/api/archive-current-month` 路由，并将 `docs/data/monthly/` 从发布范围移除。
- 关联提交（如有）：待补充
- 备注：GitHub Pages 静态站点无法处理写入型 POST，归档发布必须走本地工作台服务。

## 2026-07-14 诊断源数据更新时间显示逻辑
- 需求 / 目标：确认页面“源数据更新时间”字段的生成与展示逻辑，并解释截图中 `2026-07-14 01:07:00` 的来源。
- 改动内容：未修改业务代码；确认前端直接展示 `dashboard.json.meta.workbookModifiedAt`，该字段由构建脚本读取线索工作簿文件系统修改时间生成，GitHub Actions 重新构建时会受 Ubuntu UTC 时区及 checkout 后文件时间影响。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`rg -n "源数据更新时间|workbookModifiedAt|formatDateTime" docs scripts`、`git show 6af78c0:docs/data/dashboard.json`、`git log -1 -- data/source/NEV+ICE_xsai.xlsm`
- 验证结果：本地提交产物记录 `workbookModifiedAt = 2026-07-14T09:06:37`，提交时间为 `2026-07-14 09:06:44 +08:00`；前端仅将 `T` 替换为空格，不做时区转换；截图时间比北京时间约少 8 小时，符合 Pages workflow 在 UTC 构建环境重取文件 `mtime` 的结果。
- 回滚方法：删除本条变更记录。
- 关联提交（如有）：待补充
- 备注：当前字段反映构建环境中的文件修改时间，不一定等同于业务源数据实际更新时间。

## 2026-07-14 09:52
- 需求 / 目标：让 GitHub Pages 展示本地提交产物中记录的实际源工作簿更新时间，避免 GitHub Actions 使用 UTC checkout 文件时间覆盖该值。
- 改动内容：为 `scripts/build_dashboard.py` 增加 `--preserve-input-modified-times`，严格读取并校验现有 dashboard 与 summary 中的线索、来店工作簿修改时间，并统一注入 dashboard、summary 与归档构建链路；Pages workflow 启用该参数；补充脚本文档与测试。
- 涉及文件：`scripts/build_dashboard.py`、`.github/workflows/deploy-pages.yml`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m py_compile scripts/build_dashboard.py tests/test_build_dashboard.py`、`python -X utf8 -m unittest tests.test_build_dashboard -v`、`python -X utf8 -m unittest discover -s tests -v`、`python -X utf8 scripts/build_dashboard.py ... --preserve-input-modified-times`
- 验证结果：专项测试 `23/23`、全量测试 `73/73` 通过；按 Pages 命令实跑时 `dashboard.json unchanged`，已提交的 `workbookModifiedAt = 2026-07-14T09:06:37` 保持不变；验证产生的 summary 与月度索引改动已精确还原。
- 回滚方法：移除构建参数、时间保留与校验函数、workflow 参数和对应测试及文档记录。
- 关联提交（如有）：待补充
- 备注：本地重建默认行为不变，仍读取两本源工作簿当前文件系统修改时间；保留模式仅供 CI 使用。

## 2026-07-14 推送源数据时间修复
- 需求 / 目标：将源数据更新时间修复先推送到 GitHub `main` 分支。
- 改动内容：提交并推送时间保留实现、测试、workflow、文档及设计文档；未纳入工作区中的无关未跟踪文件。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`git commit -m "Preserve source timestamps in Pages builds"`、`git push origin main`、`git ls-remote origin refs/heads/main`
- 验证结果：实现提交 `eef60c8` 已推送，首次远端核对确认 `origin/main` 与本地 `HEAD` 一致。
- 回滚方法：基于相关提交创建反向提交，不改写远端历史。
- 关联提交（如有）：`6c0dfb0`、`eef60c8`
- 备注：`.codex/`、`mockups/`、演示脚本、`start_dashboard_server.bat` 与 `tests/.tmp-copy-check/` 等未跟踪内容未推送。

## 2026-07-14 14:18
- 需求 / 目标：为 7 月 16 日上市的新探陆新增 NEV 月度对照表、线索趋势和每日简报独立板块，同时保持 NEV 总盘只统计原四款车型。
- 改动内容：拆分 `NEV_CORE_MODELS` 与 `NEV_DETAIL_MODELS`；在 NEV 页面追加新探陆完整区块；全车系有效线索管控纳入新探陆；每日简报新增独立新探陆线索卡片；无目标时统一显示 `-`，并保留未来从 `目标竖版` 自动接入同名车型目标的能力；调整简报桌面两列布局并重建当前及 7 月归档数据。
- 涉及文件：`scripts/build_dashboard.py`、`docs/assets/styles.css`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-07/dashboard.json`、`docs/data/monthly/2026-07/dashboard.summary.json`、`docs/data/monthly/index.json`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 scripts/build_dashboard.py ...`、`python -X utf8 -m unittest tests.test_build_dashboard -v`、`python -X utf8 -m unittest discover -s tests -v`、`playwright-cli -s=new-pathfinder open http://127.0.0.1:4173`
- 验证结果：专项测试 `31/31`、全量测试 `81/81` 通过；正式产物中新探陆累计新增线索为 `2`、目标及达成率为 `-`，NEV 总盘与四车型累计之和均为 `122,967`；真实浏览器桌面端与 `390x844` 移动端布局通过，控制台仅存在既有 `favicon.ico 404`。
- 回滚方法：回退本次构建器、样式、测试、数据产物与文档变更。
- 关联提交（如有）：设计提交 `4d24793`，实现提交待补充。
- 备注：新探陆统计当前月全部源数据，不按上市日截断；工作区无关未跟踪文件保持未处理。

## 2026-07-14 推送新探陆线索功能
- 需求 / 目标：将新探陆月度对照、线索趋势及每日简报功能推送到 GitHub `main` 分支。
- 改动内容：推送设计与实现提交；未纳入工作区无关未跟踪文件。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`git push origin main`
- 验证结果：远端 `main` 已从 `754e9a7` 更新到 `5de09ea`，包含设计提交 `4d24793` 与实现提交 `5de09ea`，并触发 Pages workflow。
- 回滚方法：基于相关提交创建反向提交，不改写远端历史。
- 关联提交（如有）：`4d24793`、`5de09ea`
- 备注：`.codex/`、`mockups/`、演示脚本、`start_dashboard_server.bat` 与 `tests/.tmp-copy-check/` 等未跟踪内容未推送。

## 2026-07-15 10:05
- 需求 / 目标：修复新探陆功能推送后 GitHub Pages build job 失败、deploy 被跳过的问题。
- 改动内容：将 4 个依赖生产工作簿瞬时新探陆数值的测试改为固定合成数据对照；真实工作簿测试仅验证区块结构与空值行为，合成 payload 继续锁定新探陆实绩、独立简报、NEV 总盘排除和全车系有效线索包含口径；未修改业务代码。
- 涉及文件：`tests/test_build_dashboard.py`、`docs/superpowers/specs/2026-07-15-stabilize-new-pathfinder-ci-design.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -X utf8 -m unittest tests.test_build_dashboard -v`、`python -X utf8 -m unittest discover -s tests -v`、`git worktree add --detach D:\\WorkCode\\AI_Digest-ci-repro-20260715 HEAD`、`python -X utf8 scripts/build_dashboard.py ... --preserve-input-modified-times`
- 验证结果：本地复现原 4 个失败；修复后专项测试 `31/31`、主工作区全量测试 `81/81`、干净 Git worktree 全量测试 `81/81` 全部通过，干净 worktree 中 Pages 保留时间构建命令成功。
- 回滚方法：回退合成数据测试、修复 spec 与本条日志记录。
- 关联提交（如有）：修复设计 `7ddddf6`、测试修复 `ccdd558`。
- 备注：失败根因是测试把开发当天的生产数据 `2 / 0 / 0` 和有效线索 `1` 写死；当前源表无新探陆数据时，空区块与 `-` 才是正确输出。

## 2026-07-15 11:40
- 需求 / 目标：为公司内外用户提供可稳定访问的 AI_Digest 公网入口，绕过当前网络访问 GitHub Pages 时的 `ERR_CONNECTION_RESET`。
- 改动内容：新增 `docs/index.svg` 作为 jsDelivr 可渲染入口，保留 `index.html` 给 GitHub Pages；新增 `scripts/purge_jsdelivr_cache.py`，递归清理 `docs/` CDN 缓存并对关键文件失败返回非零；workflow 在测试和 dashboard 构建成功后执行缓存清理；补充入口与缓存脚本测试，并更新 README、SCRIPTS 与设计 spec。
- 涉及文件：`docs/index.svg`、`scripts/purge_jsdelivr_cache.py`、`tests/test_public_entry.py`、`tests/test_purge_jsdelivr_cache.py`、`.github/workflows/deploy-pages.yml`、`README.md`、`SCRIPTS.md`、`docs/superpowers/specs/2026-07-15-jsdelivr-public-mirror-design.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts/purge_jsdelivr_cache.py`、`python -B -X utf8 -m unittest discover -s tests -v`、`python -B -X utf8 scripts/build_dashboard.py ... --preserve-input-modified-times`、`playwright-cli ... http://127.0.0.1:4173/index.svg`
- 验证结果：jsDelivr purge API 实测 `19/19` 成功；确认 `.html` CDN 响应为 `text/plain`，SVG 响应为 `image/svg+xml`；全量测试 `90/90` 通过，Actions 同款构建成功；真实浏览器验证当前 `2026-07-14` 数据、新探陆板块、6 月归档切换、返回当前月及 `390x844` 移动端布局均正常，移动端无横向溢出。
- 回滚方法：回退 SVG 入口、purge 脚本、workflow 步骤、测试、文档与本条记录；GitHub Pages 的 `index.html` 可继续独立使用。
- 关联提交（如有）：待补充
- 备注：推荐公网入口为 `https://cdn.jsdelivr.net/gh/Django604/AI_Digest@main/docs/index.svg`；直接打开同路径 `index.html` 只会看到源码，不能作为对外入口。

## 2026-07-15 11:48
- 需求 / 目标：修复推送后手动 purge 与 GitHub Actions 自动 purge 紧邻执行时，jsDelivr `throttled=true` 被误判为关键文件刷新失败的问题。
- 改动内容：将 purge 限流响应记录为 `[THROTTLED]` 并按“近期已刷新”成功处理；从 CDN 关键文件中移除只供 GitHub Pages 使用的 `index.html`，保留 `index.svg` 为关键公开入口；补充限流成功单测并同步文档。
- 涉及文件：`scripts/purge_jsdelivr_cache.py`、`tests/test_purge_jsdelivr_cache.py`、`SCRIPTS.md`、`docs/superpowers/specs/2026-07-15-jsdelivr-public-mirror-design.md`、`DEV_CHANGELOG.md`
- 关键命令：`curl https://purge.jsdelivr.net/.../docs/index.html`、`python -B -X utf8 -m unittest tests.test_purge_jsdelivr_cache -v`、`python -B -X utf8 scripts/purge_jsdelivr_cache.py`
- 验证结果：真实响应确认 `status=finished`、`throttled=true` 且带 `throttlingReset`；修复后的测试与真实重复 purge 待下方发布验收确认。
- 回滚方法：回退限流状态处理、关键文件清单、测试、文档与本条记录。
- 关联提交（如有）：待补充
- 备注：限流意味着“别重复敲门，刚清过”，不是“清理失败”；继续重试只会把同一个冷却窗口撞三遍。

## 2026-07-15 公网入口推送验收
- 需求 / 目标：确认稳定公网入口已推送并可被公司内外网络真实访问。
- 改动内容：推送 `36e0d86`（入口、workflow、测试与文档）及 `5102899`（purge 限流处理）；推送后再次执行缓存清理。
- 涉及文件：`DEV_CHANGELOG.md`
- 关键命令：`git push origin main`、`python -B -X utf8 scripts/purge_jsdelivr_cache.py`、公网 `curl` 关键资源检查、`playwright-cli open https://cdn.jsdelivr.net/gh/Django604/AI_Digest@main/docs/index.svg`
- 验证结果：`origin/main=5102899`；推送后重复 purge 为 `20/20` 成功（其中 `18` 条按近期已刷新限流处理）；公网 SVG、JS、CSS、dashboard JSON、月度索引均返回 `HTTP 200`，SVG `Content-Type=image/svg+xml`；真实浏览器加载报表日期 `2026-07-14`、新探陆区块和 5 个导航页签正常，切换到 `2026-06` 显示 `2026-06-30` 且无加载错误。
- 回滚方法：基于 `36e0d86`、`5102899` 创建反向提交，不改写远端历史；GitHub Pages 备用入口继续保留。
- 关联提交（如有）：`36e0d86`、`5102899`
- 备注：推荐同事使用 `https://cdn.jsdelivr.net/gh/Django604/AI_Digest@main/docs/index.svg`；不要使用同目录 `index.html` 作为 jsDelivr 入口，它会被 CDN 以纯文本返回。

## 2026-07-17 09:15
- 需求 / 目标：将 NEV 总盘趋势标题改为“7 月NEV 4车新增线索趋势”；十五代轩逸停止后续全部数据更新，并从一键截图中排除。
- 改动内容：将 NEV 总盘标题生成规则改为 `NEV 4车新增线索`；十五代轩逸固定使用截至 `2026-07-15` 的数据和指标日期；从每日抓取任务中移除 `ice_sylphy15_daily` 及工作簿回填映射；同步将更新流程改为 6 张日报；截图任务按 `sylphy-15` section ID 排除十五代轩逸；重建当前 dashboard 与 7 月归档。
- 涉及文件：`scripts/build_dashboard.py`、`scripts/fetch_daily_data.py`、`scripts/scheduled_update_runner.py`、`docs/assets/app.js`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-07/dashboard.json`、`tests/test_build_dashboard.py`、`tests/test_fetch_daily_data.py`、`tests/test_public_entry.py`、`tests/test_scheduled_update_runner.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts/build_dashboard.py ...`、`python -B -X utf8 -m unittest discover -s tests -v`、`python -B -X utf8 -m py_compile ...`、`node --check docs/assets/app.js`、`playwright-cli ... http://127.0.0.1:4173/`
- 验证结果：全量测试 `96/96` 通过；当前及 7 月归档标题均为“7 月NEV 4车新增线索趋势”；冻结测试确认报表跨月推进到 `2026-08-01` 时仍只使用十五代轩逸 `2026-07-15` 数据；真实浏览器批量截图生成 `8` 张，未包含十五代轩逸，NEV 四车标题与截图文件名均正确；仅有既有 `favicon.ico 404`。
- 回滚方法：恢复原 NEV 标题映射、十五代轩逸抓取键和回填映射，移除冻结日期与截图排除规则，并回退重建产物、测试、文档和本条记录。
- 关联提交（如有）：`057013c`
- 备注：业务改动已提交并推送到 `origin/main`；工作区原有的独立 Git 推送功能改动保持原样，未夹带进本次提交。

## 2026-07-17 10:33
- 需求 / 目标：将“新探陆”板块文案改为“2026款探陆”，并从 `NEV+ICE_xsai.xlsm` 的 `全国按日NEV` 工作表读取该车型数据。
- 改动内容：新增统一车型常量 `2026款探陆`，同步用于车型区块、趋势标题、每日简报、实际数据和未来目标匹配；保留内部 section id `new-pathfinder`；重建 live dashboard 与 2026 年 7 月归档。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-07/dashboard.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts/build_dashboard.py ...`、`python -B -X utf8 -m unittest discover -s tests -v`、`python -B -X utf8 -m py_compile scripts/build_dashboard.py`。
- 验证结果：全量测试 `101/101` 通过；live 与 7 月归档均显示“2026款探陆”，累计新增线索 `18`、7 月 16 日当日新增线索 `13`，7 月 10/15/16 日分别为 `2 / 3 / 13`；发布 JSON 中旧文案“新探陆”为 `0` 处；NEV 四车总盘口径保持不变。
- 回滚方法：恢复车型显示名和源车型键为 `新探陆`，回退测试、文档、重建产物和本条日志。
- 关联提交（如有）：`91b88bd`
- 备注：业务改动已提交并推送到 `origin/main`；工作区原有的发布与缓存清理改动保持原样，未夹带进本次提交。

## 2026-07-17 10:50
- 需求 / 目标：将 jsDelivr 缓存刷新接入 AI_Digest 自动发布，并避免当前月页面继续被月度归档旧缓存卡住。
- 改动内容：当前月首次加载与“回到当前月”统一读取 live `dashboard.json`，显式切换年月才读取 monthly 归档；发布管线在实际 `git push` 后等待 15 秒，再定点 purge live、summary、月度索引和最新月份归档共 5 条数据路径；独立 GitHub 推送在无新文件时也执行同一缓存流程；GitHub Actions 使用相同路径集；公开入口统一使用小写 `django604` 缓存键。
- 涉及文件：`docs/assets/app.js`、`scripts/dashboard_publish.py`、`scripts/purge_jsdelivr_cache.py`、`scripts/scheduled_update_runner.py`、`tests/test_dashboard_publish.py`、`tests/test_purge_jsdelivr_cache.py`、`tests/test_public_entry.py`、`tests/test_scheduled_update_runner.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：Python / Node 语法检查、专项单测、全量单测、`git push origin HEAD:main`、定点 purge、`playwright-cli` 本地与 jsDelivr 公网请求链路验证。
- 验证结果：全量测试 `103/103` 通过；purge API 初始 8 条路径请求均成功，但实测静态资源可能从旧 branch mirror 回填，因此最终自动化收窄为 5 条数据路径；本地首次加载命中 live、切换 6 月命中 monthly、返回当前月再次命中 live；固定提交公网入口显示业务日 `2026-07-16`。
- 回滚方法：恢复当前月优先 monthly 的请求分支，移除发布后等待 / purge 调用和定点路径参数，恢复原公开入口大小写并回退测试、文档和本条记录。
- 关联提交（如有）：`69a93bd`、待补充
- 备注：旧大写 `Django604` 入口在首次 purge 回源时命中旧 branch mirror，并进入约 52 分钟节流窗口；后续统一使用 `https://cdn.jsdelivr.net/gh/django604/AI_Digest@main/docs/index.svg`。

## 2026-07-17 10:56
- 需求 / 目标：补充 `2026款探陆` 2026 年 7 月 1 日至 31 日逐日线索目标并发布网页。
- 改动内容：新增 7 月 31 天目标兜底序列；`目标竖版` 没有 `2026款探陆` 时使用兜底，未来工作簿出现同名目标后优先读取工作簿；重建 live dashboard 与 7 月归档。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`docs/data/dashboard.json`、`docs/data/monthly/2026-07/dashboard.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts/build_dashboard.py ...`、`python -B -X utf8 -m unittest discover -s tests -v`、`python -B -X utf8 -m py_compile scripts/build_dashboard.py`。
- 验证结果：全量测试 `103/103` 通过；31 天目标合计 `7,759`，截至 7 月 16 日累计目标 `3,967`、当日目标 `241`；累计实绩 `18`、达成率 `0.5%`，当日实绩 `13`、达成率 `5.4%`；live 与 7 月归档目标序列一致。
- 回滚方法：移除 `NEW_PATHFINDER_TARGET_OVERRIDES`、目标解析兜底及对应测试，回退重建产物、文档和本条日志。
- 关联提交（如有）：`fb2363a`
- 备注：业务改动已提交并推送到 `origin/main`；工作区原有发布与缓存清理改动保持原样，未夹带进本次提交。

## 2026-07-17 GitHub Pages 正式入口恢复
- 需求 / 目标：停止使用不稳定的 jsDelivr 公网入口，恢复 `https://django604.github.io/AI_Digest/` 为唯一正式入口，并避免刷新后回到旧部署数据。
- 改动内容：移除 Pages workflow 中的 CDN purge 步骤；本地发布脚本在 `git push` 成功后立即结束，不再等待 jsDelivr branch mirror 或清理缓存；发布结果改为返回 GitHub Pages 目标；同步测试与文档。
- 涉及文件：`.github/workflows/deploy-pages.yml`、`scripts/dashboard_publish.py`、`tests/test_dashboard_publish.py`、`tests/test_public_entry.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 -m unittest discover -s tests -v`、`python -B -X utf8 -m py_compile scripts/dashboard_publish.py scripts/build_dashboard.py`、`node --check docs/assets/app.js`、`python -B -X utf8 scripts/build_dashboard.py ... --preserve-input-modified-times`、`playwright-cli ... http://127.0.0.1:4173/`
- 验证结果：全量测试 `101/101` 通过，Python / Node / diff 检查通过，Actions 同款构建确认 dashboard 业务数据不变；真实浏览器连续刷新 3 次均只读取 live `/data/dashboard.json`，始终显示 `2026款探陆`、累计实绩 `18`、累计目标 `3,967`、当日目标 `241`、累计达成率 `0.5%`、当日达成率 `5.4%`，无控制台错误。
- 回滚方法：恢复 workflow 与发布脚本中的 jsDelivr purge 调用，并回退测试、文档和本条日志。
- 关联提交（如有）：待补充
- 备注：`scripts/purge_jsdelivr_cache.py` 仅作为遗留诊断工具保留，不再参与正式发布成败判断。

## 2026-07-18 2026款探陆 7 月日目标更新
- 需求 / 目标：按最新序列更新 `2026款探陆` 2026 年 7 月 1 日至 31 日逐日线索目标并推送网页。
- 改动内容：将 7 月兜底目标改为 1—15 日均为 `0`，16—31 日依次为 `464,465,536,537,466,467,467,467,467,538,538,467,468,468,471,473`；同步测试、脚本文档、live dashboard 与 7 月归档。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-07/dashboard.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts/build_dashboard.py ...`、`python -B -X utf8 -m unittest discover -s tests -v`、`python -B -X utf8 -m py_compile scripts/build_dashboard.py scripts/dashboard_publish.py`、`node --check docs/assets/app.js`。
- 验证结果：目标序列共 `31` 天、合计 `7,759`；业务日 `2026-07-17` 页面累计目标 `929`、当日目标 `465`，累计实绩 `194`、累计达成率 `20.9%`，当日实绩 `174`、当日达成率 `37.4%`；live 与 7 月归档哈希一致；全量测试 `101/101` 通过。
- 回滚方法：恢复上一版 7 月目标序列，回退测试、文档、重建产物与本条日志。
- 关联提交（如有）：待补充
- 备注：月目标总额仍为 `7,759`；未来 `目标竖版` 出现同名车型目标后仍优先读取工作簿数据。

## 2026-07-18 2026款探陆趋势起始日期调整
- 需求 / 目标：2026 款探陆趋势中直接删除 7 月 1—15 日，不保留空白列，从 7 月 16 日开始展示。
- 改动内容：将探陆 7 月 1—15 日目标建模为空值，并对该车型的趋势矩阵、图表标签、全部序列和日期元数据统一裁剪前 15 列；同步平移 `reportDayIndex` 并重算图表坐标轴；更新测试、脚本文档、live dashboard 与 7 月归档。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`docs/data/dashboard.json`、`docs/data/monthly/2026-07/dashboard.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -B -X utf8 scripts/build_dashboard.py ...`、`python -B -X utf8 -m unittest discover -s tests -v`、`python -B -X utf8 -m py_compile scripts/build_dashboard.py scripts/dashboard_publish.py`、`node --check docs/assets/app.js`。
- 验证结果：探陆趋势矩阵和图表均为 `16` 列，日期严格为 `7/16—7/31`，全部矩阵行长度一致；业务日 `7/17` 的图表索引为裁剪后的 `1`；live 与 7 月归档哈希一致；全量测试 `101/101` 通过。
- 回滚方法：移除探陆趋势起始日期和裁剪逻辑，恢复 31 列矩阵、图表与上一版测试、文档、数据产物。
- 关联提交（如有）：待补充
- 备注：汇总卡片及月目标总额 `7,759` 不变，仅删除探陆趋势明细的 7 月 1—15 日列。

## 2026-07-31 12:15
- 需求 / 目标：按新版每日简报排版增加全车系有效线索区块，补充线索同比及来店同比/环比数据源，停止展示十五代轩逸，并先提供本地地址验收。
- 改动内容：每日简报调整为左侧全车系有效线索、2026 款探陆、来店简报与右侧纵向 NEV 新增线索四块；全车系 2026 年 7 月目标设为 `668,262`；线索同比接入 `全国按日NEV-同期 / 全国按日ICE-同期`，来店环比接入 `NEV上期来店 / ICE上期来店`；抓取回填扩展为 4 张线索和 6 张来店共 10 张；十五代轩逸历史底表保留，但当前及历史页面、每日简报和截图均不再展示；新增 favicon 消除入口 404。
- 涉及文件：`scripts/build_dashboard.py`、`scripts/fetch_daily_data.py`、`scripts/run_leads_nev_exports.py`、`scripts/run_leads_ice_exports.py`、`scripts/run_arrival_ice_exports.py`、`docs/assets/app.js`、`docs/assets/styles.css`、`docs/index.svg`、`docs/favicon.ico`、`.gitignore`、源工作簿路径配置、测试、文档及重建后的 dashboard 数据。
- 关键命令：`python scripts/build_dashboard.py --workbook data/source/NEV+ICE_xsai.xlsm --arrival-workbook data/source/NEV+ICE_ldai.xlsm ...`、`python -m unittest discover -s tests -v`、`playwright-cli` 桌面 `1440x900` 与手机 `390x844` 验收。
- 验证结果：全量测试 `104/104` 通过；真实数据业务日为 `2026-07-30`，全车系累计实绩 `688,838`、目标 `668,262`、达成率 `103.1%`；新增同期/上期空表安全显示 `-`；桌面和手机均无横向溢出、区块交叠或文字溢出，console 为 `0 error / 0 warning`，十五代轩逸可见数量为 `0`。
- 回滚方法：恢复原简报 section 生成与网格布局、4 张来店表映射和旧工作簿路径，移除新增同期/上期配置、favicon、测试与本条记录，并重建 dashboard 数据。
- 关联提交（如有）：待补充
- 备注：本次仅完成本地版本，未执行 Git 提交或 GitHub 推送；新增同期线索与上期来店 Sheet 当前为空，后续抓取回填后同比/环比会自动显示。

## 2026-07-31 12:25
- 需求 / 目标：在全车系有效线索和 NEV 新增线索的目标口径说明前统一增加“备注：”。
- 改动内容：生成文案分别调整为“备注：目标口径为下半年穿透目标分月值”和“备注：目标口径为GTM输入的月度管控值”，同步更新测试、当前 dashboard 与 2026 年 7 月归档。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`docs/data/dashboard.json`、`docs/data/dashboard.summary.json`、`docs/data/monthly/2026-07/dashboard.json`、`docs/data/monthly/2026-07/dashboard.summary.json`、`docs/data/monthly/index.json`、`DEV_CHANGELOG.md`
- 关键命令：`python -m unittest tests.test_build_dashboard -v`、`python scripts/build_dashboard.py ...`
- 验证结果：构建相关测试 `37/37` 通过；当前 JSON、7 月归档及本地 API 均返回两条带“备注：”前缀的新文案。
- 回滚方法：移除两处“备注：”前缀，恢复测试断言并重新构建 dashboard 数据。
- 关联提交（如有）：待补充
- 备注：未执行 Git 提交或 GitHub 推送。

## 2026-07-31 13:22
- 需求 / 目标：利用每日简报右下空白区域横向延长来店简报，并提高两条目标口径备注的颜色辨识度且不加粗。
- 改动内容：桌面网格中 NEV 区块由跨 3 行调整为跨上 2 行，来店简报在第 3 行横跨左右两列；两条备注文字改用现有品牌红，保持普通 `400` 字重；移动端继续使用单列布局。
- 涉及文件：`docs/assets/styles.css`、`DEV_CHANGELOG.md`
- 关键命令：`playwright-cli` 桌面 `1440x900` 与手机 `390x844` 验收、`node --check docs/assets/app.js`。
- 验证结果：桌面来店简报宽度由 `426px` 扩至 `1080px`，NEV 与左侧前两块底边对齐；两条备注颜色为 `rgb(194, 15, 47)`、字重为 `400`；桌面及手机卡片均无内容溢出，页面无横向滚动。
- 回滚方法：恢复 NEV 跨 3 行、来店仅占左列及备注灰色样式，并删除本条记录。
- 关联提交（如有）：待补充
- 备注：未执行 Git 提交或 GitHub 推送。

## 2026-07-31 13:36
- 需求 / 目标：先将本地验收版本发布到原 GitHub Pages 地址，再从正式网址触发一次真实数据更新与自动推送，验证完整发布链路。
- 改动内容：发布当前每日简报新版布局、全车系有效线索、同比/环比数据源、十五代轩逸隐藏逻辑及现有 dashboard 数据；部署完成后从正式入口执行更新回归。
- 涉及文件：本次工作区全部业务代码、页面资源、测试、文档、源工作簿及 dashboard 构建产物。
- 关键命令：`python -m unittest discover -s tests -v`、`python -m compileall -q scripts`、`node --check docs/assets/app.js`、`git diff --check`、GitHub Pages 部署与正式入口更新测试。
- 验证结果：提交前全量测试 `104/104` 通过，Python / Node / diff 检查通过；本地版本已推送到 `origin/main`，正式入口验收受当前网络 `ERR_CONNECTION_RESET` 影响待后续重试。
- 回滚方法：回退本次发布提交，并重新运行 GitHub Pages 部署。
- 关联提交（如有）：`97a6b63`
- 备注：按用户确认采用两阶段流程，第一阶段仅发布已验收版本，第二阶段才执行真实数据更新。

## 2026-07-31 13:57
- 需求 / 目标：将页面标题完整显示为“全车系有效线索”，并在附魔工作台的“手动兜底更新”工具中提供可手填的月目标入口，同时兼容每日自动更新与 GitHub 自动发布。
- 改动内容：新增版本化 `config/dashboard_targets.json`，按 `YYYY-MM` 保存全车系有效线索月目标；构建器改为读取并校验该配置；自动发布白名单纳入目标配置；前端缺省标题改为“全车系有效线索”；附魔工作台手动兜底页新增月份、目标输入、保存状态及 GET/POST API，保存采用原子替换。
- 涉及文件：`config/dashboard_targets.json`、`scripts/build_dashboard.py`、`scripts/dashboard_publish.py`、`docs/assets/app.js`、测试与文档；附魔工作台本地的 `scripts/manual_fallback_service.py`、`scripts/serve_workbench.py`、`tools/manual-fallback/*`、`favicon.svg`。
- 关键命令：AI_Digest 全量单测、附魔工作台专项单测、Python / Node 语法检查、`playwright-cli` 桌面与手机真实表单保存验收、dashboard 本地重建。
- 验证结果：AI_Digest `108/108`、附魔工作台专项 `7/7` 通过；工作台从 UI 保存 `2026-07 / 668,262` 成功，刷新后值保持；手机 `390px` 视口无横向滚动，控制台 `0 error / 0 warning`；本地重建后 dashboard 业务内容不变。
- 回滚方法：恢复构建器内固定月目标字典和前端旧标题，移除目标配置、发布白名单、工作台目标 API / 表单及对应测试文档。
- 关联提交（如有）：待补充
- 备注：工作台保存后的配置会被“开始更新”“仅推送 GitHub”和每日计划任务的统一发布流程提交；当前 2026 年 7 月目标保持 `668,262`。

## 2026-08-24 17:29
- 需求 / 目标：排查并修复附魔工作台手动兜底更新持续失败，完成最新可用数据更新、GitHub 推送和工作台服务重启。
- 根因：NEV 来店页面实际初始化需要 240 秒以上，正式链路只等待 `30000ms`；缺日后的网页兜底又依赖不可定位的“自定义”文字，但 FineReport 三个页签实际绘制在 `TABPANE0` canvas 上；修正点击后确认上游 `2026-08-23` 自定义图表最终仅有 `22` 个点，数据真实截至 `2026-08-22`，不是登录权限或本地解析丢数。
- 改动内容：NEV 来店初始化上限提高到 `300000ms`；`chart.data` 缺目标日期时复用当前报表页，通过 canvas 第三个页签进入“自定义”，网页查询最多等待 `600000ms` 并按折线点数和刻度判断完整；失败时保存 HTML / 截图；接口与网页均确认尾日未发布时输出稳定标记、停止同日重复抓取，供附魔工作台整批回退一天。
- 涉及文件：`scripts/fetch_daily_data.py`、`scripts/run_arrival_nev_exports.py`、`tests/test_fetch_daily_data.py`、`tests/test_run_arrival_nev_exports.py`、`README.md`、`SCRIPTS.md`、两本源工作簿、live / 2026-08 Dashboard 数据与本日志；附魔工作台同步修改 `scripts/manual_fallback_service.py` 和对应测试。
- 验证结果：真实 `2026-08-23` 查询等满 `600` 秒后截图确认图表最后日期为 `2026-08-22`、点位 `22/23`；显式按最新完整业务日 `2026-08-22` 执行整批更新成功，10 张报表全部导出并回填，Dashboard 重建完成；AI_Digest 全量测试 `121/121`、附魔工作台全量测试 `50/50` 通过。
- 发布结果：数据白名单提交 `66ce9e6` 已推送到 `origin/main`，包含两本源工作簿和 5 个 live / 月度 Dashboard 文件；程序修复保持本地未提交，不混入数据发布提交。
- 回滚方法：恢复 NEV 来店 `30000ms` 固定等待和仅后台接口抓取，移除网页 canvas 兜底与上游日期回退逻辑，并反向提交 `66ce9e6`；这会重新导致慢查询提前失败或上游尾日未发布时持续重试。
- 关联提交（如有）：`66ce9e6`（数据发布）
- 备注：未伪造 `2026-08-23` 来店数据；网页和 API 均证明该日尚未发布，因此本次发布采用最新完整业务日 `2026-08-22`。

## 2026-08-25 09:10
- 需求 / 目标：支持在来店数据延迟发布时只更新线索工作簿的 4 张全国按日表，不访问或改写来店数据。
- 改动内容：`fetch_daily_data.py` 将线索与来店抓取任务显式分组，`run_update(leads_only=True)` 和 CLI `--leads-only` 只抓取并回填 `全国按日NEV`、`全国按日NEV-同期`、`全国按日ICE`、`全国按日ICE-同期`；Dashboard 继续读取现有 `NEV+ICE_ldai.xlsm`，结果增加 `updateScope=leads` 供调用方识别。
- 涉及文件：`scripts/fetch_daily_data.py`、`tests/test_fetch_daily_data.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`；附魔工作台同步新增仅线索任务入口和按钮。
- 验证结果：新增测试确认仅启动两个线索抓取任务、只调用一次线索工作簿回填且导出结果严格为 4 张表；AI_Digest 全量测试 `122/122`、`git diff --check` 通过。
- 回滚方法：移除 `LEADS_FETCH_TASKS / ARRIVAL_FETCH_TASKS` 分组、`leads_only / --leads-only` 参数和对应测试文档，恢复统一执行 `FETCH_TASKS`。
- 关联提交（如有）：待补充
- 备注：未执行真实取数、数据发布或 GitHub 推送；现有未提交的 NEV 来店慢查询修复保持原样。

## 2026-08-30 14:05
- 需求 / 目标：修复附魔工作台调用每日取数脚本时缺少 `playwright` 导致更新失败的问题。
- 改动内容：`requirements.txt` 新增固定版本 `playwright==1.58.0`，并同步安装到工作台使用的 `D:\WorkCode\.venv`。
- 验证结果：NEV / ICE 线索与来店四个 `getdata.py` 入口均可在该环境导入，工作台重启后 API 状态正常；未执行真实取数或发布。
- 关联提交：待补充

## 2026-08-30 14:20
- 真实复验：附魔工作台使用修复后的环境完成 `2026-08-29` 全量 10 张日报抓取、两本工作簿回填和 Dashboard 重建。
- 发布结果：数据已由工作台成功推送至 `origin/main`，提交为 `83f6547`；未将本次依赖与文档修改混入数据发布提交。

## 2026-08-30 14:25
- 最终验收：`2026-08-29` 线索 / 来店提交版生成成功，工作台 Outlook 接口识别业务日期 `8 月 29 日`，读取 NEV 当日来店实绩 `2,207`。

## 2026-09-03 15:55 Cloudflare Pages 并行自动部署
- 需求 / 目标：在保留现有 GitHub Pages 的前提下，新增独立、免费的 Cloudflare Pages 自动部署，并同步附魔工作台手动兜底与每日计划任务的发布提示。
- 改动内容：新增 `Deploy Dashboard To Cloudflare Pages` workflow，使用 GitHub Actions Secrets 中的 Cloudflare Account ID 与最小权限 API Token 发布同一 `docs/` 目录；发布入口与定时任务结果增加 GitHub Pages、Cloudflare Pages 双站状态和地址。
- 调度确认：`AI_Digest_Daily_Update_Interactive` 每天 `09:00`、`AI_Digest_Daily_Update_Silent` 每天 `09:20`，均带 `--auto-publish --publish-remote origin --publish-branch main`，一次 Git push 会并行触发两条 Pages workflow。
- 验证结果：AI_Digest 定向测试 `32/32`、附魔工作台全量测试 `56/56`、Node 语法检查通过；提交 `0d0dacc` 的 GitHub Pages 与 Cloudflare Pages 工作流均成功；两站首页、JS、CSS 完全一致，Dashboard 业务字段完全一致，仅并行构建的 `generatedAt` 相差 1 秒。
- 运行状态：Cloudflare 生产地址为 `https://django604-ai-digest.pages.dev/`；原 GitHub Pages 地址 `https://django604.github.io/AI_Digest/` 保持不变；附魔工作台已重启并在 `127.0.0.1:54174` 返回新版双站文案。
- 关联提交（如有）：`0d0dacc`
- 备注：API Token 只保存在 GitHub Actions Secret 中；首次截图暴露的旧 Token 已要求撤销，自动部署使用重新创建的新 Token。

## 2026-09-03 16:10 Dashboard 数据提交时间
- 需求 / 目标：在页头数据范围和源数据更新时间后增加“数据提交时间”，显示最近一次触发部署的 Git 提交时间。
- 改动内容：构建器新增 `--submission-time`，将 Git 提交时间统一转换为北京时间并写入 `dashboard.meta.submittedAt`；GitHub Pages 与 Cloudflare Pages workflow 均传入同一提交的 committer 时间；前端页头新增对应展示。
- 验证结果：AI_Digest 全量测试 `125/125`、Python / Node / diff 检查通过；提交 `9796546` 的两条 Pages workflow 均成功；两个生产站的 `submittedAt` 均为 `2026-09-03T16:07:26` 且业务 payload 一致；Cloudflare 桌面页头无溢出、换行或日期卡片重叠。
- 关联提交（如有）：`9796546`
- 备注：后续附魔工作台手动更新或计划任务产生新提交后，两站会自动显示该次提交的北京时间。

## 2026-09-04 09:40 定时更新二次兜底提示
- 需求 / 目标：首轮 `09:00` 自动更新失败后明确提示已进入二次更新，并避免首轮成功后 `09:20` 静默任务重复抓取。
- 改动内容：交互任务失败窗口新增“首次自动更新失败，已进入二次更新流程”及 `AI_Digest_Daily_Update_Silent` 提示；静默任务新增 `--fallback-only`，当天已有成功结果时登记 `successful-run-already-completed` 并跳过，首轮失败时将结果标记为 `secondary / interactive-run-failed`。
- 本机配置：重新注册两条计划任务；`Interactive` 保持每天 `09:00`，`Silent` 保持每天 `09:20` 并已带 `--fallback-only --auto-publish`。
- 验证结果：定时任务专项测试 `21/21`、AI_Digest 全量测试 `128/128` 通过；使用当天已有成功记录真实演练时，静默任务立即跳过且未执行抓取。
- 涉及文件：`scripts/scheduled_update_runner.py`、`scripts/register_daily_update_task.ps1`、`tests/test_scheduled_update_runner.py`、`README.md`、`SCRIPTS.md`、`DEV_CHANGELOG.md`。
- 关联提交（如有）：待补充

## 2026-09-04 12:05 历史趋势完整自然月
- 需求 / 目标：修复来店趋势图上期数据只显示到业务日的问题，并审查其他趋势图是否存在同类的上期 / 同期截断。
- 审查结论：NEV、ICE 和全车系有效线索的上期源表已经包含完整上月；不完整项为来店上期 / 同期及全车系有效线索同期，原来均只抓到与业务日同日。
- 改动内容：NEV / ICE 来店默认保持本期截止业务日，上期与同期扩展到各自自然月月末；NEV / ICE 线索同期扩展到去年同月月末；同期累计明细展示完整月，但摘要卡片与每日简报仍按业务日对齐累计；来店同期导出兼容月末文件名后缀。
- 根因修复：NEV 来店初版只替换 `ReportFilterConfig.end_date`，未同步已生成的 FineReport `结束时间` 参数，导致服务端仍返回 3 天缓存；现同步更新配置字段和请求参数，完整月直接通过后台接口导出，不再进入超慢网页兜底。
- 真实验证：按业务日 `2026-09-03` 抓取 10 张表成功；NEV / ICE 上期均为 `2026-08-01 ~ 2026-08-31`，同期均为 `2025-09-01 ~ 2025-09-30`；来店趋势上期日线覆盖 9 月横轴 30 天、累计线末值 `83,460`，业务日摘要仍为累计上期 `8,506`、上期当日 `2,164`、累计环比 `-49.0%`、当日环比 `-35.7%`。
- 验证结果：真实参数检查、真实 10 表抓取与本地回填成功；AI_Digest 全量测试 `134/134`、Python 编译、Node 语法及 `git diff --check` 通过。
- 涉及文件：两本源工作簿、live / 2026-09 Dashboard 数据、`scripts/build_dashboard.py`、`scripts/fetch_daily_data.py`、4 个线索 / 来店导出包装器、对应测试与文档。
- 关联提交（如有）：待补充

## 2026-09-10 15:35 探陆数据停更
- 需求 / 目标：自当前最新业务日后停止更新 2026 款探陆，简报与批量截图排除探陆，9 月保留现有趋势，10 月起移除趋势板块，同时保留旧数据。
- 改动内容：构建层统一过滤 `2026-09-09` 之后的探陆实际数据，9 月探陆 section 固定使用该日作为报表指针，`2026-10` 起不再生成该 section；每日简报删除探陆独立卡片；截图队列始终跳过 `new-pathfinder`。
- 数据结果：live 与 `2026-09` 归档已重建，探陆累计 / 当日新增线索保持 `833 / 77`，7—8 月归档和两本源工作簿未修改。
- 验证结果：AI_Digest 全量测试 `136/136` 通过，Python 编译、Node 语法、JSON 解析、UTF-8 BOM 与 `git diff --check` 均通过。
- 涉及文件：`scripts/build_dashboard.py`、`docs/assets/app.js`、对应测试与文档、live / 2026-09 Dashboard 数据。
- 关联提交（如有）：待补充

## 2026-09-10 16:20 NEV 来店切换全国按日数据源
- 需求 / 目标：将 `NEV+ICE_ldai.xlsm` 的 `NEV本期来店`、`NEV上期来店`、`NEV同期来店` 切换为与 `NEV+ICE_xsai.xlsm` 的 `全国按日NEV` 相同 FineReport 数据源。
- 改动内容：NEV 来店导出改为复用全国按日 NEV 报表；筛选固定为时间统计方式“日”、区域显示“全国”、指标展示“自定义展示”、指标筛选“到店转化,新增到店量”，并取消“基准车系汇总”；清空默认营业状态筛选。本期日期保持月初至业务日，上期和同期保持完整自然月。
- 兼容处理：保留新来源的双层表头、车型明细和 5 列导出结构；Dashboard 构建器按日期汇总全部车型的“新增到店量”，同时兼容原两列表；目标日期缺失时继续输出稳定的上游未发布标记，供现有整批日期回退流程识别。
- 真实数据：以最新完整业务日 `2026-09-09` 回填源工作簿；本期 `2026-09-01 ~ 2026-09-09` 合计 `7,653`，上期完整 `2026-08-01 ~ 2026-08-31` 合计 `39,863`，同期完整 `2025-09-01 ~ 2025-09-30` 合计 `38,709`；重建后全国累计来店 `16,462`、当日 `1,551`，NEV 当日 `695`。
- 数据保护：除三张目标 sheet 外，`NEV+ICE_ldai.xlsm` 其余 sheet 内容未变，VBA 内容哈希未变；ICE 数据及既有探陆停更逻辑未变。
- 验证结果：新来源专项测试 `65/65`、AI_Digest 全量测试 `132/132` 通过；Python 编译、Node 语法、JSON 解析、工作簿 ZIP、UTF-8 BOM 与 `git diff --check` 均通过。
- 涉及文件：`scripts/run_arrival_nev_exports.py`、`scripts/fetch_daily_data.py`、`scripts/build_dashboard.py`、对应测试与文档、`data/source/NEV+ICE_ldai.xlsm`、live / `2026-09` Dashboard 数据。
- 关联提交（如有）：待补充

## 2026-09-16 全车系有效线索累计实绩口径核查
- 核查结论：业务日 `2026-09-15` 的累计实绩 `349,061` 为 `全国按日NEV` 有效线索 `177,859` 与 `全国按日ICE` 有效线索 `171,202` 之和。
- 口径说明：NEV 原始有效线索为 `178,318`，按探陆停更规则剔除 `2026-09-10 ~ 2026-09-15` 的 2026 款探陆有效线索 `459` 后为 `177,859`；`177,859 + 171,202 = 349,061`。
- 验证结果：源工作簿逐行复算、Dashboard 按日累计序列及摘要卡片三者一致；未修改代码或业务数据。

## 2026-09-16 探陆冻结规则历史核查
- 核查结论：`2026款探陆` 冻结在 `2026-09-09` 的规则于 `2026-09-10 15:36:27 +08:00` 加入，提交为 `f0be0e8`（`Retire Pathfinder dashboard updates`）。
- 需求来源：根据当日“网站今天之后不再更新探陆数据、简报去掉探陆、截图不截探陆、趋势图不更新、次月起移除探陆板块并保留旧数据”的要求，将当时最新完整业务日 `2026-09-09` 设为冻结日。
- 验证结果：`git blame`、提交详情及 `2026-09-10 15:35` 变更日志三处一致；未修改业务逻辑或数据。

## 2026-09-16 探陆独立板块与全车系汇总口径拆分
- 需求 / 目标：探陆仅停止更新并隐藏独立板块，全车系有效线索累计继续包含源表中的全部探陆数据。
- 根因：原实现进入构建器后先全局过滤 `2026-09-09` 之后的探陆行，导致独立板块冻结的同时，全车系有效线索也错误少计后续探陆。
- 改动内容：取消 NEV 源数据的全局冻结，只在构建 `new-pathfinder` 独立区块时截断到 `2026-09-09`；`2026-10` 起隐藏独立区块、简报不展示探陆独立卡片及截图跳过探陆的规则保持不变；补充回归测试锁定“独立区块冻结、全车系继续计入”两个口径。
- 数据结果：业务日 `2026-09-15` 的全车系累计有效线索由 `349,061` 恢复为 `349,520`，累计达成率 `39.0%`、同比 `-14.8%`、环比 `0.2%`、当日实绩 `23,586`；探陆独立板块修改前后均为累计新增线索 `836`、当日 `76`，报告日保持 `2026-09-09`。
- 验证结果：构建器专项测试 `49/49`、AI_Digest 全量测试 `132/132` 通过；Python 编译、Node 语法、JSON 解析与 `git diff --check` 均通过；live 与 `2026-09` 归档口径一致。

## 2026-09-16 全车系纳入空白车型数据
- 需求 / 目标：全车系有效线索汇总需计入 `全国按日NEV` 中车型列为空白的数据。
- 根因：`load_nev_daily()` 将空白车型行直接判定为无效行并跳过，导致这些独立线索未进入全车系聚合。
- 改动内容：空白车型行改为以空模型键保留；全车系聚合继续汇总所有模型键，NEV 独立趋势仍只精确匹配已配置车型，因此不会新增空白车型板块；同期表采用相同读取口径。
- 数据结果：业务日 `2026-09-15` 的本月空白车型有效线索为 `814`，全车系累计实绩由 `349,520` 更新为 `350,334`，累计达成率 `39.1%`、同比 `-14.6%`、环比 `0.2%`、当日实绩 `23,623`；探陆独立板块仍为累计 / 当日新增线索 `836 / 76`。
- 验证结果：专项测试 `4/4`、AI_Digest 全量测试 `134/134` 通过；Python 编译、Node 语法、JSON 解析与 `git diff --check` 均通过；live 与 `2026-09` 归档一致。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`README.md`、`SCRIPTS.md`、live / `2026-09` Dashboard 数据及本日志。
- 关联提交（如有）：待补充

## 2026-09-16 历史归档空白车型口径回补
- 需求 / 目标：让已有历史月份的全车系有效线索与当前页面统一，纳入车型列为空白的 NEV 数据，同时保留当时的版式、同比 / 环比规则和元数据。
- 实现方法：为每个月定位最终归档提交，在隔离 Git worktree 中使用该提交的历史生成器与两本源 Excel；运行时仅补入空白车型读取逻辑生成候选结果，递归审计差异后只回填正式归档的 `lead-control` 与每日简报 `briefing`。
- 影响范围：5—6 月旧版全车系来自预汇总表，候选与正式归档业务数据零差异，无需修改；7—8 月从车型明细聚合，属于实际受影响月份。4 月月末快照不存在空白车型行。
- 数据结果：7 月累计实绩由 `711,908` 更新为 `713,233`，当日由 `29,785` 更新为 `29,833`，达成率 / 同比 / 环比更新为 `106.7% / -18.6% / -6.9%`；8 月累计实绩由 `745,073` 更新为 `746,565`，当日由 `26,975` 更新为 `27,016`，上期累计由 `691,276` 更新为 `692,420`，达成率 / 同比 / 环比更新为 `112.8% / -20.0% / 7.8%`。
- 安全校验：7 月仅有 `343` 个、8 月仅有 `356` 个全车系看板 / 简报叶子值变化，其他 dashboard 与元数据零变化；新增冻结归档回归测试，AI_Digest 全量测试 `135/135`、Python 编译、Node 语法、15 份 JSON 解析及 `git diff --check` 均通过。
- 涉及文件：`docs/data/monthly/2026-07/dashboard.json`、`docs/data/monthly/2026-08/dashboard.json`、`tests/test_public_entry.py`、`README.md`、`SCRIPTS.md` 及本日志。
- 关联提交（如有）：待补充

## 2026-09-16 9 月目标说明窄屏显示修复
- 需求 / 目标：修复 9 月每日简报中“目标取值为 H2 穿透目标 9 月值”在卡片截图或窄屏上看似缺失的问题。
- 根因：数据生成与 GitHub Pages、Cloudflare Pages 部署产物均包含该文案，但前端将同比起始的第二行强制设为不换行；实际文字宽度超过卡片内容区后，末尾目标说明被裁出可视范围。
- 改动内容：保留“同比”起始换到第二行的规则，允许第二行在空间不足时自然换行；更新前端回归测试，防止再次启用强制不换行。
- 验证结果：专项测试、Node 语法与 `git diff --check` 通过；Playwright 在 `1440px` 和 `425px` 视口验证目标说明完整可见，第二行 `scrollWidth` 与 `clientWidth` 一致。
- 涉及文件：`docs/assets/styles.css`、`tests/test_public_entry.py`、`DEV_CHANGELOG.md`。
- 关联提交（如有）：待补充

## 2026-09-16 15:49 全车系简报达成率文案调整
- 需求 / 目标：将每日简报“全车系有效线索”卡片中的“累计达成率”改为“月度目标达成率”。
- 改动内容：仅调整全车系简报生成文案并重建 live 与 `2026-09` 归档；NEV 各车型的累计达成率、趋势摘要字段及所有计算口径保持不变。
- 验证结果：生成器专项测试通过；Playwright 在 `1440px` 与 `425px` 视口确认新文案完整显示且无横向溢出。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`docs/data/dashboard.json`、`docs/data/monthly/2026-09/dashboard.json`、`DEV_CHANGELOG.md`。
- 关联提交（如有）：待补充


## 2026-09-30
- 需求 / 目标：进入 AI_Digest 项目，建立后续操作上下文。
- 操作结果：已定位 D:\WorkCode\AI_Digest，并读取根目录 README.md、SCRIPTS.md 与 DEV_CHANGELOG.md。
- 备注：后续具体任务待补充。

## 2026-10-02 Git 推送与双站部署状态排查
- 需求 / 目标：解释 GitHub 部署失败但附魔工作台仍显示成功的原因，修复跨月测试与工作台状态判断。
- 排查结果：自动提交 `633fa9e` 与手动提交 `9bade6a` 均已成功上传；对应 GitHub Pages 与 Cloudflare Pages workflow 均在 `Run tests` 失败。源业务日期进入 10 月后按既定规则移除探陆独立板块，但一条旧测试仍要求最新工作簿必须包含该板块。
- 改动内容：探陆排序测试改用固定 7 月的合成数据；发布结果增加提交 SHA、推送是否执行及待确认的部署状态；附魔工作台异步查询该提交的两条 Actions，分别展示 Git 推送 / 双站部署结果和链接，部署失败显示错误，无法查询显示待确认；同步修正文案与文档。
- 涉及文件：`scripts/dashboard_publish.py`、`scripts/scheduled_update_runner.py`、对应测试、`README.md`、`SCRIPTS.md`、本日志；附魔工作台的 `scripts/pages_deployment_status.py`、`scripts/manual_fallback_service.py`、对应测试及 `tools/manual-fallback/app.js` / `index.html`。
- 验证结果：AI_Digest 全量测试 `135/135`、附魔工作台全量测试 `71/71` 通过；Node 语法检查通过；真实查询提交 `9bade6a` 正确显示两站部署失败。受限 Windows 环境的 Python 3.14 临时目录权限问题通过仅测试进程的 mkdir 兼容处理避开，未修改产品逻辑。
- 运行限制：现有工作台 Python 进程 `22100` 的停止操作被系统拒绝，未完成服务重启；需重启工作台才能加载新版后端。尚未提交、推送修复或触发重新部署。
- 关联提交（如有）：待补充

## 2026-10-02 发布部署失败修复
- 需求 / 目标：按用户要求提交并推送 AI_Digest 修复，重新触发双站部署。
- 发布内容：探陆跨月测试修正、Git 推送与部署状态字段及提示调整、对应回归测试和项目说明。
- 验证结果：复核工作区差异与上一轮通过的 `135/135` 测试版本一致，远端 `main` 在推送前为 `9bade6a`，`git diff --check` 通过。
- 发布结果：修复提交 `4ec9953` 已通过附魔工作台“仅同步双 Pages”入口成功推送至 `origin/main`；GitHub Pages 运行 `36968002470` 与 Cloudflare Pages 运行 `36968002453` 的测试、构建和部署全部成功。
- 连接异常：受限环境无法启动原 SSH 配置，HTTPS 备用路径中的 `git-remote-https.exe` 随后出现读取内存失败弹窗；远端检查证明该次尝试未上传提交，改用现有工作台发布入口后成功，未重新抓取业务数据。
- 线上核验：GitHub Pages 业务日期为 `2026-10-01`，提交时间为 `2026-10-02T13:12:07`；Cloudflare 命令行数据读取返回 `403`，其部署成功已由对应 Actions 记录确认，未声称该请求完成页面数据核验。
- 运行备注：附魔工作台仍需重启才能加载上一轮已保存的新版部署状态查询逻辑。
- 关联提交：`4ec9953`。

## 2026-10-27 全车系目标说明改为 BSC 指标
- 需求 / 目标：将全车系有效线索简报的 H2 目标说明改为当月 BSC 指标，月份随报表日期自动变化。
- 改动内容：生成文案改为“（目标取值为 X 月 BSC 指标）”；同步当前 live 与 `2026-10` 归档的简报指标行及完整简报文本，更新已有测试断言和脚本说明。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`SCRIPTS.md`、`docs/data/dashboard.json`、`docs/data/monthly/2026-10/dashboard.json`、本日志。
- 验证结果：构建器专项测试 `51/51` 通过；分别检查 `2026-10-01` 与 `2026-11-01`，文案正确显示 10 月与 11 月；当前数据文件只修改目标说明，业务指标和元数据保持原值；UTF-8 BOM、JSON 换行与 `git diff --check` 检查通过。
- 发布状态：本地修改完成，尚未提交或推送。
- 关联提交：待补充。

## 2026-10-27 发布 BSC 目标说明
- 需求 / 目标：按用户要求提交并推送 BSC 目标说明修改，部署到双站。
- 发布内容：全车系有效线索目标说明、按报表月份自动切换逻辑、当前与 10 月归档文案、对应测试和说明。
- 验证结果：发布前变更与上一轮 `51/51` 专项测试通过的版本一致；10 月与 11 月文案已分别校验。
- 发布结果：提交 `de04bea` 已通过附魔工作台发布入口推送至 `origin/main`；GitHub Pages 与 Cloudflare Pages 的公开 `data/dashboard.json` 均已返回“目标取值为10月BSC指标”，业务日期均为 `2026-10-26`。
- 验证限制：GitHub Actions API 连接被远端重置，未取得该次 workflow 结果；双站更新已通过实际公开数据读取确认。
- 关联提交：`de04bea`。

## 2026-11-12 NEV 五车与 NX7 预售趋势
- 需求 / 目标：NEV 四车扩展为五车，加入 NX7，独立趋势从 11 月 13 日预售日开始展示。
- 改动内容：2026 年 11 月起 NEV 总盘、目标与每日简报统一纳入 NX7；10 月及以前保留四车。NX7 的 11 月趋势图、明细和日期元数据同步裁剪为 13—30 日，12 月起恢复从每月 1 日展示。
- 累计口径：保留源表中 NX7 月内预售前的实绩和目标，只调整独立趋势的展示起点；累计是否改为从 13 日计算已询问，答复待补充。
- 数据更新：按真实报告日期 `2026-11-11` 重建 live 与 11 月归档，新增 NX7 板块；预售前报告的累计实绩曲线留空，日实绩明细显示 `-`。读取用户已更新的线索工作簿，未改写两本源工作簿。
- 涉及文件：`scripts/build_dashboard.py`、`tests/test_build_dashboard.py`、`README.md`、`SCRIPTS.md`、当前与 11 月页面数据和摘要、月份索引、本日志。
- 验证结果：构建器专项测试 `56/56`、全量测试 `140/140` 通过；确认原有四款车型板块、ICE、来店、全车系有效线索与本次修改前一致，两本源工作簿及 4—10 月归档哈希不变。受限 Windows 环境的临时目录权限兼容仅在测试进程内处理。
- 发布状态：本地修改完成，尚未提交或推送。
- 关联提交：待补充。

## 2026-11-12 启动本地预览
- 需求 / 目标：提供可访问的本地网址。
- 执行结果：启动 `http://127.0.0.1:4173/`，关闭自动发布；读取页面数据确认已包含 NX7 五车版本。

## 2026-11-12 NX7 调整至 NX8 之前
- 需求 / 目标：NX7 排在 NX8 之前，批量截图使用相同顺序。
- 改动内容：统一车型顺序改为 NX7、NX8、N7、N6、天籁·鸿蒙座舱，页面和每日简报同步更新；批量截图沿用页面顺序，重建当前数据与 11 月归档，更新已有测试断言和说明。
- 验证结果：构建器测试 `56/56` 通过；执行前端实际截图任务与文件名生成函数，确认 NX7 为第 03 张、NX8 为第 04 张；本地预览已返回新顺序，各板块指标、源工作簿及 4—10 月归档保持不变。
- 发布状态：本地修改完成，尚未提交或推送。
- 关联提交：待补充。

## 2026-11-12 发布 NEV 五车及 NX7 调整
- 需求 / 目标：按用户要求提交并推送 NEV 五车、NX7 预售趋势与车型顺序调整。
- 发布范围：构建逻辑、对应回归测试、项目说明、当前与 11 月归档数据，以及用户已更新的线索源工作簿；NX7 的页面、简报与截图顺序均位于 NX8 之前。
- 发布前验证：五车版本全量测试 `140/140`、排序调整后构建器测试 `56/56` 通过；实际前端截图任务与文件名顺序已验证；数据日期维持 `2026-11-11`，NX7 独立趋势从 `2026-11-13` 开始，两本源工作簿与 4—10 月归档哈希核对通过。
- 关联提交：见本条日志所在提交。

## 2026-12-01 月度归档发布网络重试
- 需求 / 目标：处理附魔工作台归档发布时 ssh.github.com:443 连接超时，避免失败后无文件变化就跳过推送。
- 改动内容：发布核心对中断、300 秒超时、连接超时、连接重置及 DNS 故障在 2 秒后重试一次；认证和远端拒绝不重试，保留原 remote、branch、提交与诊断。归档入口启用 push_if_no_changes，并分别反馈本地归档与 Git 发布结果，推送成功仍提示双站部署待确认。
- 涉及文件：scripts/dashboard_publish.py、tests/test_dashboard_publish.py、SCRIPTS.md、本日志；附魔工作台/scripts/month_archive_service.py、tests/test_month_archive_service.py、app.js 及工作区脚本说明。
- 验证结果：Git 发布专项 10/10、归档专项 6/6、定时发布回归 21/21；4 个前端模拟场景和本地 HTTP 集成通过；相关 Python / Node 语法与 git diff --check 通过。扩展工作台测试中两个目标配置测试受系统临时目录权限限制，未改动对应产品逻辑。
- 发布状态：本地归档提交 b33e031 保留，当前相对本地 origin/main 领先 1 笔且仅修改索引时间戳；GitHub 实时查询受当前终端权限 / 网络限制，重新推送与双站部署结果待补充。工作台现有后端未重启，需重启加载修复；本次未修改业务数据、远程或 SSH 配置，未提交、推送。

## 2026-12-29 核对 ICE 来店来源
- 核对取数配置与工作簿，确认 ICE 来店取自 E3S《来店批次分车系汇总表》的按天交叉表，客户来源选全部。本期、上期、同期工作表均按 A 列日期和 B 列来店量读取。

## 2026-12-29 检查 2027 年自动更新
- 核对 4 个取数入口共 10 张报表的真实日期配置，覆盖 2027 年每月首末日、2026 年 12 月 31 日和 2028 年 1 月 1 日。ICE 来店回填前检查三期年月日和数值，缺失则重试，防止同月日错年数据进入日报。
- 修正短月结账时来店上期累计漏算月末天数、重建旧月份导致归档索引回退、新月占位摘要带入上月数据的问题。更新取数、构建、归档测试及脚本说明。
- 验证通过 148 项测试，9 月与 12 月留存的两批 ICE 导出通过校验。在隔离副本模拟跨年取数回填、日期错误拦截、静默补跑、无目标与补录目标、月末及 Pages 构建。正式工作簿、目标和页面共 25 份文件校验一致。
- 最近 8 天任务日志显示首轮成功且静默任务跳过。终端无权读取已注册任务的到期配置。2027 年真实上游数据、月目标、五车日目标及年度调休表待补充。未发布模拟数据，尚未推送代码。

## 2026-12-29 工作台跨年检查
- 更新本地月度归档，避免重做 12 月归档时用占位页覆盖 1 月实绩。未录入年度安排时，未来年份保留固定公历节假日标识。
- 归档、构建校验及四个取数包装器共 48 项通过。业务日覆盖 2027-01-01 和 2028-02-29，只读构建通过。未改业务数据，未推送或发布。

## 2027-01-01 手动兜底 ICE 全国按日查询失败
- 工作台 12:10 日志显示 2026-12-31 业务日的 ICE 全国按日及同期连续三轮返回 HTTP 403。核对两期日期配置，旧工作簿本期仅到 12 月 30 日。
- 取数程序识别明确的报表拒绝错误并停止该轮重试，工作台兼容显示旧服务的失败日志。取数专项 16 项、跨年页面及本机失败快照验证通过。按用户要求暂停，未重新取数、重启服务、回填或发布。上游拒绝原因待补充。

## 2027-01-01 AI_Digest 的 ICE 全国按日切换至 FetchConfigPlatform
- 将 ICE 线索本期和同期改由本机 FetchConfigPlatform 3.1.9 的「主机厂交叉分析统计报表」一次导出。只读复用 cg / 日报-线索 / 全国按日-ICE，保持原条目停用。NEV 和来店取数入口不变。
- 每次导出在独立目录核对日期及 5 项指标合计。AI_Digest 155 项、工作台手动兜底 11 项通过，部分测试使用工作区临时目录。隔离副本用手动导出的 12 月数据和历史月份重建，12 月累计有效线索 487,709，31 日为 36,189。
- 平台已读取两期参数，当前环境在 Playwright 启动时报 WinError 5。新平台在线结果、旧接口 403 原因及 SYSTEM 静默任务的平台可用性待补充。未更改计划任务或正式数据，未发布。

## 2027-01-01 AI_Digest 复核 ICE 导出与静默补跑
- 首轮成功导出两张 ICE 表、后续取数或回填失败时记录批次和校验值。仅当天同一业务日的静默补跑在本机无平台安装时可复核该批次。错年、缺表、文件变化均停止，在线拒绝不改用旧数据。
- AI_Digest 159 项与工作台 11 项测试通过，测试临时目录使用工作区。两期副本重新校验通过。12 月 1 至 30 日手动源比原工作簿少 5,069 条有效线索，多 5 批到店。
- 取数平台再次在浏览器启动时报 WinError 5，计划任务查询被拒绝。线上导出结果和实际静默运行待补充。正式工作簿、页面与平台配置校验一致，未发布或重注册任务。

## 2027-01-01 AI_Digest 直接使用取数平台内置全国按日 ICE 报表
- 两期按顺序调用 FetchConfigPlatform 的内置报表 `ice_national_daily`，只指定日期与运行参数。去掉旧模板、cg 方案及运行时查询覆盖，分目录校验同名文件。未接入手动文件。
- 桌面 13:46:30 实测内置报表本期查询耗时 0.1651 秒，收到 HTTP 403，已停止，未执行同期、回填或发布。服务端拒绝原因待补充。当天另 3 份督导后台报表在查询阶段失败，未核实其状态码。
- AI_Digest 161 项、工作台手动兜底 11 项测试通过，部分测试使用工作区临时目录。正式工作簿及看板数据文件校验一致。

## 2027-01-01 手动兜底更新重新拉取 2026-12-31
- 13:50:13 至 13:54:42 通过工作台运行线索与来店 10 表更新，批次 `20261231_20270101-135013`。NEV 全国按日两份导出成功，平台内置 ICE 本期查询 3 次均返回 HTTP 403，原因待补充。ICE 同期及来店未执行。
- 未使用手动文件，未回填或发布。核对两个正式工作簿及两份看板数据文件，SHA-256 均与运行前一致，看板日期仍为 2026-12-30。

## 2027-01-01 手动兜底更新使用 E3S 浏览器导出 ICE 全国按日
- 新增 `ice_daily_browser.py`，沿用日报取数平台门户登录及全国按日配置，在网页选择日期、点击查询并下载。核对全国、按日、全车系和渠道，再校验两期日期和 5 项合计。遇到 503 在同页等 5 秒再查一次，拒绝访问或空结果不交付。保留显式 `--source platform`，未改安装版平台或计划任务。
- 批次 `20261231_20270101-140604` 在 E3S 页面出现 503 后由工作台重试成功。两份自动下载分别覆盖 61 和 31 天。2026 年 12 月 ICE 有效线索 487,709 条，31 日为 36,189 条。未使用手动文件。已核对工作簿、6 张来店表的日期、当前看板和 12 月归档。
- 工作台完成 10 表更新，自动发布提交 `d35b6d7`。对应 GitHub Pages 和 Cloudflare Pages 部署均成功。当前终端直连站点受限，未独立验证外网缓存。工作台已实跑有界面浏览器，常驻服务未重启，后续手动任务的显窗参数在服务重新加载后生效。
- AI_Digest 166 项、手动兜底 11 项测试通过，使用工作区临时目录。页面 503 同页重试通过模拟测试。定时静默任务在线验证待补充。

## 2027-01-02 全车系 CCL 文案与年度目标
- 全车系有效线索的目标说明按报表月份显示 CCL 管控目标。NEV 保留 GTM 说明，按年份读取“2027年目标”或“2026年目标竖版”，兼容旧版“目标竖版”。
- 核对 1 月全车系月目标 568,408 和 NEV 五车 155 条日目标合计 377,089。实绩底表截至 12 月 31 日，1 月首页和归档展示目标并标明实绩待更新。未改写用户工作簿或 12 月归档。
- 171 项测试通过。隔离副本验证首次回填后恢复达成率并同步归档，空白月不能覆盖已归档实绩。终端核验 NEV 来店导出时受 WinError 5 限制，元旦实绩待补充。
- 提交 `13e4a7c` 的双站部署均成功。前端核验发现数字高亮会在月份前插入空格，已修正并保留高亮。补充单双位月份渲染测试后 172 项通过。
