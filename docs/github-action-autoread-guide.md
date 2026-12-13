# GitHub Action 自动阅读配置指南

## 📋 概述

使用 GitHub Action 可以让你的微信读书自动阅读程序在云端自动运行，无需本地电脑24小时开机。本指南将详细介绍如何配置和使用 GitHub Action 进行自动阅读。

## 🚀 快速开始

### 步骤 1: Fork 项目

1. 访问 [WeRead Bot 项目主页](https://github.com/funnyzak/weread-bot)
2. 点击右上角的 **Fork** 按钮
3. 选择你的 GitHub 账户，完成 Fork

### 步骤 2: 配置 Secrets

Fork 完成后，需要在你的仓库中配置必要的环境变量：

1. 进入你 Fork 的仓库
2. 点击 **Settings** 选项卡
3. 在左侧菜单中选择 **Secrets and variables** → **Actions**
4. 点击 **New repository secret** 添加以下配置：

#### 必需配置

| Secret 名称 | 说明 | 获取方法 |
|------------|------|----------|
| `WEREAD_CURL_STRING` | 微信读书的 cURL 请求字符串 | 参考主文档的"获取 cURL 字符串"章节 |

#### 多用户

- 将多个 cURL 片段写入同一个 `WEREAD_CURL_STRING`，**片段之间至少插入两个空行**，程序会自动拆分为多个用户。
- 通过 `MAX_CONCURRENT_USERS` 控制并发执行账号数量，默认 1 表示顺序执行，建议从 1 开始再逐步提高。
- 单个片段只绑定一个账号的 cURL，确保不同用户分段清晰，避免粘连。

示例（Secret 内容，注意两空行分隔）：

```
curl 'https://weread.qq.com/web/book/read' -H 'cookie: wr_skey=user1; ...' --data-raw '{...}'


curl 'https://weread.qq.com/web/book/read' -H 'cookie: wr_skey=user2; ...' --data-raw '{...}'
```

#### 可选运行配置

| Secret 名称 | 说明 | 默认值 |
|------------|------|------|
| `TARGET_DURATION` | 默认阅读时长，格式如 `5-10`；用于定时触发或手动触发留空时的默认值 | 45-60 |
| `MAX_CONCURRENT_USERS` | 多用户并发数量（>=1） | 1 |
| `MAX_CONSECUTIVE_FAILURES` | 单个用户连续阅读失败上限，达到后结束该会话 | 5 |
| `HACK_COOKIE_REFRESH_QL` | Cookie 刷新首选 `ql` 值，失败时自动尝试其他兼容形式 | false |
| `NOTIFICATION_ONLY_ON_FAILURE` | 仅失败通知开关（true/false），覆盖 workflow 运行参数 | false |
| `HISTORY_ENABLED` | 是否启用执行历史持久化 | true |
| `HISTORY_FILE` | 执行历史输出路径 | logs/run-history.json |
| `HISTORY_MAX_ENTRIES` | 最近执行记录保留条数 | 50 |
| `HISTORY_PERSIST_RUNTIME_ERROR` | 运行时异常是否写入失败历史 | true |

#### 可选通知配置

根据你使用的通知方式，添加相应的 Secret：

**PushPlus 推送加**
| Secret 名称 | 说明 |
|------------|------|
| `PUSHPLUS_TOKEN` | PushPlus 的推送令牌 |

**Telegram 通知**
| Secret 名称 | 说明 |
|------------|------|
| `TELEGRAM_BOT_TOKEN` | Telegram Bot Token |
| `TELEGRAM_CHAT_ID` | Telegram Chat ID |

**WxPusher 通知**
| Secret 名称 | 说明 |
|------------|------|
| `WXPUSHER_SPT` | WxPusher 的 SPT |

**Bark 通知**
| Secret 名称 | 说明 |
|------------|------|
| `BARK_SERVER` | Bark 服务器地址 |
| `BARK_DEVICE_KEY` | Bark 设备密钥 |
| `BARK_SOUND` | Bark 推送声音（可选） |

**Ntfy 通知**
| Secret 名称 | 说明 |
|------------|------|
| `NTFY_SERVER` | Ntfy 服务器地址 |
| `NTFY_TOPIC` | Ntfy 主题 |
| `NTFY_TOKEN` | Ntfy 访问令牌（可选） |

**Apprise 通用通知**
| Secret 名称 | 说明 |
|------------|------|
| `APPRISE_URL` | Apprise 通知 URL |

> **获取方式**：支持 Discord、Slack、Email 等数十种服务，详见 [Apprise 文档](https://github.com/caronc/apprise)

**飞书通知**
| Secret 名称 | 说明 |
|------------|------|
| `FEISHU_WEBHOOK_URL` | 飞书机器人 Webhook URL |
| `FEISHU_MSG_TYPE` | 消息类型：text/rich_text（可选） |

> **获取方式**：
> 1. 在飞书桌面版群聊中添加机器人
> 2. 选择"自定义机器人"
> 3. 获取 Webhook URL
> 4. 示例：`https://open.feishu.cn/open-apis/bot/v2/hook/your_webhook_token`

**企业微信通知**
| Secret 名称 | 说明 |
|------------|------|
| `WEWORK_WEBHOOK_URL` | 企业微信机器人 Webhook URL |
| `WEWORK_MSG_TYPE` | 消息类型：text/markdown/news（可选） |

> **获取方式**：
> 1. 在企业微信群聊中添加机器人
> 2. 选择"自定义机器人"
> 3. 获取 Webhook URL
> 4. 示例：`https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=your_webhook_key`

**钉钉通知**
| Secret 名称 | 说明 |
|------------|------|
| `DINGTALK_WEBHOOK_URL` | 钉钉机器人 Webhook URL |
| `DINGTALK_MSG_TYPE` | 消息类型：text/markdown/link（可选） |

> **获取方式**：
> 1. 在钉钉群聊中添加机器人
> 2. 选择"自定义机器人"
> 3. 获取 Webhook URL
> 4. 示例：`https://oapi.dingtalk.com/robot/send?access_token=your_access_token`

**GOTify 通知**
| Secret 名称 | 说明 |
|------------|------|
| `GOTIFY_SERVER` | GOTify 服务器地址 |
| `GOTIFY_TOKEN` | GOTify 访问令牌 |
| `GOTIFY_PRIORITY` | 消息优先级（可选，默认 5） |
| `GOTIFY_TITLE` | 消息标题（可选） |

> **获取方式**：
> 1. 访问你的 GOTify 服务器，登录后进入“应用”页面，创建新应用以获取访问令牌（Token）。
> 2. GOTify 服务器地址通常为你的部署地址，如 `https://gotify.example.com`。
> 3. 优先级和标题可根据需要自定义，留空则使用默认值。


**代理配置（可选）**
| Secret 名称 | 说明 |
|------------|------|
| `HTTP_PROXY` | HTTP 代理地址 |
| `HTTPS_PROXY` | HTTPS 代理地址 |

**Hack 配置（可选）**
| Secret 名称 | 说明 | 默认值 |
|------------|------|--------|
| `HACK_COOKIE_REFRESH_QL` | Cookie 刷新时首选的 `ql` 值 | `false` |

> **Hack 配置说明：**
> - `HACK_COOKIE_REFRESH_QL`: 控制 Cookie 刷新请求首选的 `ql` 参数值，作为全局默认值
>   - `false` (默认): 优先使用 `"ql": false`
>   - `true`: 优先使用 `"ql": true`
> - 首选形式失败时，程序会自动尝试相反值和省略 `ql`
> - 三种形式均失败时，需要重新获取登录 cURL
> - GitHub Actions Secrets 只能设置全局默认值；如果多用户需要不同取值，请改用配置文件中的 `curl_config.users[].cookie_refresh_ql`

### 步骤 3: 启用 GitHub Actions

1. 在你的仓库中点击 **Actions** 选项卡
2. 如果看到"Actions are disabled"提示，点击 **I understand my workflows, go ahead and enable them**
3. 找到 **Auto Reading Bot** workflow

### 步骤 4: 运行 Action

#### 手动触发

1. 在 **Actions** 页面，选择 **Auto Reading Bot** workflow
2. 点击 **Run workflow** 按钮
3. 配置运行参数：
   - **阅读时长**: 格式为 `60-90`，表示随机 60-90 分钟；留空时优先使用仓库 Secret `TARGET_DURATION`，否则默认 `45-60`
   - **阅读模式**: 选择阅读策略
   - **启用通知**: 是否发送完成通知
   - **启用执行历史**: 是否在运行后保存最近执行记录
   - **历史保留条数**: 最近执行记录最多保留多少条

#### 每天定时触发

**Auto Reading Bot** 每天北京时间 06:07 计划启动。**Daily Reading Backup** 在 11:37 补查。两个时间都由 GitHub 调度，可能延迟。另有独立的电脑端入口：仓库所有者可以向专用分支 `codex/reading-clock` 推送与默认分支相同的代码快照，提交标题为 `Daily reading request YYYY-MM-DD`（北京时间当天日期）。这会触发补查，不修改默认分支。电脑端计划任务需另行部署，fork 仓库不会自动安装。

各入口串行执行。检查以北京时间当天开始的 **Run WeRead Bot** 步骤为准，已启动则跳过重复请求。未开始阅读的环境准备失败可由后续入口补跑。阅读步骤本身失败后，为避免重复累计，先核对日志，修复问题后再手动重试。自动请求在 06:07 之前或电脑请求日期过期时跳过。

## ⚙️ 配置参数说明

### 阅读模式

| 模式 | 说明 |
|------|------|
| `smart_random` | 智能随机模式，优先继续当前书籍和章节 |
| `sequential` | 顺序阅读模式，按书籍顺序阅读 |
| `pure_random` | 纯随机模式，完全随机选择书籍和章节 |

### 运行参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `target_duration` | 留空 | 手动触发时可直接填写；留空则优先使用 Secret `TARGET_DURATION`，否则回退到 `45-60` |
| `reading_mode` | `smart_random` | 阅读模式 |
| `notify_enabled` | `true` | 是否启用通知 |
| `notify_only_on_failure` | `false` | 仅失败时发送通知 |
| `history_enabled` | `true` | 是否启用执行历史持久化 |
| `history_max_entries` | `50` | 执行历史最多保留多少条 |

手动运行时填写的时长只对当次生效。定时运行使用仓库 Secret `TARGET_DURATION`，未设置时默认阅读 45–60 分钟。

同时，你也可以直接在界面勾选以上两个通知开关：`notify_enabled` 控制是否生成阅读成功摘要，`notify_only_on_failure` 则对应 `config.yaml` 中的 `notification.only_on_failure`，会自动关闭 `session_success` 和 `multi_user_summary` 两类成功事件，仅保留失败/异常通知。

如果希望默认采用“仅失败通知”策略（无需每次触发都勾选），可以设置仓库 Secret `NOTIFICATION_ONLY_ON_FAILURE=true`。该 Secret 会通过环境变量覆盖运行参数，在 workflow 中自动传递给 `NOTIFICATION_ONLY_ON_FAILURE`。

执行历史同样支持“仓库 Secret 默认值 + 手动触发临时覆盖”的组合方式。默认情况下，workflow 会把 `logs/run-history.json` 与 `logs/weread.log` 一起上传为 artifact；如果你通过 Secret 自定义了 `HISTORY_FILE`，建议同步调整 workflow 中的 artifact 路径。

## 🎯 高级配置

### 自定义配置文件

如需更详细的配置，可以修改 workflow 文件中的 config.yaml 内容：

```yaml
human_simulation:
  enabled: true
  reading_speed_variation: true
  break_probability: 0.15        # 休息概率
  break_duration: "30-180"       # 休息时长范围
  rotate_user_agent: false       # 是否轮换 User-Agent

network:
  timeout: 30                    # 请求超时时间
  retry_times: 3                 # 重试次数
  retry_delay: "5-15"           # 重试延迟范围
  rate_limit: 10                # 速率限制（请求/秒）

history:
  enabled: true                  # 是否记录最近执行历史
  file: "logs/run-history.json"  # 历史文件路径
  max_entries: 50                # 最多保留最近 50 条
  persist_runtime_error: true    # 运行时异常也落失败记录
```

## 📊 运行监控

### 查看定时任务是否触发

在 **Actions → 阅读任务状态** 中选择 **Run workflow**，查看主计划、云端补查、电脑请求和手动运行。重点看“阅读步骤”一栏：`success` 表示程序成功退出；“未执行阅读步骤”可能是当天已读而跳过，也可能是仍在准备或准备失败。点开运行链接查看摘要和具体步骤。

单独判断 06:07 的主计划是否恢复时，在 **Auto Reading Bot** 下筛选 `event:schedule`。补查成功只代表备用入口可用。主计划停用、48 小时未触发或最近一次主计划失败时，摘要会告警。

这项检查只读取 GitHub Actions 的运行记录。阅读账号的登录凭据仅供阅读任务使用。修改程序或测试的拉取请求由 CI 运行测试。

### 查看运行日志与历史

1. 在 **Actions** 页面选择具体的运行记录
2. 点击 **auto-reading** job
3. 展开 **Run WeRead Bot** 步骤查看详细日志
4. 在页面底部 **Artifacts** 区域下载 `weread-runtime-<run_id>`，查看 `logs/weread.log` 和 `logs/run-history.json`

### 运行状态

- ✅ **成功**: 阅读任务正常完成
- ❌ **失败**: 检查错误日志，通常是配置问题
- ⏸️ **取消**: 手动取消或超时（2小时）

程序退出码如下：

- `0`：所有用户成功。
- `1`：配置错误、运行失败或部分用户失败。
- `130`：手动取消或系统中断。

scheduled和daemon模式会为每次会话单独写历史。单次失败不会结束常驻进程。

## ❓ 常见问题

### Q: Action 运行失败怎么办？

A: 检查以下几点：
1. `WEREAD_CURL_STRING` 是否正确配置
2. cURL 字符串是否已过期（建议定期更新）
3. 查看运行日志中的具体错误信息

### Q: 如何更新 cURL 字符串？

A: 
1. 重新从微信读书网页版获取 cURL 字符串
2. 在仓库 Settings → Secrets 中更新 `WEREAD_CURL_STRING`

### Q: 可以同时运行多个 Action 吗？

A: 同一仓库的主计划、补查和手动请求共用 `weread-daily` 并发组。同一账号不要在其他仓库或另一台设备上另开自动任务。

### Q: GitHub Actions 有使用限制吗？

A: 是的，GitHub 免费账户每月有 2000 分钟的 Actions 使用时间。本项目单次运行通常消耗 60-120 分钟。

### Q: 如何设置定时运行？

A: 新 fork 先在 Actions 页面启用工作流。需要改时间时，修改 `.github/workflows/auto-reading.yml` 中的 UTC cron 表达式并合入默认分支。只调整阅读时长时，设置仓库 Secret `TARGET_DURATION` 即可，例如 `5-10`。

### Q: GitHub Actions 里的执行历史保存在哪里？

A: 当前 workflow 会在任务结束后上传 artifact，默认包含 `logs/weread.log` 和 `logs/run-history.json`。进入单次运行详情页后，在底部 **Artifacts** 区域下载即可。

### Q: 遇到 Cookie 刷新失败怎么办？

A: 程序会按首选值、相反值和省略 `ql` 的顺序自动尝试。三种形式均失败时：
1. 检查网络连接和 Action 日志中的认证错误
2. 重新登录微信读书并获取最新 cURL
3. 更新 `WEREAD_CURL_STRING` 后重新运行 Action

### Q: 如何判断是否需要调整 Hack 配置？

A: 查看运行日志中的错误信息：
- 搜索关键词：`cookie`、`refresh`、`ql`、`认证`
- 日志会显示每次尝试采用的 `ql` 形式
- 三种形式均未返回 `wr_skey` 时，优先更新该账号的 cURL
- 如果看到 401/403 认证错误，也可能是此配置问题

## 🔒 安全提示

1. **不要在公开仓库中暴露** cURL 字符串或其他敏感信息
2. **定期更新** cURL 字符串以保持有效性
3. **合理设置**运行频率，避免被检测为异常行为
4. **及时关注**账户状态，如有异常立即停止使用

---

如有问题或建议，欢迎在 [Issues](../../issues) 中反馈。
