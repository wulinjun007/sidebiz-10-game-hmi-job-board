# 方向 10｜游戏 / HMI 设计岗位雷达（日更表）

在线：https://wulinjun007.github.io/sidebiz-10-game-hmi-job-board/

## 这是什么
一张只收企业官方公开招聘板的设计岗日更表原型：38 条真实岗位（6 家公司，抓取于 2026-12-17 04:53 上海时间），32 组去重后，14 条 7 天内更新，1 条 HMI 相关；另有 8 条明确标注的示例数据。附带完整研究方法、20 个 GitHub 项目评分、全球渠道与 GitHub Top 50 设计参考。

## 页面与交互
- **视觉系统**：Apple keynote / bento slides 风格 —— 深色沉浸章节 + 浅色数据区交替，系统字体（SF Pro / PingFang SC），8pt 间距，24–32px 圆角卡片，克制的滚动入场与数字滚动动效，支持 `prefers-reduced-motion`。
- **岗位筛选器**：方向、地区、资深度、更新时间、来源可信度、关键词；显示示例数据、同岗多地合并、显示已下架；点击表头排序；导出 CSV、生成每日简报草稿、复制简报。筛选与导出全部在浏览器本地完成。
- **数据可视化**：方向分布条形图、公司分布点阵、新鲜度环形图、GitHub 加权得分堆叠条（可按状态筛选 / 按得分或 Stars 排序）、三分支流程图（正常 / 模型超时 / 人工退回，可逐步播放）、全球地区分布、Top 50 设计参考筛选。
- **全球视野**：全球游戏设计岗位板、游戏界面参考库、海外与国内车企 HMI 官方入口、设计规范与标准、ATS 平台。
- **设计参考**：`samples/design-refs.json` 记录 GitHub Stars 前 50 的设计系统 / 组件库 / 动效 / 图标 / 排版 / 无障碍 / 数据可视化项目（抓取于 2026-12-17），页面标注本站借用的规范。

## 数据与复现
- 原始快照只保存在本机，仓库里只有 `samples/raw-manifest.json`（来源、抓取时间、条数、sha256）。
- 试跑：`trials/t1`–`t4`（Datasette、Scrapy、Protego、RapidFuzz）。
- 生成：`python3 _gen_site.py` → 生成 `index.html`、`report.md`、`samples/jobs-data.js`、`samples/ranked-repos.json`。
- 部署：GitHub Pages 使用 `gh-pages` 分支（与 `main` 同步）。
- 合规：遵守 robots；不抓聚合平台和社交平台；不展示任何个人联系方式；内推信息脱敏；不承诺内推。
