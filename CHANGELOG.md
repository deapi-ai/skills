# Changelog

## Unreleased

### Added
- Instagram links in `transcribe` and `describe`. Like TikTok, deAPI cannot price them from
  the link, so the script asks for `--duration` and quotes with `platform: instagram`;
  `transcribe --platform instagram` prices a length alone.

### Changed
- `deapi-api`: chat model list updated for gateway 0.1.26 (nine new models, 22 in all); `hy3` is
  retiring on 30 December 2026 (use `hy4-flash`); `deprecation_date` and 410 `model_retired`
  described; per-model reasoning, `stop`, `json_object` / `json_schema` and image-input limits
  of the new models added. `README.md`: the text-only models are `glm-5.3` and `glm-5.4`.
- `deapi-api`: `gemini-3.8-flash` returns parallel tool calls like the other models; the
  one-call-per-turn note was removed. Link lists in both skills include Instagram.

## 2.1.1 - 2026-12-01

### Changed
- Synchronous (fast) transcription (`transcribe --sync`, `POST /api/v2/audio/transcriptions/sync`)
  is now available to all accounts; the limited-availability notes were removed from the
  skills, references, README and the script's help and hints. Error handling for a 404 / 422
  on `model` is unchanged: exit 7 with a hint to run the same command without `--sync`.

## 2.1.0 - 2026-11-30

### Added
- `transcribe --sync`: fast transcription of short audio clips (voice notes, spoken
  commands). One request returns the text, with no job to wait for; the language is
  detected. Longer audio stays with the regular transcription (without `--sync`). Free quote
  first, as for every paid command; the API's limits are passed on, not checked by the
  script. Synchronous transcription is in limited availability; accounts without access get
  a 404 or a 422 on `model`, which the script reports as exit 7 with a hint to run without
  `--sync`. The default is unchanged.
- `deapi-api`: `POST /api/v2/audio/transcriptions/sync` in `references/native-api.md`
  (fields, curl recipe, free price, response, errors and the fallback).
- `references/mcp.md`: the `audio_transcription_sync` and `audio_transcription_sync_price`
  tools.
- `tests/fixtures/openapi_limited.json`: endpoints in limited availability that the public
  spec does not list yet; the spec checks add them to the snapshot.
- `deapi.py web search` and `web contents`: search the web, or read the text, excerpts or a
  summary of known pages. Free quote first with the same body, cost limit as for every paid
  command; the reply is saved as JSON and summarised per page (`status`, `reason`, preview).
  Web search is in limited availability; accounts without access get a 404 (exit 7 with a
  hint). The API's validation is passed on; nothing is checked locally.
- `deapi-api`: `POST /api/v2/web/search` and `/web/contents` in `references/native-api.md`
  (bodies, top-level price quotes, per-page status and `reason`, errors).
- `references/mcp.md`: `web_search`, `web_contents` and their price tools.
- `tests/fixtures/openapi.json` refreshed from the public spec (web endpoints, `alt_formats`).
- Chat completions with deAPI's LLMs, served to every account since 20 November 2026 on the
  OpenAI-compatible API only: `deapi-api` covers models and prices from `GET /v1/models`, cost
  per call (`usage.cost`, `X-DeAPI-Cost`), streaming, reasoning, tools, structured outputs,
  image input, per-model limits, errors and framework settings (LangChain, LlamaIndex, LiteLLM,
  `@deapi/ai-sdk-provider`). `openai_examples.py` and `.ts` gain `chat` (and Python
  `chat-models`), tested against the local fake.
- `deapi` points chat requests to the OpenAI-compatible API; the script and the MCP tools still
  do media only.
- README: the Hermes `deapi-provider` plugin for deAPI chat models, the Vercel AI SDK provider.

### Changed
- Chat is never retried automatically: the examples turn the OpenAI SDKs' retries off for chat
  (`max_retries=0`, `maxRetries: 0`), since every repeat is billed. `openai.md` also covers
  `reasoning_effort` `none`/`minimal` (thinking off) and `invalid_value`, `reasoning_details`
  of `seed-2.0-lite`, `seed-2.0-pro` and `seed-2.1-turbo`, the `temperature` range, and finds
  chat models by `pricing`.
- `deapi-api`: the OpenAI-compatible video examples (`openai_examples.py`, `.ts`, `openai.md`)
  default to LTX-2.5 (`Ltx2_5_22B_Dist_INT8`); LTX-2.3 stays available.
- `references/mcp.md`: the server has 54 tools; the account and API key tools are listed, outside
  the recommended set. `tests/fixtures/mcp_tools.json` is refreshed from the server's tool list.
- `openai.md` no longer says `/v1/chat/completions` is not served; only `/v1/responses` is
  missing. Chat completions are the one endpoint that streams.
- `tools/scan_leaks.py` no longer warns about chat wording in skill content.
- Without `--model`, `ocr` picks `LightOnOcr_3_4B_Q8` (LightOnOCR 3), which replaces the
  Nanonets model, and `music` picks `AceStep_1_5_XL_Turbo_INT8`, which replaces `AceStep_1_5_Turbo`.
- `WhisperLargeV3` is gone from deAPI's catalog; the docs no longer mention it. Test fixtures
  no longer use the retired models.

### Fixed
- Hermes Agent MCP setup in `references/mcp.md` and `SKILL.md`: the server goes into
  `mcp_servers` in `config.yaml` with `Bearer ${DEAPI_API_KEY}`, as in the README. Hermes
  has no deAPI entry in its MCP catalog.

## 2.0.0 - 2026-11-05

### Added
- Second skill, `deapi-api`, for building deAPI into applications (native API v2, webhooks,
  OpenAI SDKs on `https://oai.deapi.ai/v1`).
- Free price quote before every paid job, with a cost limit (`--max-cost`, `DEAPI_MAX_COST`,
  default 0.25 USD) and `--quote` to get the price without submitting anything.
- Stable exit codes, mapped from the API's `code` field (key, role, IP allow-list, balance,
  key spend limit, rate limits, suspended account, removed endpoint).
- `status` (with `--wait` and `--download`), `account` (key role and spend limit, balance,
  usage) and `doctor` commands; `job:<request_id>` as input to chain jobs.
- Model choice from the live catalog: standard models by default, partner models only on
  request; `WhisperLargeV3Ct2` by default for transcription; parameters fitted to each model's
  limits; text-to-speech language and voice checked against the model.
- Commands `audio-video`, `video-upscale`, `describe`, `music`, `boost` and `models`; voice
  cloning and voice design in `tts`; speakers and `--subtitles srt|vtt` in `transcribe`;
  reference images, videos and audio in `animate`; `--count` for images.
- Input checks: file type from the first bytes, size limits, refusal of files in hidden or
  sensitive folders (also through links and for `--text-file`, `--lyrics-file`,
  `--input-file` and output paths); image quotes by size without uploading.
- Quotes that flags cannot lower: a file's measured length wins over `--duration`, links other
  than TikTok are priced from the link, and the prompt booster fee of `--enhance` is part of
  the cost check for images and videos. A limit above the default shows as `max_cost_raised`.
- The API key is never sent along an HTTP redirect (the script and the code examples).
- Downloads keep a media extension, stop above 1 GB and leave no partial file; with `--count`,
  results that finished before a failure are reported in `completed_results`.
- Reference docs for the script (`commands.md`, `recipes.md`, `models.md`, `network.md`) and
  for MCP clients (`mcp.md`); tested examples for the native API, webhooks and the OpenAI SDKs
  in `deapi-api/assets`.
- Repository checks: frontmatter rules, the Agent Skills reference validator, OpenAPI
  conformance, MCP tool names, doc examples parsed by the script's own parser, leak scan
  (files, commit messages, PR text, gitleaks); offline unit tests on Python 3.9 and 3.12,
  Linux and Windows; the `deapi-api` examples with Node.js, curl and pinned OpenAI SDKs; CI.
- `transcribe --duration SEC --quote` without a link or file: the price for a length alone,
  with `--platform` (`file`, `youtube`, `x`, `twitch`, `kick`, `tiktok`) priced the way
  deAPI prices that source. The skill tells the agent never to invent a link for a quote.
- Every paid command (not only `--quote`) prints `max_cost` and `max_cost_source`, the cost
  limit in force; the agent reports that value, not the documented default.
- `doctor` lists blocking issues in `problems`; `ok` is true when the script can run jobs,
  even with warnings such as an ADMIN key without a spend limit.
- `tools/check_skill_safety.py`: keeps out patterns that agent skill scanners block
  (a literal path to an agent's secrets file, `os.environ[...]`, `process.env[...]`,
  chat-role tags as placeholders).
- README: setting the key in Hermes Agent, and a deAPI chat model as the Hermes model.

### Changed
- `stt` is now `transcribe` (old name kept as an alias), `balance` is now `account` (alias kept).
- Results are saved in `--out-dir` and named after the request ID; text results are saved to a
  file and previewed in the JSON output. Files are never overwritten.
- Configuration by flags only; `DEAPI_BASE_URL` and `DEAPI_POLL_*` are gone. `--base-url`
  accepts only `https://*.deapi.ai`.
- Paid requests are retried only on HTTP 429; a server error or dropped connection while
  submitting exits with code 9 instead of risking a double charge.
- An HTTP 403 without a JSON body (a proxy, firewall or CDN block) is exit code 1, not
  "account suspended".
- Long text for `tts` is refused with the model's limit (no automatic splitting); the docs say
  to quote every part and ask the user when the total is above the limit.
- `metadata` in the SKILL.md frontmatter uses block YAML (accepted by the reference validator).
- The `deapi` description: its first sentence names deAPI within the 57 characters that the
  Hermes skill index shows, everyday wording ("read text aloud, also in the user's own
  voice", "improve prompts"), "Use when ... unless they name another provider" and "Not for
  chat, summaries or other LLM text generation".
- OpenClaw: `requires.anyBins: [python3, python, py]` instead of `bins: [python3]`, so the
  skill is available on Windows, where Python is usually `python` or `py`.
- The script reads only `DEAPI_API_KEY` and `DEAPI_MAX_COST` from the environment, one by
  one; the docs, the script and the `deapi-api` examples no longer spell out the Hermes
  secrets file path or use `os.environ[...]`, which the Hermes skills hub scanner refused.
- `mcp__deapi__{tool}` instead of an angle-bracket placeholder, which some gateways reject
  as a chat-role tag.
- SKILL.md: one script call per command line (no `; echo $?`, chains or pipes; the exit code
  is in the JSON) with an example Claude Code permission rule; `--max-cost` after approval
  equals the approved quote exactly; `doctor` once per session before the first paid job and
  after key, role, balance or spend-limit errors.

### Removed
- `deapi-audio` skill (API v1). Use `deapi tts` and `deapi transcribe`.
- The `--scale` option of `upscale` (the API has no such field for images).
