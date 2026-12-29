# Claude Code / Codex CLI / Cursor / Cline / Cherry Studio / Gemini CLI 报错与协议速查表（2026.12）

整理国内开发者在接入大模型 API 与命令行 Coding Agent 时最高频踩的 **6 类报错** 与 **4 种协议混淆**。所有配置示例均来自真实排查记录，不硬编码任何密钥，直接复制即用。

---

## 一、先对准协议：`/v1`、`/baby`、`/baby/v1` 与 `/v1/responses` 别填混

| 客户端 / SDK | 协议格式 | 正确的 Base URL 写法 | 常见填错症状 |
|---|---|---|---|
| **Claude Code** | Anthropic Messages | `https://your-gateway/baby`（**不带** `/v1`） | 末尾多加 `/v1` → 报 `404` / `401` |
| **Codex CLI（新版）** | OpenAI Responses（`wire_api = "responses"`） | `https://your-gateway/baby/v1` | 通道仅支持 Chat Completions → 报 `404` 或流断连 |
| **Cursor / Cline / Roo Code / Cherry Studio** | OpenAI Chat Completions | `https://your-gateway/v1` | 漏填 `/v1` 或把 `/chat/completions` 整段填进 Base URL |
| **Gemini CLI / Antigravity（原版）** | Google 原生 OAuth / `generativelanguage.googleapis.com` | 使用原生 `GEMINI_API_KEY` | 把 OpenAI 兼容 Key 硬填进原版配置 → 协议不通 |

> 完整图文对照见：[Claude Code / Codex / Cursor 接入指南](https://one.tianyuxuezhang.com/guides/claude-code-codex-cursor-api-setup) 与 [Cherry Studio / Cline / Roo Code OpenAI 兼容配置](https://one.tianyuxuezhang.com/guides/cherry-studio-cline-openai-compatible-setup)。

---

## 二、6 类高频报错排查树

| 报错特征 | 大概率根因 | 最快修复动作 | 深入排错文档 |
|---|---|---|---|
| **`401 Unauthorized`** | Key 粘错带空格 / 环境变量没生效 / 走错了分组或通道 | `echo "${OPENAI_API_KEY:0:8}"` 核对前缀与长度；检查是否误用过期旧环境变量 | [API 401/403/429 综合排查](https://one.tianyuxuezhang.com/guides/api-401-403-429-troubleshooting) |
| **`404 Not Found`** | Base URL 少填或多填了 `/v1`，或模型 ID 拼错 | 核对上表客户端协议边界，再用 `GET /v1/models` 核实真实可用模型 ID | [Cursor/Cline/Cherry Base URL 报错矩阵](https://one.tianyuxuezhang.com/guides/cursor-cline-cherry-studio-base-url-errors) |
| **`403 Forbidden` / 地区风控** | 账号或出口 IP 触发风控 / 无该模型分组权限 | 切回干净网络环境，或将高频任务迁至 OpenAI/Anthropic 兼容按量接口 | [Claude API 429/403/529 限流与风控修复](https://one.tianyuxuezhang.com/guides/claude-api-429-rate-limit-region-risk-fix) |
| **`429 RESOURCE_EXHAUSTED` / 冷却** | 官方免费配额耗尽、RPM 超限或 Cursor 快速额度用完 | 原版 CLI 可临时 `export GEMINI_API_KEY=...` 应急；读仓/批处理拆到按量兼容通道并做主备降级 | [Gemini CLI / Antigravity 429 兜底](https://one.tianyuxuezhang.com/guides/gemini-cli-antigravity-api-key-fallback) |
| **`529 Overloaded`** | 上游高峰期算力拥挤 | 开启客户端指数退避重试，并在 SDK 层配置跨模型 Fallback | [OpenAI SDK 多模型 Fallback 模板](https://one.tianyuxuezhang.com/guides/openai-sdk-multi-model-fallback-template) |
| **`stream disconnected` / 卡死** | 长连接空闲超时、本地代理 60s 踢连接或 `git diff` 进分页器 | 配 `stream_idle_timeout_ms = 300000` + 启动注入 `PAGER=cat GIT_PAGER=cat CI=true` + 检查点续跑 | [Codex CLI 长任务超时与断点续跑](https://one.tianyuxuezhang.com/guides/codex-cli-long-task-timeout-resume-config) |

---

## 三、本仓可直接复制的模板文件

- [`examples/codex-config.toml`](examples/codex-config.toml)：防 `stream disconnected` 的 `~/.codex/config.toml` 最小配置模板（Responses 协议 + 300s 空闲超时 + 自动重试）。
- [`examples/openai_multi_model_fallback.py`](examples/openai_multi_model_fallback.py)：标准 OpenAI SDK 主备多模型自动切换脚本（从环境变量读取 `OPENAI_API_KEY` 与 `OPENAI_BASE_URL`，主模型 429/529/超时时自动切备选模型）。

---

## 四、按量省钱思路：把“读仓库”和“写核心代码”拆开

实测中 70% 以上的 Token 消耗集中在读文件、跑测试日志总结、格式化和初筛。更省钱的策略是双层分流：

1. **轻量读仓 / 摘要 / 批量清洗**：走国产高性价比模型或夜间特惠通道（例如 DeepSeek V4、GLM 5.3/5.4、Kimi K3、Gemini Flash 系列）。
2. **复杂架构重构 / 疑难 Debug / 终审**：再切高阶推理模型。

相关实测数据与对比表：

- [AI 月卡会员 vs 按量 API 盈亏计算器（免登录即点即算）](https://one.tianyuxuezhang.com/guides/ai-subscription-vs-api-cost-calculator)
- [多模型 API Token 成本路由与省钱方案](https://one.tianyuxuezhang.com/guides/multi-model-api-token-cost-routing-guide)
- [15 款主力模型近 7 天真实成功率与中位耗时看板](https://one.tianyuxuezhang.com/model/)
- [全部 21 篇 AI 开发与排错专题总索引](https://one.tianyuxuezhang.com/guides/)

---

## 五、常用自检命令（排查前先跑这 3 行）

```bash
# 1. 确认 Key 与 Base URL 已正确注入（脱敏只看前 8 位）
echo "BASE=$OPENAI_BASE_URL KEY=${OPENAI_API_KEY:0:8}..."

# 2. 验证 /v1/models 是否返回 200 及真实模型列表
curl -sS -o /dev/null -w "HTTP %{http_code}\n" \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  "${OPENAI_BASE_URL%/}/models"

# 3. 避免 Codex/Claude Code 运行命令卡死在 less 分页器
export PAGER=cat GIT_PAGER=cat CI=true
```

## License

MIT — 欢迎 PR 补充新的客户端报错样本与兼容配置。
