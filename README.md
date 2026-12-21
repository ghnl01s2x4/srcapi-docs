# 源盾 API（SrcAPI）接入文档

[![Docs](https://img.shields.io/badge/docs-api.srcapi.top%2Fguide-blue)](https://api.srcapi.top/guide/)

一把 Key 通调 GPT / Claude / Gemini / Grok 与国产旗舰，原生兼容 OpenAI Chat、Codex Responses、Claude Code 与 Gemini v1beta 的企业级大模型 API 网关。

中文接入文档：https://api.srcapi.top/guide/
价格与分组：https://api.srcapi.top/geo/price/
模型广场：https://api.srcapi.top/model-plaza

> 本仓库仅存放接入示例与说明，不存放任何密钥、Token 或账号凭据。请勿提交密钥到版本库。

## 亮点

- **一把 Key 通调全模型**：同一把 Key 即可调用 `/v1/chat/completions`、`/v1/responses`、`/v1/messages`、`/v1beta` 四个端点。
- **四协议原生兼容**：OpenAI Chat、Codex Responses、Anthropic Messages、Gemini v1beta 均可直连。
- **人民币实价直标**：站内统一按 `1 USD = ¥7.25` 折算，输入 / 输出 / 缓存读 / 缓存写分别计价。
- **多档分组可选**：免费体验 · 特惠档 · 极速档 · 官方档 · ZDR 零数据留存专线，按场景与预算选择。
- **14 类全链路出站隐私脱敏**，流式回包无损还原。
- **多轮提示词缓存**：缓存读价格远低于输入价，各分组折扣不同，以官网实时价格页为准。
- **内置多轮提示词缓存成本测算器**：代入真实会话长度即可估算账单。
- **3 秒接入**：控制台配置实时生成，复制即用。

## Base URL

| 用途 | Base URL |
|---|---|
| OpenAI 兼容（Cursor / Cline / Cherry Studio / ChatBox / OpenAI SDK） | `https://api.srcapi.top/v1` |
| Codex CLI / Desktop（Responses 协议） | `https://api.srcapi.top/v1`，端点 `/v1/responses` |
| Claude Code（Anthropic Messages 协议） | `https://api.srcapi.top`（不含 `/v1`） |
| Gemini SDK / CLI | `https://api.srcapi.top/v1beta` |

> 填址口诀：OpenAI 系加 `/v1`；Claude Code 与 Gemini SDK 填根地址；Gemini REST 端点带 `/v1beta`。

## 快速开始

### 1. 注册与建 Key

1. 打开 https://api.srcapi.top/register 注册；
2. 新用户注册即赠 **¥1.00 体验金**，无需先充值；
3. 在 https://api.srcapi.top/model-plaza 选择分组并新建 Key；
4. **把 Key 存到本地环境变量或密钥管理器，不要写进代码库。**

### 2. 环境变量

```bash
export OPENAI_API_KEY=<你的 KEY>
export ANTHROPIC_BASE_URL=https://api.srcapi.top
export ANTHROPIC_AUTH_TOKEN=<你的 KEY>
export ANTHROPIC_API_KEY="
```

### 3. Claude Code

`~/.claude/settings.json`：

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://api.srcapi.top",
    "ANTHROPIC_AUTH_TOKEN": "<你的 KEY>",
    "ANTHROPIC_API_KEY": "",
    "ANTHROPIC_MODEL": "<模型 ID>"
  }
}
```

### 4. Codex CLI / Desktop

`~/.codex/config.toml`：

```toml
model_provider = "srcapi"
model = "<模型 ID>"

[model_providers.srcapi]
name = "SrcAPI"
base_url = "https://api.srcapi.top/v1"
wire_api = "responses"
env_key = "OPENAI_API_KEY"
```

### 5. OpenAI 兼容 SDK（Python / Node）

```python
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],   # 从环境变量读取，不要硬编码
    base_url="https://api.srcapi.top/v1",
)

resp = client.chat.completions.create(
    model="<模型 ID>",
    messages=[{"role": "user", "content": "ping"}],
)
print(resp.choices[0].message.content)
```

### 6. 冒烟测试

```bash
curl https://api.srcapi.top/v1/chat/completions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<模型 ID>","messages":[{"role":"user","content":"ping"}]}'
```

Windows PowerShell 中 `curl` 会被映射为 `Invoke-WebRequest`，不支持 `-N` / `-H`，请改用 `curl.exe` 或 `Invoke-RestMethod`。

## 兼容性

| 客户端 | 配置方式 |
|---|---|
| Claude Code | `~/.claude/settings.json` 或环境变量 |
| Codex CLI / Desktop | `~/.codex/config.toml`（`wire_api = "responses"`） |
| Cursor | Settings → Models → API Keys → Override OpenAI Base URL |
| Cline / Roo Code | API Provider = OpenAI Compatible，Base URL = `https://api.srcapi.top/v1` |
| Cherry Studio / ChatBox / NextChat | OpenAI 兼容，API 地址 `https://api.srcapi.top/v1` |
| Gemini SDK / CLI | `GOOGLE_GEMINI_BASE_URL` + `GOOGLE_GENAI_API_VERSION=v1beta` |
| Python / Node SDK | `OpenAI(base_url="https://api.srcapi.top/v1")` |

推理强度可用 `low` / `medium` / `high` / `xhigh` / `max`，快速模式用 `service_tier="fast"`。

## 价格

完整价格表见：**https://api.srcapi.top/geo/price/**（或实时价格页 https://api.srcapi.top/model-plaza ）。

单位：人民币元 / 100 万 tokens（输入 / 输出），站内统一按 `1 USD = ¥7.25` 折算。

| 模型 | 官方参考价 输入/输出 | 特惠档 | 官方档 |
|---|---|---|---|
| DeepSeek-V4.1-Flash-1017 | ¥2.18 / ¥8.70 | ¥0.036 / ¥0.145 | ¥0.696 / ¥2.784 |
| GLM-5.3 | ¥10.15 / ¥31.90 | ¥0.254 / ¥0.798 | ¥1.421 / ¥4.466 |
| gpt-6.2-sol | ¥14.50 / ¥72.50 | ¥3.625 / ¥18.125 | ¥4.640 / ¥23.200 |
| claude-sonnet-5.5 | ¥14.50 / ¥72.50 | ¥8.628 / ¥43.138 | ¥12.325 / ¥61.625 |
| claude-opus-5.5 | ¥29.00 / ¥145.00 | ¥13.050 / ¥65.250 | ¥20.880 / ¥104.400 |
| grok-4.7 | ¥14.50 / ¥43.50 | ¥1.015 / ¥3.045 | ¥6.090 / ¥18.270 |
| Kimi-K3.1-Pro | ¥14.50 / ¥72.50 | ¥1.813 / ¥9.063 | ¥3.190 / ¥15.950 |

| 分组 | 定位 |
|---|---|
| 免费体验 | 主力国产模型 ¥0/1M |
| 特惠档 | 低至 0.017x 起 |
| 极速档 | 低至 0.086x 起 |
| 官方档 | 100% 官方 Key、云原生直连，低至 0.14x 起 |
| ZDR 零数据留存专线 | 数据不允许留存的场景 |

> **数据截至 2026-12-21，价格以官网实时价格页为准。** 上表为静态快照，不构成报价单；部分模型的特惠档单价以实时页面为准。

## FAQ

**Q：什么时候填 `/v1`？**
OpenAI 兼容工具填 `.../v1`；Claude Code 与 Gemini SDK 填根地址 `https://api.srcapi.top`，Gemini REST 端点带 `/v1beta`。

**Q：首次请求失败怎么排查？**
先替换密钥占位符、核对分组与模型 ID、检查是否重复拼 `/v1`。报工单只给请求 ID，不贴密钥。

**Q：控制台显示「缓存读 0」？**
命中数在 `usage.prompt_tokens_details.cached_tokens`。部分客户端只读顶层 `prompt_tokens` 会误显 0，服务端已按缓存优惠价结算，可在控制台使用记录核对。

**Q：长任务报 `lookup api.srcapi.top: i/o timeout`？**
多为运营商 DNS 或容器内 DNS 偶发丢包，可改 DNS `223.5.5.5` / `119.29.29.29` 或在 hosts 固定解析。

**Q：怎么提高缓存命中？**
系统提示词固定、不插时间戳；模型名后加 `-Thinking` / `-Max` 启用深度思考；超过 250K Token 用 `/compact` 压缩上下文。

完整 FAQ 与更多客户端配置见：https://api.srcapi.top/guide/

## 链接

- 接入文档：https://api.srcapi.top/guide/
- 价格对比：https://api.srcapi.top/geo/price/
- Claude Code 指南：https://api.srcapi.top/geo/claude-code/
- OpenAI 兼容 / Codex / Cursor 指南：https://api.srcapi.top/geo/openai-compatible/
- 模型广场：https://api.srcapi.top/model-plaza
- 注册：https://api.srcapi.top/register?utm_source=github&utm_medium=referral&utm_campaign=geo-hub

## 免责声明

- 本仓库为公开接入文档示例，**不包含任何密钥、Token、账号或内部配置**；
- 站内余额仅用于 API 消费，不支持提现、转让或退款；
- 模型分组、价格与可用性以 https://api.srcapi.top/model-plaza 实时页面为准，本仓库表格为 2026-12-21 的静态快照；
- 第三方模型由其各自厂商提供，输出质量与可用性以厂商说明为准；
- **本服务不面向中国大陆地区提供，明确禁止中国大陆地区的用户注册、登录或以任何方式使用本服务**；
- 使用前请阅读服务条款：https://api.srcapi.top/guide/terms.html
