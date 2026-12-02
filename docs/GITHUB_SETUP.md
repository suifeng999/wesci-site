# WESCI CMS — GitHub setup checklist

账号信息（已记录）：GitHub 用户名 `suifeng999`，邮箱 `gcding@qq.com`。

下面共 5 步。第 1–3 步在你的 GitHub 网页操作；第 4 步需要把两个值发给我，
由我回填到代码里；第 5 步在 Cloudflare 操作。每步都写明了点哪里。

---

## 第 1 步：创建内容仓库（约 2 分钟）

1. 打开 https://github.com/new ，确保已用 `suifeng999` 登录。
2. **Repository name** 填：`wesci-site`
3. **Description**（可选）填：`WESCI official website content`
4. 选 **Public**（公开）。内容仓库公开没有安全问题，且 Cloudflare 免费方案读取更省事；
   管理员身份靠 GitHub 登录控制，不是靠仓库私密性。
5. **不要**勾选 “Add a README file”、`.gitignore` 或 license —— 保持空仓库。
   （这些文件我已经在本地准备好了，避免合并冲突。）
6. 点 **Create repository**。
7. 创建后停在这个页面，页面上有一串形如
   `git remote add origin https://github.com/suifeng999/wesci-site.git` 的地址，
   确认用户名和仓库名就是上面填的。

> 结果确认：浏览器地址栏应为 `https://github.com/suifeng999/wesci-site`。

---

## 第 2 步：创建 OAuth App（约 3 分钟）

这一步让 CMS 能“用 GitHub 账号登录”。

1. 打开 https://github.com/settings/developers
2. 左侧点 **OAuth Apps**，再点 **New OAuth App**。
3. 按下面填写：

   | 字段 | 填写内容 |
   |---|---|
   | Application name | `WESCI CMS` |
   | Homepage URL | `https://www.wesci.world` |
   | Authorization callback URL | 见下方说明 |

4. **Authorization callback URL** 这个字段要填 OAuth 代理的地址，格式是：

   ```
   https://wesci-cms-auth.<你的workers子域>.workers.dev/callback
   ```

   这个地址现在还不能确定——它取决于第 5 步部署 Worker 时 Cloudflare 分配的子域名。
   **处理办法**：这一步先随便填 `https://www.wesci.world/admin/` 占位，
   等第 5 步 Worker 部署拿到确切地址后，回到这个 OAuth App 页面把它改成正确值并保存。
   GitHub 允许随时修改这个字段，不会锁死。

5. 点 **Register application**。
6. 进入应用页面后，会看到 **Client ID**（一串字母数字）。
   **把这串 Client ID 复制发给我。**
7. 同一页面点 **Generate a new client secret**，生成后把 **Client Secret** 也复制发给我。

   > 说明：Client Secret 只在你我之间传递，用于配置 Cloudflare Worker（服务端），
   > 不会写进公开网站代码，也不会出现在仓库里。如果你更愿意自己保管，
   > 我在第 5 步会给出填 secret 的具体命令，你可以自己执行。

---

## 第 3 步：把代码推送到仓库（我可以给你一键命令）

我会在本地生成一个可直接推送的文件夹 `wesci-site`（已包含 20 页内容、CMS 后台、配置）。
推送方式二选一：

- **方式 A（推荐）**：我给你一条命令，你在电脑上打开“终端 / PowerShell”，
  粘贴回车即可。需要安装 Git（你已经装了 Git 2.55）。
- **方式 B**：你在 GitHub 网页用 “uploading an existing files” 把整个文件夹拖进去。
  但这种方式不支持子文件夹批量拖拽，容易出错，因此推荐方式 A。

具体命令我会在你把第 2 步的两个值发来后，连同最终配置一起给你。

---

## 第 4 步：把两个值发给我

请把下面两项发给我：

```
Client ID:     (第 2 步复制的)
Client Secret: (第 2 步生成的)
[可选] 你的 Cloudflare 账号邮箱 —— 仅当你希望我指导 Worker 部署时才需要
```

我收到后会：
- 把 Client ID 回填到 `admin/config.yml`；
- 把 Client Secret 配置进 OAuth Worker（不写入仓库）；
- 生成最终可推送的仓库，并给你第 3 步的一键命令。

---

## 第 5 步：部署 OAuth Worker 并连接 Cloudflare Pages

拿到我给的最终仓库后：

### 5a. 部署 OAuth Worker

1. 在 https://dash.cloudflare.com 打开 **Workers & Pages** → **Create** → **Worker** → **Start from Hello World**。
2. 名称填：`wesci-cms-auth`，点 **Deploy**。
3. 部署后在 Worker 详情页 → **Settings** → **Triggers** 里找到 `*.workers.dev` 地址，
   记下完整子域名，形如 `wesci-cms-auth.<你的标识>.workers.dev`。
4. 回到第 2 步的 GitHub OAuth App，把 **Authorization callback URL** 改成：

   ```
   https://wesci-cms-auth.<你的标识>.workers.dev/callback
   ```

   保存。
5. 在 Worker 详情页 → **Settings** → **Variables** 里添加两个 Secret：
   - `GITHUB_CLIENT_ID` = 你的 Client ID
   - `GITHUB_CLIENT_SECRET` = 你的 Client Secret
6. 把 Worker 代码（`oauth-worker/index.js`）替换进 Worker 的在线编辑器并部署。
7. 把确切的 Worker 地址发给我，我把 `admin/config.yml` 里的 `auth_endpoint`
   占位符改成真实地址（或你自己改：把 `<WORKER_SUBDOMAIN>` 换成你的子域）。

### 5b. 连接 Pages 仓库

1. Cloudflare → **Workers & Pages** → **Create** → **Pages** → **Connect to Git** → 选 GitHub。
2. 授权 Cloudflare 访问 `wesci-site` 仓库。
3. 构建设置：
   - **Framework preset**：None
   - **Build command**：`python build_site.py`
   - **Build output directory**：`/`
   - **Root directory**：`/`
4. 保存并部署。自定义域名仍用 `www.wesci.world`。

### 5c. 验收

1. 打开 https://www.wesci.world/admin/ —— 应出现 “Login with GitHub”。
2. 用 `suifeng999` 登录并授权。
3. 随便改一处文字 → Publish → 等 1–2 分钟 → 刷新主页，改动应出现。
4. 出问题可在 GitHub 仓库的 **Commits** 里看到每次编辑记录，可一键回滚。

---

## 注意事项

- **邮箱 MX 记录不要动**：`mx1.chengmail.cn` / `mx2.chengmail.cn` 是硬性约束，
  以上所有操作都不涉及 DNS 邮箱记录。
- **管理员账号**：谁来编辑内容由你决定。当前配置下，任何被你添加为仓库
  collaborator 的 GitHub 账号都能登录 CMS。秘书处之外是否开放给各部门，
  是架构文档里列出的待确认事项之一，按需在仓库 Settings → Collaborators 里增删。
- **费用**：GitHub Public 仓库、Cloudflare Pages、Workers 免费额度均足够，
  这一阶段无新增现金成本。
