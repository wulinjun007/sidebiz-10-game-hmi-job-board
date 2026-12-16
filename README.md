# 方向 10｜游戏 / HMI 设计岗位日更表

在线：https://wulinjun007.github.io/sidebiz-10-game-hmi-job-board/

- 只收企业官方公开招聘板（Greenhouse Job Board API）的设计岗：38 条真实岗位，6 家公司，抓取于 2026-12-17 04:53（上海时间）。另有 8 条明确标注的示例数据。
- 筛选器：方向、地区、资深度、更新时间、来源可信度；最后核验时间、过期标记；导出 CSV 与每日简报草稿。
- 原始快照只保存在本机，仓库里只有 samples/raw-manifest.json（来源、抓取时间、条数、sha256）。
- 试跑：trials/t1–t4（Datasette、Scrapy、Protego、RapidFuzz）。生成：python3 _gen_site.py。
- 合规：遵守 robots；不抓聚合平台和社交平台；不展示任何个人联系方式；内推信息脱敏；不承诺内推。
