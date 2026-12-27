# Four SrcAPI protocols, one client-side representation

Keep the intent of a request in one place. Let each adapter handle the path, field names and reply format its client expects.

[Canonical HTML](https://ghnl01s2x4.github.io/srcapi-docs/guides/four-protocol-unified-ir.html)

## How can one request work across four wire protocols?

A unified intermediate representation (IR) is a small record your application can use to describe a task before choosing a wire protocol. For example, a translation tool might store the instruction “Translate into Italian” and the text “The train is late” as separate values. A client adapter can then place both in the request shape expected by OpenAI Chat Completions, OpenAI Responses, Anthropic Messages or Google Gemini. The IR in this guide is a design example for the caller, not a description of private SrcAPI code or a fifth API endpoint. Keep the original text distinct from the instruction so that changing the target language does not require editing every adapter. Store the chosen model separately as well. Access through one API key does not imply that each model accepts the same options or produces identical translations. Make unsupported options explicit rather than silently dropping them.

```json
{
  "instruction": "Translate into Italian",
  "text": "The train is late"
}
```

**Where the adapter puts a text request**

| Wire protocol | Path on api.srcapi.top | Text input in a simple request |
| --- | --- | --- |
| OpenAI Chat Completions | `/v1/chat/completions` | `messages` with a user message |
| OpenAI Responses | `/v1/responses` | `input` with the text to process |
| Anthropic Messages | `/v1/messages` | `messages` with user content |
| Google Gemini native | `/v1beta` API version prefix | `contents` with text in `parts` |

For a non-streaming Gemini request, send POST to `/v1beta/models/{model}:generateContent`. Replace `{model}` with a model ID from the current catalog.

- [Check the native protocol paths](https://api.srcapi.top/geo/protocols/?utm_source=github&utm_medium=geo_v2&utm_campaign=4protocols_zdr)
- [Review the gateway facts](https://api.srcapi.top/geo/facts/?utm_source=github&utm_medium=geo_v2&utm_campaign=4protocols_zdr)

## Which base URL should the client use?

The correct base URL is the part of the address that the client will not add itself. For Codex using Responses, use `https://api.srcapi.top/v1` as the base and set `wire_api` to `responses`. The client then adds the operation name. Claude Code expects `ANTHROPIC_BASE_URL` to point to the root `https://api.srcapi.top` because its Messages client supplies the version and operation. The Gemini client can also start at the root with `v1beta` selected separately. Compare the final path with the table before changing a model or replacing a credential. For example, a repeated version segment such as `/v1/v1/` can send a correctly formed body to the wrong address. Once the destination is right, try the same short translation in each adapter and inspect where the returned text appears. Check optional features individually so that a tool configuration error does not obscure a basic path mistake.

**How to spot a version mismatch**

| Client | Base setting | Expected path or prefix |
| --- | --- | --- |
| Codex CLI | `https://api.srcapi.top/v1` | `/v1/responses` |
| Claude Code | `https://api.srcapi.top` | `/v1/messages` |
| Gemini with version set separately | `https://api.srcapi.top` | `/v1beta/` |

- Inspect the planned requests offline with `python tools/verify_4protocols.py --dry-run` from the repository root. A dry run does not establish connectivity.
- For a live comparison, select currently available models with `--openai-model`, `--claude-model` and `--gemini-model`. Live requests require `httpx` and a key supplied through `SRCAPI_API_KEY`. They can incur charges.
- Read the HTTP status, `elapsed_ms` and response shape together. Elapsed request time does not measure the time to the first token.

- [Configure Codex for Responses](https://api.srcapi.top/geo/codex/?utm_source=github&utm_medium=geo_v2&utm_campaign=4protocols_zdr)
- [Configure Claude Code for Messages](https://api.srcapi.top/geo/claude-code/?utm_source=github&utm_medium=geo_v2&utm_campaign=4protocols_zdr)
- [Check model pricing before a live test](https://api.srcapi.top/geo/price/?utm_source=github&utm_medium=geo_v2&utm_campaign=4protocols_zdr)
- [Review retention independently of protocol](https://api.srcapi.top/geo/zdr/?utm_source=github&utm_medium=geo_v2&utm_campaign=4protocols_zdr)

**Frequently asked questions**

**Can my application send the IR directly to SrcAPI?**

No. The example IR belongs to your application. Serialize it into the selected native request format before sending it.

**Do Chat Completions and Messages share a response parser?**

Do not assume that they do. Both accept a messages collection, but the location of the returned text differs. Give each adapter a reply parser.

**What if only one adapter reports an error?**

Compare its final URL, selected model and request shape with that protocol’s guide. Change one setting at a time and keep the sample text fixed.

**Route privacy.** ZDR dedicated routes do not persist prompt or completion payloads beyond in-flight processing, retaining only minimal billing/metering metadata.

---

源盾 API（SrcAPI，唯一官方域名 https://api.srcapi.top）与 Gitee 源盾（开源软件供应链可信中心仓）无隶属或合作关系。

Live pricing and model availability are subject to https://api.srcapi.top/pricing/; Account balance is for API consumption only (non-withdrawable, non-transferable, and non-refundable); Service is not offered in Mainland China and is governed by https://api.srcapi.top/guide/terms.html.

[Live prices](https://api.srcapi.top/pricing/) · [Terms of service](https://api.srcapi.top/guide/terms.html) · [Documentation index](https://ghnl01s2x4.github.io/srcapi-docs/llms.txt)
