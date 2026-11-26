# 静态页面

一个基于 MkDocs Material 的静态文档站。平时只需维护 `docs/` 中的 Markdown 和图片，不用配置路由、导航或合集目录。推送到 GitHub 的 `main` 分支后，GitHub Actions 会自动构建并部署。

```text
docs/
├── blog/                     # 博客文章
├── monaka/                   # Monaka 相关内容
└── assets/                   # 图片、样式、脚本及本地渲染库
scripts/generate_indexes.py   # 构建时生成导航和合集首页
overrides/main.html           # 在需要的页面加载本地 Mermaid
mkdocs.yml                    # 站点配置和主题
requirements.txt              # Python 依赖
.github/workflows/deploy.yml   # Pages 构建与发布
```

## 本地预览

推荐 Python 3.12。在仓库根目录运行：

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
mkdocs serve
```

打开终端显示的网址（默认 `http://127.0.0.1:8000/`）。`mkdocs build --strict` 将网站构建到 `site/`，链接校验出现警告时会失败。不提交 `site/`。

## 维护内容

| 操作 | 做法 |
| --- | --- |
| 新建合集、子合集 | 在 `docs/` 或已有合集中创建文件夹，放入至少一篇 Markdown，或创建 `index.md`。空目录和只有静态资源的目录不生成合集。 |
| 新增文章 | 创建一个 `.md` 文件。导航标题优先取 YAML 首部的 `title`，再取第一个一级标题，最后使用文件名。 |
| 修改合集介绍 | 新建或编辑合集下的 `index.md`；构建只在输出中追加当前合集直属的子合集和文章。没有 `index.md` 时自动生成，网站首页也是如此。不要把 `README.md` 用作普通文章名：MkDocs 将它视为备用首页。 |
| 调整顺序 | 同级合集、文章分别按原始名称排序，合集在前；用 `01-`、`02-` 等补零前缀可控制顺序。前缀仍是文件路径的一部分，可以用一级标题或 `title` 设置显示名称。 |
| 嵌套列表 | 子列表每深入一层缩进 4 个空格；如果编辑器保存时把缩进改成 2 个空格，MkDocs 会把子列表渲染成同级条目。 |
| 链接和图片 | 使用相对于当前 `.md` 的源文件路径，例如 `[博客](../blog/index.md)`，或用 `![图片说明](../assets/images/photo.png)` 引用自己添加的图片。名称中的空格、`#`、`%`、`?` 分别写成 `%20`、`%23`、`%25`、`%3F`。不写以 `/` 开头的站内链接。 |

合集首页链接用 `目录/index.md`，即使该首页在构建时才生成。文章用 `.html` 输出，因此 `笔记.md` 和 `笔记/` 可以同名；不同合集中的同名文章互不影响。移动或删除文件后，合集列表会自动更新，但仍需更新其他文章中手写的链接。

## 首次部署到 GitHub Pages

1. 创建或选择一个启用了 GitHub Pages 的 GitHub 仓库。在 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**。如果空仓库暂不能选择，推送后再设置。
2. 将项目提交并推送到 `main`。如果尚未配置远程，先运行 `git remote add origin <仓库地址>`，再运行 `git push -u origin main`。
3. 在 **Actions → 部署知识库** 查看结果。若首次推送早于 Pages 来源设置，选择 `main` 后点击 **Run workflow**。成功后从 Pages 设置或部署结果打开站点。

工作流从 Pages 读取站点地址，因此项目站的 `/仓库名/` 和自定义域名均不需要写进配置。工作流会先严格构建并检查首页和搜索索引，再上传部署；不使用 `gh-pages` 分支。

## 站点设置与排查

- **网站名称和主题：** 修改 `mkdocs.yml` 中的 `site_name` 和 `theme.palette`；若要显示 GitHub 仓库入口，可添加 `repo_url`。浅色默认，可在顶部切换深色。
- **自定义域名：** 到 **Settings → Pages → Custom domain** 填写域名，按 GitHub 的指引验证并设置 DNS，生效后勾选 **Enforce HTTPS**；可手动重新运行部署，以更新站点 canonical URL。
- **部署失败或访问 404：** 先确认 Pages 来源和 Actions 的 `main` 分支，再检查构建日志；站内链接应指向 `.md` 源路径，路径大小写要一致，不要写成根绝对路径。
- **文章不在导航里：** 确认文件在 `docs/` 下、扩展名为 `.md`，不在 `assets/` 下。若修改了内容但结果未更新，检查最新构建是否成功并刷新页面。
- **公式和流程图：** 用 `$...$` 或 `$$...$$` 写 LaTeX，用 `mermaid` 围栏写流程图。KaTeX 0.19.1 和 Mermaid 11.17.2 的发布文件及许可证已放在 `docs/assets/vendor/`，构建和浏览均不需要字体 CDN 或外部脚本。中文全文搜索由 Material 的搜索插件和 `jieba` 分词提供。
