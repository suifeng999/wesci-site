# WESCI CMS —— 上线进度与剩余步骤

账号：GitHub `suifeng999`，邮箱 `gcding@qq.com`。
OAuth App Client ID：`Ov23liHTVFDcLk5qEhXg`。
登录服务地址：`https://wesci-cms-auth.zding-f91.workers.dev`。

> Client Secret 已收到，但**不在仓库里**，已写进 Cloudflare Worker（源码不对外公开）。
> 邮箱 MX 记录全程不动。全部在免费额度内，无新增现金成本。

---

## 已完成（不用再做）

1. ✅ GitHub 仓库 `wesci-site` 已建，代码已推送（68 个文件，20 页内容、CMS 后台、登录服务代码齐全）。
2. ✅ CMS 后台 `admin/` 已配置好，Client ID 和登录服务地址都已回填并推送到 GitHub。
3. ✅ 登录服务（OAuth Worker）已部署在 Cloudflare，地址：
   `https://wesci-cms-auth.zding-f91.workers.dev`

---

## 待办第 1 件：改 GitHub 回调地址（约 1 分钟）

这一步让 GitHub 允许登录服务把登录结果传回来。

1. 打开 https://github.com/settings/developers → **OAuth Apps** → 点 **WESCI CMS**。
2. 找到 **Authorization callback URL** 这一栏，把里面的内容**删掉**，改成：

```
https://wesci-cms-auth.zding-f91.workers.dev/callback
```

3. **Homepage URL** 保持 `https://www.wesci.world` 不变。
4. 点 **Update application** 保存。

---

## 待办第 2 件：把网站接到新仓库（约 5 分钟）

这一步让"后台改内容 → 自动上线"生效。现在网站还是直接上传的静态文件，
接上仓库后，后台每次发布会自动重建网站。

1. 登录 Cloudflare → **Workers & Pages** → 找到现在这个网站项目（`wesci` 或类似名字）→ 进 **Settings**。
2. 左侧点 **Builds** → 找到 **Connect to Git** / **Git** 区域 → 点 **Connect**。
3. 选 **GitHub**，授权 Cloudflare 访问 `suifeng999/wesci-site` 仓库。
4. 构建设置填：
   - **Framework preset**：None
   - **Build command**：`python build_site.py`
   - **Build output directory**：`/`
   - **Root directory**：`/`
5. 保存并触发一次部署。自定义域名仍用 `www.wesci.world`（与一期相同，不要改 DNS）。
6. 等部署完成（1–2 分钟），打开 https://www.wesci.world 确认页面正常。

> 如果构建报 "python: command not found"，把 Build command 改成 `python3 build_site.py`。
> 生成器只用 Python 标准库，不用装任何依赖。

---

## 最后验收

1. 打开 https://www.wesci.world/admin/ —— 应出现 **Login with GitHub**。
2. 用 `suifeng999` 登录并授权。
3. 任选一页改一处文字 → **Publish** → 等 1–2 分钟 → 刷新主页，改动应出现。
4. 每次编辑在 GitHub 仓库 **Commits** 里都有记录，可一键回滚。

---

## 注意事项

- **谁能编辑**：当前任何被你添加为仓库 collaborator 的 GitHub 账号都能登录 CMS。
  按需在仓库 Settings → Collaborators 增删。
- **密钥安全**：Client Secret 只在 Cloudflare Worker 里，若怀疑泄露，
  去 GitHub OAuth App 页面 Revoke 并重新生成一对 ID/Secret。
