# 脚本使用手册

最后更新：2027-01-02

## scripts/build_dashboard.py

- 路径：`./scripts/build_dashboard.py`
- 作用：读取 `NEV+ICE_xsai.xlsm` 与 `NEV+ICE_ldai.xlsm`，抽取线索与来店页面数据，输出静态站点使用的 `JSON`
- 使用方法：
  - `python scripts/build_dashboard.py --workbook data/source/NEV+ICE_xsai.xlsm --arrival-workbook data/source/NEV+ICE_ldai.xlsm --out docs/data/dashboard.json`
  - 指定摘要输出：`python scripts/build_dashboard.py --workbook data/source/NEV+ICE_xsai.xlsm --arrival-workbook data/source/NEV+ICE_ldai.xlsm --out docs/data/dashboard.json --summary-out docs/data/dashboard.summary.json`
  - 指定业务日期覆盖：`python scripts/build_dashboard.py --workbook data/source/NEV+ICE_xsai.xlsm --arrival-workbook data/source/NEV+ICE_ldai.xlsm --out docs/data/dashboard.json --report-date 2026-04-20`
  - CI 保留已提交的源文件时间：`python scripts/build_dashboard.py --workbook data/source/NEV+ICE_xsai.xlsm --arrival-workbook data/source/NEV+ICE_ldai.xlsm --out docs/data/dashboard.json --preserve-input-modified-times`
- 运行前提：
  - 本机可用 `Python`
  - 已执行 `pip install -r requirements.txt`
  - 两本源工作簿已经在 Excel 中重算并保存
- 输出结果：
  - `docs/data/dashboard.json`
  - `docs/data/dashboard.summary.json`
- 备注：
  - 脚本优先读取面板页的缓存展示结果，而不是在 `Python` 里复刻全部 Excel 公式；这样和原模板展示更一致，但前提是源文件已保存最新计算结果
  - 如果只有 `generatedAt` 变化、其余内容没变，脚本不会重复改写 `docs/data/dashboard.json`，更适合定时任务或 CI 场景
  - 摘要文件会输出报表日期、输入文件修改时间、dashboard 数量、section 数量以及本次是否真的发生内容更新
  - `--report-date` 支持 `YYYY-MM-DD` 与 `YYYYMMDD`，用于本地取数后强制按指定业务日期重建页面数据，避免依赖 Excel 缓存公式日期
  - `--preserve-input-modified-times` 仅供 GitHub Actions 重建使用：它会严格复用现有 dashboard 与 summary 中已提交的两本源工作簿修改时间，避免 checkout 后的 UTC 文件时间覆盖本地实际记录；本地更新不要启用该参数
  - 趋势表的 `columnMeta` 现在会同时输出 `holiday / weekend / makeupWorkday / regularWorkday` 语义，前端据此显示 `节 / 周 / 班` 标签并区分补班日
  - 来店环比按本月日号与上月日期对齐；本月日期超出上月天数时，当日环比回退使用上月最后一天，累计环比仍按实际上月日期去重，避免重复累计月末数据。本月全月结束时即为本月全月对比上月全月
  - `NEV 线索趋势` 会从 `全国按日NEV` 精确匹配车型 `2026款探陆`；探陆独立区块仅保留截至 `2026-09-09` 的历史数据，2026 年 9 月趋势固定停在该日，`2026-10` 起不再生成该区块。全车系有效线索继续按源表全量汇总，包含后续探陆数据及车型列为空白的 NEV 数据；空白车型不生成独立趋势板块。受影响的 `2026-07`、`2026-08` 历史归档已用各自月末 Git 源表快照回补，5—6 月旧版预汇总口径原本已包含该数据；原有 7—9 月历史归档不删除，批量截图始终跳过探陆
  - 每日简报固定展示全车系有效线索、NEV新增线索、来店简报三块；全车系月目标按报表月份读取 `config/dashboard_targets.json`（2026 年 7 月为 `668,262`），可由附魔工作台“手动兜底更新”工具维护；同比读取 `全国按日NEV-同期` 与 `全国按日ICE-同期`；累计环比按本月截至报告日与上月同日的累计值比较，本月日期超出上月天数时回退到上月最后一天，确保每日简报与趋势卡口径一致；全车系目标说明紧跟指标文字，NEV 目标说明显示在板块下方，两者月份均按报表月份自动生成
  - 十五代轩逸底表和历史归档继续保留，但当前与历史月份页面均不再渲染该区块
  - 全车系有效线索简报按报表月份生成目标说明。1 月显示“（目标取值为CCL输入的管控目标1月值）”。NEV 新增线索保留 GTM 说明。
  - NEV 日目标按报表年份依次匹配“YYYY年目标”“YYYY年目标竖版”和旧版“目标竖版”，读取第 2 行的“合计”列，按日期和车型筛选。新月仅录入目标时，手动构建会保留目标并将实绩标为待更新。定时取数遇到整月无实绩会停止发布，已有实绩归档禁止被待更新页面覆盖。
  - `2026-11` 起 NEV 总盘、目标与每日简报纳入 NX7，改为五车口径，车型页面、简报与批量截图顺序为 NX7、NX8、N7、N6、天籁·鸿蒙座舱；10 月及以前仍为四车。NX7 在 `2026-11` 的独立趋势与明细从 `2026-11-13` 预售日开始展示，累计实绩和目标保留月内此前数据；预售前报告的累计实绩曲线留空，日实绩明细显示 `-`，12 月起恢复从每月 1 日展示

## scripts/purge_jsdelivr_cache.py

- 路径：`./scripts/purge_jsdelivr_cache.py`
- 作用：遗留的 jsDelivr CDN 缓存诊断工具；正式发布链与 GitHub Pages workflow 均不再调用
- 使用方法：
  - 清理默认公开入口缓存：`python scripts/purge_jsdelivr_cache.py`
  - 指定仓库与分支：`python scripts/purge_jsdelivr_cache.py --repository django604/AI_Digest --ref main`
  - 调整重试次数与单次超时：`python scripts/purge_jsdelivr_cache.py --attempts 3 --timeout 20`
  - 只清理日常发布数据：`python scripts/purge_jsdelivr_cache.py --dashboard-only`
  - 针对其他静态目录做验证：`python scripts/purge_jsdelivr_cache.py --docs-dir <目录>`
- 输出结果：
  - 逐文件输出 `[OK]` 或 `[FAIL]` 及实际 purge URL
  - 最后输出总文件数、成功数、失败数和关键文件失败数
- 备注：
  - 正式公开入口仅为 `https://django604.github.io/AI_Digest/`
  - 该脚本只保留给历史问题诊断，不应作为 Pages 是否发布成功的判断条件
  - SVG 入口、前端 JS/CSS、当前 dashboard、月度索引及所有月度 dashboard/summary 属于脚本内部的关键文件；任一关键文件清理失败时脚本返回非零退出码，但不会影响正式 Pages 发布
  - purge API 返回 `throttled=true` 表示该路径刚刚清理过，脚本会记录为 `[THROTTLED]` 并按成功处理，避免紧邻的自动/手动刷新互相误伤
  - Python 调用方可通过 `repo_paths` 只诊断指定仓库路径；`--dashboard-only` 对应 5 条数据路径
  - 图片、字体等非关键资源也会清理并报告失败，但不会因单个非关键文件失败阻断 dashboard 发布
  - purge API 不需要账号、Token 或其他秘密信息

## scripts/fetch_daily_data.py

- 路径：`./scripts/fetch_daily_data.py`
- 默认抓取 4 张线索表和 6 张来店表，分别回填 `NEV+ICE_xsai.xlsm` 与 `NEV+ICE_ldai.xlsm` 后重建 `docs/data/dashboard.json`。ICE 线索通过 E3S 网页查询并导出，NEV 线索和来店沿用原取数入口。
- 使用方法：
  - `python scripts/fetch_daily_data.py`
  - 指定业务日期：`python scripts/fetch_daily_data.py --business-date 2026-04-20`
  - 仅更新 4 张线索表：`python scripts/fetch_daily_data.py --business-date 2026-04-20 --leads-only`
  - 调试浏览器流程：`python scripts/fetch_daily_data.py --business-date 2026-04-20 --headed --keep-runtime`
- 运行前提：
  - 本机可用 `Python`
  - 已执行 `pip install -r requirements.txt`
  - 每日取数使用的 Python 环境必须能导入 `playwright`；附魔工作台启动器使用 `D:\WorkCode\.venv` 时，请在该环境安装本文件中的依赖
  - 同级目录存在 `../日报取数平台/日报线索NEV源/getdata.py` 和 `../日报取数平台/日报来店ICE源/getdata.py`
  - ICE 线索使用 `../日报取数平台/日报线索ICE源/` 的门户登录和全国按日筛选配置，需要本机 Chrome 或 Edge。命令行登录覆盖参数只传入其他取数任务。
  - 运行环境可以正常打开本地 Chrome 并访问目标系统
- 输出结果：
  - 更新 `data/source/NEV+ICE_xsai.xlsm` 中 `全国按日NEV`、`全国按日NEV-同期`、`全国按日ICE`、`全国按日ICE-同期`
  - 更新 `data/source/NEV+ICE_ldai.xlsm` 中 NEV/ICE 的本期、上期、同期共 6 张来店表
  - 更新 `docs/data/dashboard.json`
  - 更新 `docs/data/dashboard.summary.json`
- 备注：
  - 默认按当天的 `N-1` 作为业务日期，也可通过 `--business-date` 显式覆盖
  - `--leads-only` 仅运行 NEV / ICE 两个线索抓取任务，只回填 `全国按日NEV`、`全国按日NEV-同期`、`全国按日ICE`、`全国按日ICE-同期`；来店抓取和来店工作簿写入会跳过，Dashboard 继续读取现有 `NEV+ICE_ldai.xlsm`
  - 十五代轩逸已于 `2026-07-15` 停更：不再抓取或回填 `十五代轩逸按日`，历史数据保留但页面不再展示
  - 脚本运行成功后会自动清理 `.runtime/daily_update/` 临时目录；若带 `--keep-runtime`，会保留导出文件与日志便于排查
  - NEV 线索中的 `全国按日` 会通过 `scripts/run_leads_nev_exports.py` 内部包装器复用 `日报线索NEV源`，并在运行时显式清空 FineReport 平台默认的 `营业状态` 筛选，避免只取 `营业店`
  - NEV 线索共享初始化的参数上下文等待上限为 `30000ms`；上下文稳定后会提前继续，用于兼容网络较慢时 `load/content` 晚于默认 `10000ms` 到达的情况
  - NEV 来店中的 `本期/上期/同期` 会通过 `scripts/run_arrival_nev_exports.py` 复用 `日报线索NEV源` 的“全国按日 NEV”报表，固定使用“时间统计方式=日、区域显示=全国、指标展示=自定义展示、指标筛选=到店转化 / 新增到店量、基准车系汇总=False”；本期结束日保持业务日，上期和同期自动扩展到各自自然月月末，参数上下文等待上限为 `30000ms`
  - ICE 来店中的 `本期/上期/同期` 会通过 `scripts/run_arrival_ice_exports.py` 内部包装器强制把 Tableau 交叉表缩略图入口锁定到 `来店批次分车系汇总表_按天T`；本期结束日保持业务日，上期和同期自动扩展到各自自然月月末
  - NEV / ICE 上期和同期来店兼容业务日或对照期结束日后缀。本期按业务日匹配。ICE 来店还会核对三张表内的完整年月日和来店量，允许数值 0。缺日或缺数时重试，仍不完整则在回填工作簿前停止，日志记录首个缺失日期。
  - 每项抓取任务结束后会校验预期 Excel 数量。导出不完整会触发任务级重试，明确的报表访问拒绝会停止本次取数。
  - NEV 来店新导出保留“日期 × 意向基准车系”的 5 列明细结构；Dashboard 按“日期”汇总“新增到店量”，并继续兼容历史两列“日期 / 来店量”工作表
  - 该脚本只负责本地更新；静态部署到 `GitHub Pages` 后不会自动具备浏览器取数能力

## scripts/run_leads_nev_exports.py

- 路径：`./scripts/run_leads_nev_exports.py`
- 作用：作为 `日报线索NEV源/getdata.py` 的轻量包装器，清空 `全国按日` 默认营业状态筛选，并生成去年同月周期的 `全国按日-同期`
- 使用方法：
  - 一般不单独调用，由 `python scripts/fetch_daily_data.py ...` 自动串联
  - 需要单独验证时可执行：`python scripts/run_leads_nev_exports.py --business-date 2026-06-09 --report-keys national_daily,national_daily_same_period`
- 备注：
  - 该包装器不会改动兄弟项目源码，只在运行时 monkey-patch `report_fetcher.report_configs.REPORT_CONFIGS` 与日期 resolver
  - 同期周期固定为去年同月首日至月末；完整月用于趋势明细，Dashboard 同比卡片仍按当前业务日对齐计算
  - 空列表 `[]` 表示该筛选条件不选任何营业状态，用来覆盖平台新增的默认 `营业店`

## scripts/run_leads_ice_exports.py

- 路径：`./scripts/run_leads_ice_exports.py`
- 默认调用 `scripts/ice_daily_browser.py`，通过 Playwright 在 E3S「主机厂交叉分析统计报表」选择日期、点击查询并下载 Excel。核对网页提交的统计方式、品牌、渠道、车系和地域范围。
- 使用方法：
  - 一般不单独调用，由 `python scripts/fetch_daily_data.py ...` 自动串联
  - 单独执行 `python -X utf8 scripts/run_leads_ice_exports.py --business-date 2026-12-31` 只导出并校验两张 ICE 线索表到 `.runtime/ice/数据源1231/`，不回填或发布。
- 备注：
  - 同一浏览器依次查询上月首日至业务日、去年同月完整自然月。两份文件统一按业务日命名为 `全国按日ICE-MMDD.xlsx` 和 `全国按日ICE-同期-MMDD.xlsx`。
  - HTTP 响应或页面提示 503 时，在同一页面等待 5 秒后再点一次查询。若页面拒绝访问、没有有效报表行或筛选范围不一致，本次不导出该表。
  - 每次尝试在独立目录取数。`scripts/ice_daily_files.py` 核对完整日期、重复日期、线索总量、有效线索量、到店量、订单量和成交量的逐日值与合计。全部通过后才交给回填程序。
  - 工作台手动更新显示 ICE 浏览器窗口。单独执行可加 `--headed` 显示浏览器，计划任务默认无头。只在显式指定 `--source platform` 时调用已安装的 FetchConfigPlatform 内置报表。网页失败时不自动切换接口或读取手动文件。

## scripts/run_arrival_nev_exports.py

- 路径：`./scripts/run_arrival_nev_exports.py`
- 作用：作为 `日报线索NEV源/getdata.py` 的轻量包装器，基于“全国按日 NEV”生成 `NEV本期/上期/同期` 新增到店量明细
- 使用方法：
  - 一般不单独调用，由 `python scripts/fetch_daily_data.py ...` 自动串联
  - 需要单独验证时可执行：`python scripts/run_arrival_nev_exports.py --business-date 2026-09-10 --report-keys store_current_period,store_previous_period,store_same_period --capture-wait-ms 30000`
- 备注：
  - 该包装器不会改动兄弟项目源码，只在运行时深拷贝 `national_daily` 配置并扩展日期 resolver
  - 三份报表固定为“日 / 全国 / 自定义展示 / 到店转化·新增到店量 / 不勾选基准车系汇总”，并清空 FineReport 默认营业状态筛选
  - 本期为当月首日至业务日，上期为上月完整自然月，同期为去年同月完整自然月；导出 Excel 保留平台原始 5 列车型明细结构

## scripts/run_arrival_ice_exports.py

- 路径：`./scripts/run_arrival_ice_exports.py`
- 作用：作为 `日报来店ICE源/getdata.py` 的轻量包装器，对 `ICE本期/上期/同期来店` 改写 Tableau 导出配置
- 使用方法：
  - 一般不单独调用，由 `python scripts/fetch_daily_data.py ...` 自动串联
  - 需要单独验证时可执行：`python scripts/run_arrival_ice_exports.py --business-date 2026-04-20 --report-keys store_batch_vehicle_summary_本期_来店,store_batch_vehicle_summary_上期_来店,store_batch_vehicle_summary_同期_来店`
- 备注：
  - 该包装器不会改动兄弟项目源码，只在运行时 monkey-patch `build_effective_report_configs`
  - 默认更新时，本期仍取月初至业务日，上期与同期取各自完整自然月；显式传入 `--end-date` 时尊重人工结束日
  - 这里不能把 `crosstab_sheet_name` 直接改成 `来店批次分车系汇总表_按天T`，否则 Tableau 导出响应里会因为拿不到真实的 `sheetdocId` 而失败

## scripts/rebuild_dashboard.ps1

- 路径：`./scripts/rebuild_dashboard.ps1`
- 作用：按项目当前默认路径一键重建 `docs/data/dashboard.json`
- 使用方法：
  - `powershell -ExecutionPolicy Bypass -File scripts/rebuild_dashboard.ps1`
  - 指定输入输出路径：`powershell -ExecutionPolicy Bypass -File scripts/rebuild_dashboard.ps1 -Workbook data/source/NEV+ICE_xsai.xlsm -ArrivalWorkbook data/source/NEV+ICE_ldai.xlsm -Out docs/data/dashboard.json -SummaryOut docs/data/dashboard.summary.json`
- 运行前提：
  - 本机可用 `Python`
  - 已执行 `pip install -r requirements.txt`
  - `data/source/NEV+ICE_xsai.xlsm` 与 `data/source/NEV+ICE_ldai.xlsm` 已更新并保存
- 输出结果：
  - 更新 `docs/data/dashboard.json`
  - 更新 `docs/data/dashboard.summary.json`
- 备注：
  - 这个脚本只负责本地重建数据；要让 GitHub Pages 与 Cloudflare Pages 同步更新，仍然需要把变更提交并推送到 GitHub
  - 脚本会优先使用 `python`，找不到时自动回退到 `py -3`

## scripts/scheduled_update_runner.py

- 路径：`./scripts/scheduled_update_runner.py`
- 作用：作为 Windows 计划任务的实际执行入口，按当天 `N-1` 自动调用 `fetch_daily_data.py` 背后的 `run_update()`；支持 `interactive` 弹窗模式与 `silent` 静默模式，并通过文件锁避免双任务重复回填同一批数据
- 使用方法：
  - 手动静默验证：`python scripts/scheduled_update_runner.py --mode silent`
  - 调试登录态弹窗 + 有头浏览器：`python scripts/scheduled_update_runner.py --mode interactive --headed --suppress-start-message`
  - 指定业务日期：`python scripts/scheduled_update_runner.py --mode interactive --business-date 2026-04-21`
- 输出结果：
  - 写入 `.runtime/scheduled_update/<timestamp>/scheduled_update.log`
  - 写入 `.runtime/scheduled_update/<timestamp>/run_meta.json`
  - 写入 `.runtime/scheduled_update/<timestamp>/result.json`
- 备注：
  - 正常计划任务场景下不需要额外带 `--suppress-*` 参数；`silent` 模式会自动关闭全部弹窗
  - `interactive` 模式下，启动窗口弹出后若 2 分钟内未点击“开始更新”，系统会自动继续执行
  - 一旦开始执行，窗口不会中途消失，而是切换为进度条视图，并根据日志阶段持续推进完成进度
  - 更新完成或失败后，结果会在同一个窗口里展示，随后自动关闭
  - 无论是 `interactive` 还是 `silent`，都会写同一套日志 / 结果文件；若发现已有任务持锁，当前任务会记一次 `skipped` 并直接退出
  - `09:00` 交互任务失败时，结果窗口会明确提示“已进入二次更新”；`09:20` 静默任务带 `--fallback-only`，只有当天没有成功更新记录时才执行，首轮已经成功则登记 `successful-run-already-completed` 并跳过抓取
  - 首轮已导出两张 ICE 线索表，但后续取数或回填失败时，失败记录会保留本批目录名与两张表的 SHA-256。静默补跑身份未安装取数平台时，只允许使用当天同一业务日期最近一次失败首轮的这对文件。补跑会复核批次、文件校验值、日期和指标合计，再复制到本次运行目录。
  - 默认注册的静默任务使用 `SYSTEM`，需要单独验证浏览器与门户登录。工作台手动更新始终在线取数，查询被拒时不切换到本地文件。
  - 每次重建都会读取 `config/dashboard_targets.json`，因此附魔工作台保存的全车系有效线索月目标同样适用于每日自动更新
  - 当前 09:00 交互任务与 09:20 静默兜底任务均带 `--auto-publish`；发布成功后同一 Git push 会触发 GitHub Pages 与 Cloudflare Pages 两条独立 workflow

## scripts/register_daily_update_task.ps1

- 路径：`./scripts/register_daily_update_task.ps1`
- 作用：在当前 Windows 机器上注册每天自动执行的双计划任务，默认前缀为 `AI_Digest_Daily_Update`
- 使用方法：
  - 直接注册默认任务：`powershell -ExecutionPolicy Bypass -File scripts/register_daily_update_task.ps1`
  - 自定义时间：`powershell -ExecutionPolicy Bypass -File scripts/register_daily_update_task.ps1 -Time 09:00`
  - 自定义静默兜底延迟：`powershell -ExecutionPolicy Bypass -File scripts/register_daily_update_task.ps1 -Time 09:00 -SilentDelayMinutes 20`
  - 自定义 Python 路径：`powershell -ExecutionPolicy Bypass -File scripts/register_daily_update_task.ps1 -PythonPath C:\Python313\pythonw.exe`
- 备注：
  - 计划任务按当前 Windows 本地时区执行；这台机器的场景即北京时间
  - 注册脚本会优先使用 `pythonw.exe`，避免计划任务运行时弹黑色控制台窗口
  - 脚本默认注册两条任务：`AI_Digest_Daily_Update_Interactive` 会在登录态下弹窗执行，`AI_Digest_Daily_Update_Silent` 会以 `SYSTEM` 服务账号在未登录时静默兜底；静默任务默认延后 20 分钟，避免主任务正常取数期间因持锁而直接跳过
  - 两条任务通过 `scheduled_update_runner.py` 内部的文件锁互斥，避免同时回填 Excel 与 dashboard 数据

## scripts/publish_dashboard.ps1

- 路径：`./scripts/publish_dashboard.ps1`
- 作用：一键重建 `dashboard.json`，把发布所需文件提交并推送到 GitHub；随后由两条独立 GitHub Actions workflow 并行部署 GitHub Pages 与 Cloudflare Pages
- 使用方法：
  - `powershell -ExecutionPolicy Bypass -File scripts/publish_dashboard.ps1`
  - 指定提交信息：`powershell -ExecutionPolicy Bypass -File scripts/publish_dashboard.ps1 -CommitMessage "Update dashboard data"`
  - 指定远程与分支：`powershell -ExecutionPolicy Bypass -File scripts/publish_dashboard.ps1 -Remote origin -Branch main`
- 运行前提：
  - 当前目录已经初始化为 Git 仓库
  - 已配置好 Git 远程仓库，例如 `origin`
  - 本机可用 `Python`
  - 已执行 `pip install -r requirements.txt`
  - `data/source/NEV+ICE_xsai.xlsm` 与 `data/source/NEV+ICE_ldai.xlsm` 已更新并保存
- 输出结果：
  - 更新 `docs/data/dashboard.json`
  - 更新 `docs/data/dashboard.summary.json`
  - 自动提交并推送发布相关文件
  - 推送成功后同时触发 GitHub Pages 与 Cloudflare Pages workflow
- 备注：
  - 这个脚本现在只是薄封装，实际的 rebuild / stage / commit / push 逻辑在 `./scripts/dashboard_publish.py`
  - 默认只会提交这 4 个文件：两本 Excel 源文件、`docs/data/dashboard.json` 和 `docs/data/dashboard.summary.json`
  - 如果工作区里已经暂存了别的文件，脚本会主动拦住，避免把无关改动一起推上去

## scripts/dashboard_publish.py

- 路径：`./scripts/dashboard_publish.py`
- 作用：统一承担发布前检查、重建、`git add`、`git commit` 与 `git push`；GitHub Pages 和 Cloudflare Pages 部署由两条 GitHub Actions workflow 独立完成
- 使用方法：
  - `python scripts/dashboard_publish.py --remote origin --branch main`
  - 跳过重建：`python scripts/dashboard_publish.py --skip-rebuild`
  - 允许已有暂存文件：`python scripts/dashboard_publish.py --allow-existing-staged`
- 备注：
  - 定时更新与附魔工作台手动兜底会调用这个 Python 入口
  - 独立 GitHub 推送会比较 `config/dashboard_targets.json` 与 live / 当前月归档中的全车系有效线索目标；发现目标尚未写入页面时先自动重建，再提交推送。每日更新已生成一致页面时继续跳过重复重建
  - `git push` 每次带 300 秒超时，中断、连接超时、连接重置和 DNS 解析失败会在 2 秒后重试一次；认证失败或远端拒绝不重试，失败时保留完整阶段、命令、退出码与输出。重试复用原 remote、branch 和本地提交，不改 Git / SSH 配置
  - Python 调用方可传入 `push_if_no_changes=True`，在没有新的发布文件可提交时仍执行 `git push`；默认值为 `False`，原定时更新与更新后自动发布行为不变
  - `git push` 成功即视为本地发布完成；远端两条 workflow 继续并行完成 GitHub Pages 与 Cloudflare Pages 部署
  - 返回 `publishCommitSha`、`publishPushAttempted` 与 `deploymentStatus`，用于区分 Git 推送结果和后续部署结果；推送成功时部署初始状态为 `pending`，不宣称网页部署成功
  - 附魔工作台按发布提交 SHA 异步查询双站 Actions，分别展示等待 / 成功 / 失败及运行链接；网络失败或提交信息缺失时显示待确认，只有两条 workflow 都成功才显示整体成功
  - 月度归档入口会传入 `push_if_no_changes=True`，发布文件无新变化时仍检查并推送已有提交，避免失败后重试被跳过；归档已保存但推送失败时保留本地成功状态并单独报告发布错误
  - 专项验证：`python -B -X utf8 -m unittest discover -s tests -p test_dashboard_publish.py -v`

## scripts/serve_dashboard.py

- 路径：`./scripts/serve_dashboard.py`
- 作用：启动一个指向 `docs/` 目录的 `ThreadingHTTPServer`，并在访问 `/docs`、`/AI_Digest` 等“干净 URL”时自动回退到 `index.html`；同时暴露 dashboard 数据和历史归档索引；手动兜底更新与月度归档发布入口已迁移到附魔工作台
- 使用方法：
  - `python scripts/serve_dashboard.py --port 4173 [--open-browser]`
  - 作为 GitHub Pages 远端后端：`python scripts/serve_dashboard.py --host 0.0.0.0 --port 4173 --no-open-browser --cors-allow-origin https://<你的-pages-域名>`
  - 只想本地刷新、不自动推 GitHub 时：`python scripts/serve_dashboard.py --port 4173 --no-auto-publish`
  - 自定义访问日志目录：`python scripts/serve_dashboard.py --access-log-dir .runtime\\custom_access_logs`
  - 关闭访问日志：`python scripts/serve_dashboard.py --no-access-log`
- 运行前提：
  - 本机可用 `Python`（仅使用标准库）
- 输出结果：
  - 控制台展示访问地址，例如 `http://127.0.0.1:4173`
- 备注：
  - 端口被占用或目录缺失时会在控制台给出错误提示；按 `Ctrl+C` 即可退出
  - API 端点包括 `/api/update-status`、`/api/update-data`、`/api/dashboard-data`、`/api/dashboard-summary`、`/api/dashboard-archive`
  - `--cors-allow-origin` 可重复传入多个域名；默认允许 `*`
  - 默认会把页面访问与关键 API 访问写到 `.runtime/access_logs/visits-YYYYMMDD.jsonl`，记录 `clientIp`、`remoteAddr`、`forwardedFor`、时间、路径、状态码、`User-Agent` 与 `Referer`
  - 访问日志只保留在服务端，不会展示在前端页面；静态资源和 `/api/update-status` 这类高频噪声请求默认不写入
  - `/api/update-status` 与 `/api/update-data` 仅保留兼容响应，会提示手动兜底更新已迁移到附魔工作台
  - “保存当前月为历史数据”写入动作已迁移到 `附魔工作台` 的 `/api/archive-current-month`，避免 GitHub Pages 静态站点发起无效 POST
  - 月初归档开启新月份时，会在 `docs/data/monthly/YYYY-MM/` 生成空白 dashboard/summary，并让新月份入口指向该空白归档，避免新月份继续展示上月末 live 数据

## start_dashboard_server.bat

- 路径：`./start_dashboard_server.bat`
- 作用：为 `scripts/serve_dashboard.py` 提供双击即可启动的 Windows 快捷入口，默认启动本机仪表盘服务并自动打开浏览器
- 使用方法：
  - 资源管理器中双击 `start_dashboard_server.bat`
  - 需要透传参数时也可在命令行执行：`start_dashboard_server.bat --no-auto-publish`
- 运行前提：
  - 本机已安装 `Python`，或项目目录下存在 `.venv\Scripts\python.exe` / `venv\Scripts\python.exe`
- 备注：
  - 脚本会优先使用项目内虚拟环境，其次尝试 `python`，最后回退到 `py -3`
  - 额外参数会原样转发给 `scripts/serve_dashboard.py`
  - 启动后按 `Ctrl+C` 即可停止服务；若启动失败，窗口会保留错误信息，避免一闪而过

## docs/data/runtime-config.json

- 路径：`./docs/data/runtime-config.json`
- 作用：给静态前端提供远端数据服务地址，让 GitHub Pages 页面可读取独立后端的最新 dashboard 数据
- 使用方法：
  - `serviceBaseUrl`：填写远端后端基地址，例如 `https://digest-api.example.com`
  - `dashboardDataUrl`：可选；留空时前端默认使用 `${serviceBaseUrl}/api/dashboard-data`
- 备注：
  - 该文件适合保存公开可见的服务地址，不应放置账号密码等敏感配置
  - 如果两个字段都留空，公开页面会回退到静态 `docs/data/dashboard.json` 浏览模式；此时如需手动兜底或月度归档发布，请打开 `附魔工作台`

## tests/test_build_dashboard.py

- 路径：`./tests/test_build_dashboard.py`
- 作用：校验 `build_dashboard.py` 的关键输出结构，以及源工作簿缺 sheet / 缺列 / 参数日期无效时能否及时失败
- 使用方法：
  - `python -m unittest discover -s tests -v`

## tests/test_fetch_daily_data.py

- 路径：`./tests/test_fetch_daily_data.py`
- 作用：校验 `fetch_daily_data.py` 的业务日期解析、导出文件匹配、工作簿回填与 `report_date_override` 重建逻辑
- 使用方法：
  - `python -m unittest discover -s tests -v`

## tests/test_run_arrival_ice_exports.py

- 路径：`./tests/test_run_arrival_ice_exports.py`
- 作用：校验 ICE 来店包装器会把导出缩略图入口锁定到 `来店批次分车系汇总表_按天T`，同时保留真实的 `crosstab_sheet_name`
- 使用方法：
  - `python -m unittest discover -s tests -v`

## tests/test_serve_dashboard.py

- 路径：`./tests/test_serve_dashboard.py`
- 作用：校验本地 dashboard 服务的静态数据、历史归档、访问日志和迁移提示 API 行为
- 使用方法：
  - `python -m unittest discover -s tests -v`
## Auto Publish Update

- `scripts/scheduled_update_runner.py` now supports `--auto-publish`, `--publish-remote`, `--publish-branch`, and `--publish-commit-message`.
- `scripts/register_daily_update_task.ps1` now supports `-AutoPublish`, `-PublishRemote`, and `-PublishBranch`.
- Auto publish calls `scripts/dashboard_publish.py --skip-rebuild`, so the scheduled task reuses the existing guarded git add/commit/push flow instead of rebuilding `dashboard.json` twice.
- If the silent fallback task runs as `SYSTEM`, make sure `SYSTEM` can use Git credentials on this machine, or the refresh step may succeed while publish still fails.
## scripts/run_silent_test_once.ps1

- 路径：`./scripts/run_silent_test_once.ps1`
- 作用：用于本次锁屏静默更新验证，调用 `scheduled_update_runner.py --mode silent --keep-runtime`，并在传入 `TaskName` 时于执行结束后注销对应的临时计划任务
- 使用方法：一般不单独手动运行，由一次性 Windows 计划任务以 `-File scripts/run_silent_test_once.ps1 -TaskName <task-name>` 方式调用
- 备注：这是临时测试包装器，不会改动正式日常计划任务的触发时间
## 月度归档

- `scripts/build_dashboard.py`：除当前 `docs/data/dashboard.json`、`docs/data/dashboard.summary.json` 外，还会同步生成 `docs/data/monthly/YYYY-MM/dashboard.json`、`docs/data/monthly/YYYY-MM/dashboard.summary.json`，并维护 `docs/data/monthly/index.json`。
- `scripts/serve_dashboard.py`：提供 `/api/dashboard-archive`；`/api/dashboard-data` 与 `/api/dashboard-summary` 支持 `?month=YYYY-MM`，供前端按年月加载历史归档或当前源数据月份入口。写入型的月度归档发布已迁移到 `附魔工作台`；若源数据更新时间为每月首日，会为新月份写入空白归档并将索引入口指向该空白文件。

## scripts/probe_system_git_publish.ps1

- 路径：`./scripts/probe_system_git_publish.ps1`
- 作用：以 `SYSTEM` 身份验证当前仓库的 Git 自动发布前置条件，依次检查系统级 `safe.directory`、仓库 `core.sshCommand`、`git ls-remote origin` 与 `git push --dry-run origin HEAD:main`
- 使用方法：一般不手动双击运行，而是通过一次性 `SYSTEM` 计划任务调用，并将结果写入 `.runtime/system_git_probe/*.json`
- 备注：这个脚本只做 Git / SSH 链路探测，不会修改业务数据，也不会执行真实 `git push`

## 跨年归档校验

- 默认业务日为运行日的前一天。2027 年 1 月 1 日更新 2026 年 12 月 31 日，1 月 2 日才更新 2027 年 1 月 1 日。此时 ICE 来店上期为 2026 年 12 月，同期为 2026 年 1 月。
- 来店日环比按上月同日比较。月末累计对比完整上月，例如 2 月 28 日的日环比取 1 月 28 日，累计环比取 1 月 1—31 日。
- 全车系月目标在附魔工作台的“手动兜底更新”中按年月维护，NEV 日目标取线索工作簿“目标竖版”的日期、车型和合计列。新月份尚无目标时实绩照常更新，目标和对应达成率显示为 `-`。
- 工作台调用 scripts/serve_dashboard.py 归档 12 月末日报时，若源文件于次年 1 月 1 日更新，则打开 1 月面板。重复归档保留新月实绩，已有数据与索引冲突时停止写入空白面板。
- 新月待更新面板清空上月摘要，索引按年月降序记录最新月份。部署时重建 12 月不会回退已经开启的 1 月索引，首份 1 月日报会替换占位数据。
- scripts/build_dashboard.py 对尚未配置年度调休表的未来年份标注固定公历节假日和普通周末。其余放假、调休安排仍需以年度日历为准。
- 本地回归使用 `python -B -X utf8 -m unittest discover -s tests`。
