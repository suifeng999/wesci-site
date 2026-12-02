# WESCI CMS — 上线操作清单

账号信息（已记录）：GitHub 用户名 `suifeng999`，邮箱 `gcding@qq.com`。
OAuth App 已创建：Client ID `Ov23liHTVFDcLk5qEhXg`（已回填到配置）。

> Client Secret 已收到，**但故意不写进仓库**——仓库是公开的，任何人都能读到。
> 它只在你部署 Worker 时，通过一条命令注入到 Cloudflare 的加密变量里。见第 4 步。

整个上线共 5 步。第 1–2 步在 GitHub 网页，第 3 步在你电脑终端，第 4–5 步在 Cloudflare。

---

## 第 1 步：创建空仓库（约 2 分钟）

1. 打开 https://github.com/new ，确认已用 `suifeng999` 登录。
2. **Repository name** 填：`wesci-site`
3. 选 **Public**（公开）。内容公开没有安全问题——谁能编辑靠 GitHub 登录控制，
   不靠仓库是否私密；Cloudflare 免费方案读取公开仓库也更省事。
4. **不要**勾选 “Add a README file”、`.gitignore` 或 license，保持空仓库。
   （这些文件我已准备好，避免合并冲突。）
5. 点 **Create repository**。
6. 确认浏览器地址为 `https://github.com/suifeng999/wesci-site`。

---

## 第 2 步：确认 OAuth App 的回调地址占位（约 1 分钟）

你已创建 OAuth App 并拿到 Client ID / Secret。现在回到该 App 页面
（https://github.com/settings/developers → OAuth Apps → WESCI CMS）：

1. **Authorization callback URL** 这一栏当前应该填的是占位值
   `https://www.wesci.world/admin/`。先保持不动，等第 4 步部署 Worker 拿到确切
   域名后再回来改成正式值。GitHub 允许随时改，不会锁死。
2. **Homepage URL** 应为 `https://www.wesci.world`。

---

## 第 3 步：推送代码到仓库（一条命令）

我给你的文件夹 `wesci-site` 已经初始化好 Git 并完成首次提交（57 个文件，含
20 页内容、CMS 后台、OAuth Worker、构建脚本）。推送只需三步：

```bash
cd "<解压后的 wesci-site 文件夹路径>"
git remote add origin https://github.com/suifeng999/wesci-site.git
git push -u origin main
```

推送成功后刷新 GitHub 仓库页面，应能看到 `content/`、`admin/`、`oauth-worker/`、
`build_site.py` 等文件。

> 如果你更喜欢用网页上传：打开仓库 → “uploading an existing files”，把文件夹
> 整个拖进去。但 Cloudflare 不支持多子文件夹分批拖拽，容易漏文件，因此推荐上面的命令。
> 你的电脑已装 Git 2.55，可以直接用。

---

## 第 4 步：部署 OAuth Worker 并注入 Secret（约 8 分钟）

这一步让 CMS 能“用 GitHub 账号登录”。密钥只存在 Cloudflare 的加密变量里，不进仓库。

### 4a. 用脚本部署（推荐，命令都已写好）

我用官方 `wrangler` 工具准备了部署脚本。在你电脑终端执行：

```bash
cd "<解压后的 wesci-site 文件夹路径>\oauth-worker"
npx wrangler login                       # 首次会打开浏览器让你授权 Cloudflare
npx wrangler deploy                      # 部署 Worker，记下输出里的 URL
```

部署成功后会显示类似：
`https://wesci-cms-auth.<你的标识>.workers.dev`
——**把这整条 URL 复制下来**，第 4b 和最后回填要用。

### 4b. 注入两个密钥（在 oauth-worker 目录继续执行）

把下面的 `<你的 Client Secret>` 换成实际值（就是你在 GitHub 生成、发给我的那串）：
注意命令里**不要**有额外空格或引号。

```bash
npx wrangler secret put GITHUB_CLIENT_ID
```
提示粘贴时输入：`Ov23liHTVFDcLk5qEhXg`

```bash
npx wrangler secret put GITHUB_CLIENT_SECRET
```
提示粘贴时输入你的 Client Secret（那串 40 位十六进制字符）。

> 这两条命令把密钥存进 Cloudflare 加密变量，终端不回显、也不写入任何文件。
> 如果你不想自己贴密钥，我也可以给你一段已填好的命令——但那样会 interim 出现在
> 对话记录里，所以更推荐你自己贴。

### 4c. 把正式回调地址填回 GitHub

回到 GitHub 的 WESCI CMS OAuth App 页面，把 **Authorization callback URL** 改成：

```
https://wesci-cms-auth.<你的标识>.workers.dev/callback
```

（用第 4a 记下的 URL，末尾加 `/callback`），点 **Update application** 保存。

### 4d. 回填 auth_endpoint（告诉我，或你自己改）

把第 4a 记下的 Worker URL 发给我，我把 `admin/config.yml` 里的
`<WORKER_SUBDOMAIN>` 换成真实子域并重新提交。或者你自己改：把这一行

```yaml
auth_endpoint: https://wesci-cms-auth.<WORKER_SUBDOMAIN>.workers.dev
```

改成例如 `auth_endpoint: https://wesci-cms-auth.abc123.workers.dev`，然后
`git add admin/config.yml && git commit -m "set auth endpoint" && git push`。
Pages 会自动重建。

---

## 第 5 步：连接 Cloudflare Pages 并验收

### 5a. 连接仓库

1. Cloudflare → **Workers & Pages** → **Create** → **Pages** → **Connect to Git** → 选 GitHub。
2. 授权 Cloudflare 访问 `wesci-site` 仓库。
3. 构建设置：
   - **Framework preset**：None
   - **Build command**：`python build_site.py`
   - **Build output directory**：`/`
   - **Root directory**：`/`
4. 保存并部署。自定义域名仍用 `www.wesci.world`（与一期相同）。

> Cloudflare Pages 的构建环境默认带 Python 3；生成器只用标准库，无需装依赖。
> 如果构建报“python 未找到”，把 Build command 改成 `python3 build_site.py` 即可。

### 5b. 验收

1. 打开 https://www.wesci.world/admin/ —— 应出现 “Login with GitHub”。
2. 用 `suifeng999` 登录并授权。
3. 任选一页改一处文字 → Publish → 等 1–2 分钟 → 刷新主页，改动应出现。
4. 每次编辑在 GitHub 仓库 **Commits** 里都有记录，可一键回滚。

---

## 注意事项

- **邮箱 MX 记录不要动**：`mx1.chengmail.cn` / `mx2.chengmail.cn` 是硬性约束，
  以上操作都不涉及 DNS 邮箱记录。
- **谁能编辑**：当前配置下，任何被你添加为仓库 collaborator 的 GitHub 账号都能登录 CMS。
  是否开放给各部门，是架构文档里的待确认事项，按需在仓库 Settings → Collaborators 增删。
- **费用**：GitHub Public 仓库、Cloudflare Pages、Workers 全在免费额度内，本阶段无新增现金成本。
- **密钥安全**：Client Secret 只在 Cloudflare Worker 里使用，永远不要提交到仓库或发在公开渠道。
