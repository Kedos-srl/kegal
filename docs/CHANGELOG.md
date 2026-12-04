# Changelog

All notable changes to KeGAL are documented here.

## Table of Contents

- [[0.1.4.11] - 2026-12-04](#01411---2026-12-04)
- [[0.1.4.10] - 2026-11-24](#01410---2026-11-24)
- [[0.1.4.8] - 2026-09-22](#0148---2026-09-22)
- [[0.1.4.7] - 2026-09-03](#0147---2026-09-03)
- [[0.1.4.6] - 2026-09-03](#0146---2026-09-03)
- [[0.1.4.5] - 2026-08-31](#0145---2026-08-31)
- [[0.1.4.4] - 2026-08-25](#0144---2026-08-25)
- [[0.1.4.3] - 2026-07-08](#0143---2026-07-08)
- [[0.1.4.2] - 2026-06-28](#0142---2026-06-28)
- [[0.1.4.0] - 2026-06-07](#0140---2026-06-07)
- [[0.1.3.0] - 2026-05-29](#0130---2026-05-29)
- [[0.1.2.9] - 2026-05-19](#0129---2026-05-19)
- [[0.1.2.8] - 2026-05-14](#0128---2026-05-14)
- [[0.1.2.7] - 2026-05-13](#0127---2026-05-13)
- [[0.1.2.6] - 2026-05-13](#0126---2026-05-13)
- [[0.1.2.5] - 2026-05-12](#0125---2026-05-12)
- [[0.1.2.4] - 2026-05-01](#0124---2026-05-01)
- [[0.1.2.3] - 2026-03-16](#0123---2026-03-16)
- [[0.1.2.2] - 2025](#0122---2025)
- [[0.1.2.1] - 2025](#0121---2025)

---

## [0.1.4.11] - 2026-12-04

### Added

- **`bedrock`: fallback when the structured-output schema is rejected** (`kegal/llm/llm_bedrock.py`).
  If Converse answers `ValidationException` for `outputConfig` (schema too complex, more than
  24 optional parameters, or a model without `outputConfig`), the call is retried once without
  `outputConfig`: the JSON Schema goes into the system prompt and the JSON is extracted from
  the text (code fences tolerated). The fallback JSON is not validated against the schema.
- **`anthropic_aws`: fallback when `tool_choice` is not supported** (`kegal/llm/llm_anthropic.py`).
  Newer models reject a forced `tool_choice` (`type "tool"` / `"any"`). The call is retried once
  with `tool_choice: auto`; the JSON comes from the `json_output` tool call or, failing that,
  from the text. If neither is found `json_output` stays `None`.

---

## [0.1.4.10] - 2026-11-24

### Fixed

- **`anthropic_aws` no longer sends `temperature: null`** (`kegal/llm/llm_anthropic.py`).
  When `temperature` is `None` (or omitted from the node) the key is now left out of the
  `invoke_model` body. Previously it was serialized as `null`, which Bedrock rejects
  (`temperature: Input should be a valid number`) on models that have deprecated the
  parameter. The `0.1.4.8` change had only covered the `bedrock` provider.

---

## [0.1.4.8] - 2026-09-22

### Fixed

- **`temperature` is now optional** (`kegal/graph_node.py`, `kegal/llm/llm_bedrock.py`).
  `GraphNode.temperature` changed from a required `float` to `float | None = None`. On the
  `bedrock` provider, when `temperature` is `None` (or simply omitted from the node's YAML),
  it is no longer sent in `inferenceConfig` at all. Some Bedrock models (e.g.
  `moonshotai.kimi-k3`) reject the Converse API call outright with a `ValidationException`
  ("This model doesn't support the temperature field") if `temperature` is present — every
  node previously had to set one regardless, with no way to omit it. Other providers
  (`anthropic_aws`, `gemini`, `openai`, `ollama`) are unchanged.

---

## [0.1.4.7] - 2026-09-03

### Changed

- **Docs — README / site framing realigned.** The README intro now matches the
  documentation site's topology-first framing and drops the stale "input and
  output messages are formatted as structured JSON files" / "agents contain no
  traditional code; everything is controlled by the LLM through its tooling"
  pitch. The README also now lists **14** tutorials (was 13), adds a
  *Batch inference* feature bullet and a link to `docs/batch_doc.md`, and lists
  the `anthropic_aws` provider with an explicit `llm:` identifier for every
  provider.
- **Docs — `docs/graph_doc.md` title** renamed from "Documentation – `Graph`
  Framework" to "Graph Reference", matching the mkdocs nav label and every
  inbound link.
- **Docs — "Formal Foundations" box** on the site home (`docs/index.md`) no
  longer references *cooperative game theory* or *Strong Nash Equilibrium*; it
  now states the structural/schematic/probabilistic enforcement levels and
  their coordination properties without the game-theoretic claims.

No code, API, or behaviour changes in this release.

---

## [0.1.4.6] - 2026-09-03

### Added

- **Blackboard sequential chains** (`kegal/graph_blackboard.py`, `kegal/compiler.py`) — new
  optional `chain: bool` field on `NodeBlackboardRef` (default `false`). Cat-2 enricher nodes
  (`blackboard.read: true` + `blackboard.write: true`) that set `chain: true` on the same
  board form a **sequential chain**: instead of all running in parallel off the Cat-1
  baseline, each chained node depends on the previous one and reads the board *after* that
  node has written to it. The first node of each chain still waits for prior Cat-1 writers.
  Chains are grouped per board and are independent of one another; chained and unchained
  Cat-2 nodes on the same board do not interfere. With `chain` absent or `false` the
  dependency inference and execution are byte-for-byte identical to before. See tutorial 10 §7.

### Tests

- `test/test_blackboard.py::TestBlackboardChainDagInference` — DAG-inference coverage:
  three-node chain on one board (each node depends only on its predecessor), independent
  chains on separate boards, mixed chained/unchained nodes on one board, and a
  backward-compatibility guard proving `chain=False` produces the legacy dependency set.
- `test/test_blackboard_chain.py` — end-to-end coverage: a mocked-LLM `compile()` run
  proving a chained enricher sees the previous chained node's written content in its own
  `{blackboard}` (not just the Cat-1 seed), plus a live-Ollama integration test
  (`test/graphs/chain_blackboard_graph.yml`, skipped when Ollama is unreachable).

---

## [0.1.4.5] - 2026-08-31

### Changed

- **Native structured output on AWS Bedrock** — `LlmBedrock` (`llm: "bedrock"`) now uses
  Bedrock's native structured output API (`outputConfig.textFormat` with a `json_schema`
  type, i.e. constrained decoding enforced by Bedrock) instead of emulating it with a
  forced synthetic tool call. This is far more reliable with models that did not honour
  the forced `toolChoice` and answered with free text instead (e.g. Kimi / Moonshot).
  Real `toolConfig` tools and structured output can now be used together on the same node.
- If a Bedrock model still returns free text (or `stopReason` is `malformed_model_output`
  / `content_filtered`) when structured output was requested, `LlmBedrock` now raises a
  `RuntimeError` with the raw response excerpt instead of silently returning
  `json_output=None`.

### Breaking

- Bedrock models that do **not** support `outputConfig` (Anthropic Claude 3.x, Amazon
  Nova) can no longer be used with `structured_output` under `llm: "bedrock"` — Bedrock
  returns a `ValidationException`. Use a supported model (Anthropic Claude 4.5 or a
  recent open-weight model such as Kimi/Moonshot, Qwen, DeepSeek, Mistral). The
  `anthropic_aws` provider (`LlmAnthropic`, `invoke_model`) is unaffected.

---

## [0.1.4.4] - 2026-08-25

### Added

- **S3 sources for images and documents** — `images` and `documents` entries accept an `s3://bucket/key` URI in `uri`, downloaded via boto3 and base64-encoded in memory. Credentials come from the standard boto3 chain; the region comes from the boto3 default chain or an optional `?region=<aws-region>` query parameter. Requires `pip install kegal[aws]`.

---

## [0.1.4.3] - 2026-07-08

### Added

- **Configurable AWS connection settings** — three optional fields on `GraphModel` allow tuning the botocore client for both the `bedrock` and `anthropic_aws` providers:
    - `aws_read_timeout: int` — read timeout in seconds (default 60).
    - `aws_connect_timeout: int` — connect timeout in seconds (default 60).
    - `aws_retries: int` — maximum retry attempts (default 3). Set to `0` to disable retries.

### Changed

- `LlmBedrock` now applies a `botocore.config.Config` to its `boto3.client` (previously no config was passed, so botocore defaults applied).

---

## [0.1.4.2] - 2026-06-28

### Added

- **Batch inference model fields** — new YAML fields for declaring batch workloads at every level of the graph:
    - `batch_user_messages: list[str]` on `Graph` (mutex with `user_message`): supply N independent user messages to run as a single batch job.
    - `batch_use_messages: list[int]` on `NodePrompt`: select which batch user message indices a node consumes.
    - `NodeBatchMessagePassing` model and `batch_message_passing` on `GraphNode`: analogous to `message_passing` for batch output routing (per-item pass-through rather than tagged aggregation).
    - `batch_children` and `batch_fan_in` on `GraphEdge`: submit a group of sibling nodes as one provider batch API call instead of concurrent real-time calls. Mutually exclusive with `children`/`ordered_children` and `fan_in`/`ordered_fan_in` respectively.
    - `batch_role_arn`, `batch_s3_input_uri`, `batch_s3_output_uri` on `GraphModel`: Bedrock-specific fields required when using AWS batch (`CreateModelInvocationJob`).

### Fixed

- **`message_passing` dict serialisation** (`kegal/compose.py`): dict items passed through `message_passing` were rendered with Python `repr` (`{'key': 'value'}`) instead of valid JSON. They are now serialised with `json.dumps(..., ensure_ascii=False)`, making them safe to parse downstream.

- **Blackboard Cat-2 non-deterministic write order** (`kegal/compiler.py`): when multiple Cat-2 nodes ran in parallel and all wrote to the same blackboard, the order of writes depended on thread-completion timing, producing non-deterministic board content. The compiler now pre-allocates a dict keyed by node ID in YAML declaration order before the parallel phase, buffers each thread's output into its own slot, and flushes to the board in declaration order after all threads join. Every run therefore produces the same board content regardless of scheduling.

---

## [0.1.4.0] - 2026-06-07

### Added

- **Google Gemini provider** (`kegal/llm/llm_gemini.py`) — new `llm: "gemini"` provider backed by the `google-genai` SDK. Supports text, chat history, images, PDFs (native, no conversion needed), tool calling, and structured output. Install with `pip install kegal[gemini]`. Chat history maps KeGAL's `assistant` role to Gemini's `model` role automatically.

- **`${ENV_VAR}` substitution in graph YAML** (`kegal/utils.py`) — any `${VAR_NAME}` pattern in a graph YAML file is replaced with `os.environ["VAR_NAME"]` before parsing. Applies to all string fields (`api_key`, `aws_access_key`, `host`, etc.). Unset variables raise `ValueError` before the graph starts with a message identifying the missing variable name.

- **`extras_require` packaging** (`setup.py`, `pyproject.toml`) — provider SDKs are now optional extras rather than mandatory dependencies. `pip install kegal` installs only the core framework; choose the providers you need: `kegal[anthropic]`, `kegal[openai]`, `kegal[ollama]`, `kegal[aws]`, `kegal[gemini]`, or `kegal[all]`.

- **`pyproject.toml`** — added PEP 517/518 build system declaration (`setuptools` + `wheel`), making the package compatible with modern pip and build tools.

### Changed

- **Lazy SDK imports in all LLM providers** — provider SDK packages (`anthropic`, `openai`, `ollama`, `boto3`, `botocore`, `google-genai`) are now imported inside `__init__` rather than at module level. `import kegal` succeeds even if no provider SDK is installed; an `ImportError` with a `pip install kegal[<extra>]` hint is raised only when a provider class is instantiated.

### Tests

- **18 new tests** (`test/test_llm_gemini_unit.py`) — full unit coverage of `LlmGemini` using mocked `google.genai`: init validation, chat history role mapping, images/PDFs, tool schema conversion, structured output config, text/JSON/tool-call response parsing, token counts, runtime error propagation.
- **`test/test_llm_gemini.py`** — integration test skeleton; all tests skip automatically unless `GEMINI_API_KEY` is set in the environment.

### Fixed

- **`pyproject.toml` build backend** — changed `setuptools.backends.legacy:build` to the standard `setuptools.build_meta`, which is universally available across setuptools versions. The previous entry caused `BackendUnavailable` errors with some pip/build tool versions.
- **`setup.py` dead `package_data`** — removed `package_data={"kegal": ["docs/*.md"]}`, which pointed to a non-existent `kegal/docs/` subdirectory and had no effect.

### Docs

- **`docs/index.md`** — full home page redesign: three-tab install/quickstart/minimal-graph strip; compiler pipeline diagram; three-tab execution pattern diagrams (Static DAG with fan-out/fan-in and blackboard, Dynamic ReAct loop, Blackboard); Material feature grid; formal foundations teaser.
- **`docs/graph_doc.md`** — `api_key` field documents `${ENV_VAR}` syntax; `gemini` added to provider list.
- **`docs/quick_reference.md`** — §17 providers table extended with Gemini; `${ENV_VAR}` section added with shell and conda examples.
- **`docs/tutorials/11_multi_provider.md`** — Gemini added to provider reference table; new §6 "Keeping secrets out of YAML" with env var examples for all providers.
- **`docs/llm_doc.md`** — new §8 `kegal.llm.llm_gemini`; lazy-import note in §1; `${ENV_VAR}` documented in `kegal.utils` section.
- **`docs/cli.md`** — version number updated to `0.1.4.0`.

---

## [0.1.3.0] - 2026-05-29

### Added

- **`ordered_children` and `ordered_fan_in` edge fields** (`graph_edge.py`, `compiler.py`) — sequential counterparts to `children` and `fan_in`. `ordered_children` launches siblings one after another (each depends on the previous); `ordered_fan_in` chains predecessors sequentially into an aggregator. Both work identically in the main DAG and inside react sub-graph dispatches, replacing deeply nested `children` chains with a flat, readable list. Mutually exclusive with `react` (enforced at model-validation level for `ordered_children`, at compiler level for `ordered_fan_in`).

- **`tools_module` in `kegal.yml`** (`cli.py`) — CLI projects can now wire Python tool executors without writing a Python entry point. Point `tools_module: ./tools.py` to any file that defines `tool_executors = {"name": fn}` at module level; the CLI loads it via `importlib` at startup and passes the dict to `Compiler`. Missing file or missing dict raises an error before the graph starts.

### Changed

- **`NodeReact.resume` → `compact`, `resume_threshold` → `compact_threshold`** (`graph_react.py`, `compiler.py`) — renamed to avoid ambiguity with the English word "resume" (which reads as "restart" rather than "summarize"). `compact: true` / `compact_threshold: 0.8` are the new field names. Default values unchanged.

### Fixed

- **Controller restriction consistency** (`compiler.py`) — `tools`, `mcp_servers`, and `blackboard.read=True` on a ReAct controller previously logged `logger.warning` and continued silently. All three now raise `ValueError` at `Compiler()` construction, consistent with the pre-existing `blackboard.write=True` error. The graph never starts with an invalid controller configuration.

- **`show=True` on react agent nodes** (`compiler.py`) — agent outputs are not included in compiled output (they run in an isolated context). Setting `show=True` on a react agent now logs a `logger.warning` at `Compiler()` construction pointing to `message_passing.output` as the correct mechanism.

- **Controller `message_passing.output=True` with no `final_answer`** (`compiler.py`) — when the ReAct loop ended without producing a `final_answer`, the generic `_check_message_passing` fallback pushed the internal routing JSON dict to the pipe. Now: only the `final_answer` string is pushed; if absent, nothing is written and a warning is logged.

- **`_update_blackboard` stale in-memory cache** (`compiler.py`) — when a react agent wrote to a blackboard via `blackboard.write: true` during a dispatch, the in-memory `_boards` cache was restored to the pre-dispatch state. Subsequent writes from main-DAG Cat-2 nodes used the stale cache as the base, potentially losing content. `_update_blackboard` now always reads the current content from disk before appending, consistent with `_assemble_board`.

- **React sub-graph ordering docs** (`docs/quick_reference.md`) — corrected the misleading statement that "message_passing inference does not apply within sub-graphs." Clarified the two distinct cases: `children` sub-DAG dispatches (inference does not apply, use `ordered_children`); separate react entries (sequenced by the controller across iterations, message passing flows through controller observations).

- **`test_contradictory_structure_emits_warning`** (`test/test_graphs.py`) — test expected `logger.warning` but the code raises `ValueError` (changed in 0.1.2.8). Renamed to `test_contradictory_structure_raises` and updated assertion.

### Tests

- **21 new tests** (`test/test_ordered_edges.py`) — schema validation, main DAG sequential deps, react sub-graph sequential deps, traversal-helper coverage, and validation for the new edge fields.
- **6 new tests** (`test/test_react.py`) — `TestReactAgentShowWarning`, `TestControllerMessagePassingOutput`, `TestUpdateBlackboardReadsFromDisk` covering the three behaviour fixes.
- **11 new tests** (`test/test_cli.py`) — `tools_module` loading, error paths, and `_cmd_run` integration.

### Docs

- **`docs/quick_reference.md`** — comprehensive update: `compact` rename, ordered edge variants (§5.5), Rule 2 updated, `show` note on react agents, `final_answer`-or-nothing note, `tools_module` CLI section.
- **`docs/tutorials/04_fan_out_fan_in.md`** — new §7 `ordered_children` and §8 `ordered_fan_in`.
- **`docs/tutorials/08_tool_executors.md`** — new §7 `tools_module` CLI + importlib example.
- **`docs/tutorials/09_mcp_servers.md`** — fixed `show: true` → `show: false` on react agent node.
- **`docs/tutorials/12_react_loop.md`** — fixed `show: true` on agent nodes; `show` row added to feature table; Key Points updated with `show` warning, `final_answer` behavior, and `ordered_children` usage.
- **`docs/graph_doc.md`** — `ordered_children`/`ordered_fan_in` rows in `GraphEdge` table; `compact` rename; controller restriction notes updated.
- **`docs/cli.md`** — `tools_module` field documented with full usage example.

---

## [0.1.2.9] - 2026-05-19

### Fixed

- **`_check_message_passing` wrong priority** (`compiler.py`) — when a node called tools, raw tool results were forwarded downstream via `message_passing` instead of the LLM's final text response. Priority is now: `response.messages` first (LLM final text, always preferred), `response.tool_results` fallback (when no text was produced), `response.json_output` last fallback. This corrects the documented contract: "only the final text response is forwarded" (Tutorial 08 §5).

- **Controller restrictions hardened** (`compiler.py`) — setting `tools`, `mcp_servers`, or `blackboard.read=True` on a ReAct controller previously logged a `logger.warning` and silently ignored the setting, allowing misconfigured graphs to run without error. All three now raise `ValueError` at `Compiler()` construction, consistent with the existing `blackboard.write=True` error. The graph never starts with an invalid controller configuration.

### Tests

- **Three new test cases** (`test/test_react.py`, `TestReactValidateIndices`) — one per new hard error: `test_controller_with_tools_raises`, `test_controller_with_mcp_servers_raises`, `test_controller_with_blackboard_read_raises`.

### Docs

- **`docs/quick_reference.md`** (was `KEGAL_GRAPH.md`) — new single-page agent guide for building KeGAL graphs, moved to `docs/` and renamed. Covers all YAML fields, execution rules, edge topology, and common pitfalls with source-verified accuracy.
- **`docs/tutorials/12_react_loop.md`** — controller feature table updated: `tools`, `mcp_servers`, `blackboard.read`, `blackboard.write` rows changed from "ignored — warning at init" to "raises `ValueError` at init"; `blackboard.read` and `.write` split into separate rows.
- **`docs/graph_doc.md`** — same table corrections; explanatory note updated to cover blackboard access and the `ValueError`.
- **`docs/index.md`** — added Documentation section with links to quick reference, graph reference, CLI, and tutorials.

---

## [0.1.2.8] - 2026-05-14

### Added

- **`LLMTool` top-level export** — `from kegal import LLMTool` now works without going through `kegal.llm.llm_model`.
- **`LLMStructuredSchema` package export** — `from kegal.llm import LLMStructuredSchema` now works without going through `kegal.llm.llm_model`.
- **Verbose output improvements** (`compiler.py`):
  - Compile start/done summary lines: `compile started — N node(s)` and `compile done — N node(s) in=X out=Y tokens Z.Zs`.
  - Per-node completion line now includes token counts: `✓ node_id (1.2s in=312 out=88)`.
  - Tool results shown at INFO level (truncated to 120 chars), replacing the previous DEBUG-only entry.
  - Tool call lines now carry a `[mcp]` or `[py]` tag to distinguish MCP server tools from Python executor tools.
  - **ANSI color** applied to all verbose output on TTY terminals (auto-detected via `sys.stderr.isatty()`); suppressed automatically on pipes, redirects, and CI. Palette: bold for compile lines, bold cyan for node start/done, blue for tool calls and ReAct dispatch, dark gray for secondary lines (results, reasoning, routing), bold orange for ReAct banners and iteration headers, bold cyan for ReAct done/final-answer. All colors chosen for readability on both dark and light terminal backgrounds.

### Fixed

- **MCP connection failure** (`compiler.py`) — `Compiler.__init__` now re-raises after logging instead of silently continuing. A misconfigured or unavailable MCP server is a hard failure at construction time, not a silent degradation.
- **`llm_model.py` root logger** — two `logging.debug()` calls used the root logger directly, bypassing the `kegal.*` logger namespace and `verbose` mode. Replaced with a module-level `logger = logging.getLogger(__name__)`.
- **Contradictory edge structure** (`compiler.py`) — when the same node ID appeared in two edges with different `children`/`fan_in` definitions, a warning was logged and the first declaration used silently. This is a configuration error; it now raises `ValueError`.
- **LLM provider logging** (`llm_anthropic.py`, `llm_ollama.py`, `llm_openai.py`) — all three providers now call `logger.error(...)` before re-raising `RuntimeError` on endpoint failure, making failures visible in verbose mode. `llm_anthropic.py` had no module-level logger; one was added. `llm_openai.py` also gained exception chaining (`from e`) and had the redundant `"ERROR:"` prefix removed from the message.
- **Malformed prompt template** (`compiler.py`) — the silent `except (ValueError, KeyError): pass` in `_validate_prompts` now logs at `logger.debug` so malformed templates are visible in verbose mode.
- **`_mcp_server_for_tool` miss level** (`compiler.py`) — upgraded from `logger.warning` to `logger.error` since reaching that path after a successful init indicates an unexpected state.
- **CLI unhandled exceptions** (`cli.py`) — `ValueError` and `RuntimeError` raised by `Compiler.__init__` or `compile()` were previously shown as raw Python tracebacks. They are now caught and printed as `Error: …` with exit code 1. In chat mode, per-turn compile errors print the message and continue the loop.
- **CLI silent empty output** (`cli.py`) — when no nodes have `show: true`, the CLI now prints `(no output — set show: true on nodes you want to display)` to stderr instead of producing no output at all.
- **CLI node separator** (`cli.py`) — a blank line is now inserted between consecutive visible-node outputs for readability.
- **CLI `message`/`chunks` in once mode** (`cli.py`) — setting either flag with `mode: once` now prints a warning to stderr; the flags are only meaningful in chat mode.
- **CLI unknown `kegal.yml` keys** (`cli.py`) — unknown keys are now reported as a warning to stderr and ignored, catching typos like `moode: chat`.

### Added (CLI)

- **`kegal --version`** — prints the installed version and exits.

### Changed (docs)

- **`docs/graph_doc.md`** — `verbose` field description expanded to cover all output lines, token counts, tool tags, ANSI color scheme, and TTY guard. `LLMTool` and `LLMStructuredSchema` sections updated with new import shortcuts.
- **`docs/cli.md`** — fully updated: `--version`, error handling section, warnings section, `message`/`chunks` chat-only note, no-output hint.
- **`README.md`** — verbose logging feature bullet added; CLI section updated with `--version`, warning behaviors, error handling; new "Defining tools in Python" subsection with import shortcuts.
- **`docs/graph_doc.md` §12** — output methods (`get_outputs`, `get_outputs_json`, `save_outputs_as_json`, `save_outputs_as_markdown`) documented with parameter tables and examples.

---

## [0.1.2.7] - 2026-05-13

### Added

- **`NodeMcpServerRef`** (`graph_node.py`) — new model for referencing an MCP server on a node. Replaces the plain string ID with a structured object that carries an optional `tools` whitelist.
  - `id: str` — MCP server ID (must match a `GraphMcpServer.id` in the top-level `mcp_servers` list).
  - `tools: list[str] | None` — when set, only the listed tool names are exposed to the LLM for this node; all other tools from the server are hidden.
  - **Backward compatible** — `GraphNode.mcp_servers` still accepts plain strings (`[file_tools]`); the field validator normalises them to `NodeMcpServerRef(id="file_tools")` automatically. String and object forms can be mixed in the same list.
  - Exported from `kegal` and `kegal.graph`.

  ```yaml
  # Shorthand (unchanged, still valid)
  mcp_servers: [file_tools]

  # New object form with tool filtering
  mcp_servers:
    - id: file_tools
      tools: [read_text_file, write_text_file]
  ```

- **`GraphNode.max_tool_calls`** (`graph_node.py`) — optional `int` field. Sets the maximum number of tool-call iterations for this node's internal tool loop. When `None` (default), the loop uses the built-in limit of 10. Increase for nodes that must read many files or call many tools in a single execution.

  ```yaml
  - id: analyst
    max_tool_calls: 25
    mcp_servers:
      - id: file_tools
        tools: [read_text_file, write_text_file]
  ```

### Fixed

- **Tool loop synthesis step** (`compiler.py`) — added a final unconditional LLM call after the tool loop completes, so the model always produces a text synthesis from accumulated tool results rather than returning pending tool calls.
- **MCP tool name validation in `_validate_indices()`** — when `NodeMcpServerRef.tools` is set, each listed tool name is now checked against the server's available tools at init time; unknown tool names raise `ValueError`.
- **`docs/graph_doc.md`** — `GraphNode` field table updated: `mcp_servers` type changed to `list[NodeMcpServerRef]`; `max_tool_calls` row added. New §6.1 `NodeMcpServerRef` subsection with field table and YAML examples.

---

## [0.1.2.6] - 2026-05-13

### Added

- **`Graph.verbose`** (`bool`, default `false`) — when set to `true` in the graph YAML/JSON, enables INFO-level progress logging to stderr for the entire compilation run. Output includes node start and completion with elapsed time, each MCP/Python tool call with its key parameters, and the full ReAct loop trace (iteration, agent dispatched, input/output preview, token counts). All other loggers remain at WARNING level; only the `kegal.*` namespace is promoted to INFO. Logging is configured in `Compiler.__init__` as soon as the graph is loaded, so it covers the validation and MCP connection phases as well.

  ```yaml
  verbose: true
  models:
    ...
  ```

### Fixed

- **Multi-board blackboard cleanup on `compile()`** (`compiler.py`) — boards with `cleanup: true` are now truncated at the start of every `compile()` call, not only at `Compiler.__init__`. Previously, running `compile()` more than once on the same instance caused board content from the first run to bleed into the second.
- **`verbose` logging handler** (`compiler.py`) — the `kegal.*` logger now uses a dedicated `StreamHandler` with `propagate = False` instead of calling `logging.basicConfig`. Prevents duplicate log lines when the caller has already configured the root logger.
- **`llm_ollama.py` — resilient token count parsing** — `prompt_eval_count` and `eval_count` are now read with `.get(..., 0)` instead of `[...]`. Ollama omits these fields on KV-cache hits; the previous bracket access raised `KeyError` and crashed the compiler.

### Changed

- **CLI entry point** — `kegal.cli:main` added to `setup.py` `entry_points`; the `kegal` command is now available after installation.
- **`__version__`** (`kegal/__init__.py`) — synced to `0.1.2.6` to match `setup.py`.

---

## [0.1.2.5] - 2026-05-12

### Changed

- **Dependencies** — `mkdocs` and related packages removed from `requirements.txt`; documentation is now built separately and not pulled in as a runtime or dev dependency.

---

## [0.1.2.4] - 2026-05-01

Large release merging the full `dev_0.1.2.4` development branch into `main`. Introduces breaking changes to graph configuration and several new major features. See the **Migration** section below before upgrading.

### Added

#### Graph model

- **`GraphEdge.children`** — type changed from `list[str]` to `list[GraphEdge]` (recursive), enabling arbitrarily nested fan-out trees in a single `edges:` declaration.
- **`GraphEdge.fan_in`** — new `list[GraphEdge]` field for explicit aggregation; replaces the removed `depends_on` field.
- **`Graph._validate_node_ids`** — Pydantic `model_validator` that raises `ValueError` at parse time if any two nodes share the same `id`.
- **`graph.py` modularised** — the monolithic `graph.py` is split into focused sub-modules: `graph_model.py`, `graph_mcp.py`, `graph_react.py`, `graph_edge.py`, `graph_blackboard.py`, `graph_node.py`. `graph.py` is now a thin re-export hub. All public symbols remain importable from `kegal.graph` unchanged.

#### Multi-board blackboard system

New feature — replaces the non-existent predecessor with a structured multi-board configuration.

- **`GraphBlackboard`** model: `path` (directory relative to the YAML file) + `boards` (list of `BlackboardEntry`).
- **`BlackboardEntry`** model: `id`, `file`, `cleanup` (default `true` — truncate at init), `import` (list of board IDs to prepend when this board is read).
- **`NodeBlackboardRef`** model: `id` (required — which board to access), `read`, `write`.
- **`Compiler._init_boards()`** — initialises all boards at construction time.
- **`Compiler._assemble_board(board_id)`** — assembles full read-time content by concatenating imported boards followed by the board's own content.
- **`{blackboard}`** placeholder injected automatically into node prompts when `blackboard.read: true`.

  ```yaml
  blackboard:
    path: ./
    boards:
      - id: main
        file: BLACKBOARD.md
        cleanup: true

  nodes:
    - id: writer
      blackboard:
        id: main
        read: false
        write: true
    - id: reader
      blackboard:
        id: main
        read: true
        write: false
  ```

#### ReAct loop

Iterative Reason+Act execution pattern for controller nodes.

- **`NodeReact`** model (`graph_react.py`): `max_iterations` (default 10), `compact` (bool), `compact_threshold` (float 0.8). Set on `GraphNode.react` to mark a node as a ReAct controller.
- **`GraphNode.react_output`** — JSON schema for the controller's routing output. Reserved fields: `next_agent`, `done`, `reasoning`, `agent_input`, `final_answer`.
- **`GraphEdge.react`** — list of available agent subgraph edges. Mutually exclusive with `children` (validated at parse time by Pydantic `model_validator`).
- **`Graph.react_compact_prompts`** — optional list of `GraphInputData` for custom compaction prompts.
- **`Compiler._run_react_loop()`** — calls the controller LLM, parses routing JSON, dispatches to the selected agent subgraph, injects the observation, and repeats until `done: true` or `max_iterations` is reached.
- **`Compiler._run_react_agent()`** — isolated agent subgraph execution: saves/restores global `message_passing` and `outputs` state, runs the subgraph sequentially, returns the agent's text result.
- **`Compiler._maybe_compact()`** — triggered when `compact: true` and `input_size ≥ max_tokens × compact_threshold`; compacts the conversation buffer via an LLM call.
- **`Compiler.get_react_trace(controller_id)`** — returns a `ReactTrace` with per-iteration detail.
- **`ReactTrace`** and **`ReactIteration`** — Pydantic models exported from `kegal`.
- **DAG changes** — react agent nodes are excluded from the main DAG; `compile()` Phase 3 runs controllers sequentially after regular nodes at the same level; concurrent controllers at the same level raise `ValueError`.
- **Controller → `message_passing`** — a controller with `message_passing.output: true` writes its `final_answer` to the shared pipe after the loop; downstream nodes receive it automatically.
- **`test/test_react.py`** — 32 tests (27 unit, 5 integration).
- **`test/graphs/react_graph.yml`** — reference graph dispatching to `math_agent` and `knowledge_agent`.

#### Context window

- **`GraphModel.context_window`** (`graph_model.py`) — optional `int` field. When set, used by `_maybe_compact` as the compaction threshold denominator and stored on the compiler as `Compiler.context_windows: list[int | None]`.
- **`CompiledNodeOutput.context_window`** — recorded in output object and JSON export.
- **Context utilization in `save_outputs_as_markdown()`** — prints `Context utilization: X/Y (Z%)` when `context_window` is set.

#### File-based chat history

- **`ChatHistoryFile`** model (`graph_history.py`): `path` (JSON file path) + `auto` (bool, default `false`). Exported from `kegal`.
- **`Graph.chat_history`** — field type extended to `dict[str, list[dict[str, str]] | ChatHistoryFile]`.
- **`Compiler._init_history()`** — resolves all scopes at construction time: inline arrays stored as-is, file-based scopes loaded from disk, remote URLs fetched via `load_text_from_source` (HTTPS only).
- **`Compiler._update_auto_history()`** — called at end of `compile()`; for every `auto` scope, appends user and assistant turns and persists to the JSON file.
- **`Compiler._history_auto_paths`** — dict tracking which scopes require automatic persistence.
- **Scope uniqueness validation** in `_validate_indices()` — each `chat_history` scope key may be referenced by at most one node.
- **`test/test_chat_history.py`** — full test suite.

#### Compiler convenience methods

- **`Compiler.add_chat_history(id, *, file, uri, history)`** — sets `compiler.chat_history[id]` from a local file, an HTTPS URL, or an inline list. Exactly one source required.
- **`Compiler.add_retrieved_chunks(*, file, uri, chunks)`** — sets `compiler.retrieved_chunks` from a local file, an HTTPS URL, or a plain string. Exactly one source required.

#### Validation and safety

- **`Compiler._validate_indices()`** — checks model/template indices, `node.tools` names, `node.mcp_servers` IDs, `node.blackboard.id` references, and `react`/`fan_in` mutual exclusivity at init time; all errors collected and reported in a single `ValueError`.
- **`_check_uri_scheme()`** (`utils.py`) — HTTPS-only URI guard; `http://`, `file://`, and other schemes raise `ValueError` immediately.
- **`McpHandler.call_timeout`** — new constructor parameter (default 60 s) forwarded to every tool call; prevents indefinite blocking when an MCP server stalls.
- **`_validate_prompts()`** — emits `WARNING` for any `{placeholder}` referenced in a prompt template that is not activated in the node config.

#### Infrastructure

- **`compile()`** — resets `outputs`, `message_passing`, and `_react_trace` at the start of every invocation.
- **`_run_parallel()`** — exceptions from parallel nodes are now collected and re-raised as a single `RuntimeError` after all futures complete.
- **`Compiler.close()`** — renamed from `disconnect()`; clears `mcp_handlers` after shutdown, making it safely idempotent.
- **McpHandler** rewritten with a single-task async lifecycle — eliminates anyio cancel-scope warnings and `ResourceWarning: unclosed event loop`.
- **`LlmBedrock.close()`** — proper resource-release method; removed the `finally: self.client.close()` that closed boto3 after every call.

#### Documentation

- **`docs/graph_doc.md`** — full field reference for all Pydantic models.
- **`docs/llm_doc.md`** — LLM providers and `kegal.llm` internals.
- **`docs/tutorials/`** — 13 individual tutorial files covering: structured output, message passing, guard nodes, RAG, chat history, multimodal, fan-out/fan-in, Python tool executors, MCP servers, multi-provider graphs, blackboard, ReAct loop, context window and output saving.

### Fixed

- **`_check_message_passing()`** — nodes with `input=false, output=false` no longer call `clear()` on the message pipe, preserving upstream data for downstream consumers.
- **`LlmAnthropic._tools_data()`** — `input_schema` now correctly wraps parameters in a JSON Schema object `{"type": "object", "properties": ..., "required": [...]}`.
- **`_run_node()`** — a guard node with `prompt=None` now raises `ValueError`; previously returned `True` unconditionally.
- **`compose_node_prompt()`** — takes a shallow copy of `placeholders` at the start; no longer mutates the caller's dict between `compile()` calls.
- **`compose_node_prompt()`** — `message_passing` joined with `"\n\n"` instead of `str(list)`.
- **`save_outputs_as_markdown()`** — plain text node responses now included in default mode.
- **`save_outputs_as_markdown()`** — separator position corrected in `only_content` mode.
- **`compile()` does not reset `_react_trace`** — stale trace data from prior runs no longer returned for controllers that did not execute.
- **`final_answer`** — only set when `done: true`; previously intermediate reasoning overwrote the final answer on every iteration.
- **`_check_validation_gate()`** — guarded with `isinstance(response.json_output, dict)` to prevent `TypeError` on non-dict JSON values.
- **`GraphNode.chat_history`** — dead field (never read by the compiler) removed to avoid user confusion.

### Changed (breaking)

- **`GraphEdge.depends_on`** removed — migrate to `fan_in`.
- **`GraphNode.tools`** — changed from `list[int]` (position indices) to `list[str]` (tool names). Update all YAML graphs.
- **`GraphNode.mcp_servers`** — changed from `list[int]` (position indices) to `list[str]` (server IDs). Update all YAML graphs.
- **`compose_tools()`** — updated to filter by tool name instead of index.

### Migration (0.1.2.3 → 0.1.2.4)

**`GraphNode.tools` and `GraphNode.mcp_servers` — index → name:**

```yaml
# Before (0.1.2.3)
tools: [0, 1]
mcp_servers: [0]

# After (0.1.2.4)
tools: [search, calculator]
mcp_servers: [file_tools]
```

**`GraphEdge.depends_on` → `fan_in`:**

```yaml
# Before (0.1.2.3)
- source: A
  target: C
  depends_on: [B]

# After (0.1.2.4)
- source: A
  children:
    - source: B
      target: C
  fan_in:
    - source: B
      target: C
```

---

## [0.1.2.3] - 2026-03-16

### Added
- **DAG execution engine** — graph nodes are now scheduled via a dependency-aware DAG:
  - Phase 1: guard pass — nodes with `validation` in their structured output run first (sequentially); graph aborts if any returns `validation: false`
  - Phase 2: dependency resolution — `message_passing` flags build a DAG; nodes with unresolved input deps block until their provider completes
  - Phase 3: parallel scheduling — independent nodes (no message_passing deps) run concurrently via `ThreadPoolExecutor`
- `dag_graph.yml` test fixture covering guard, dependency, and parallel execution scenarios
- `kegal/tests/prompts.py` — shared LLM test helpers extracted from individual test files
- `test/assets/test_image.png` — 64×64 gradient PNG for multimodal tests

### Changed
- Ollama test model updated to `qwen3-vl:8b` (supports vision)
- Removed `enum` from structured output schemas in test YAML (Ollama JSON format limitation)
- Dead/commented-out code removed across `compiler.py`, `compose.py`, `graph.py`, and LLM modules
- Minor typo and consistency fixes in LLM handler and model files

### Fixed
- Vision test failure caused by an 8×8 pixel test image too small for `qwen3-vl` runner

---

## [0.1.2.2] - 2025

### Added
- Chat history support (`history` boolean flag on nodes)
- AWS Bedrock provider (`llm_bedrock.py`)
- Structured output validation via `validators.py`
- RAG document injection into node prompts

### Changed
- Compiler refactored to support multi-provider graphs
- Graph schema extended with `tools`, `images`, `documents` per node

---

## [0.1.2.1] - 2025

### Added
- Initial public release
- Graph-based agent framework with YAML/JSON configuration
- Support for Anthropic, OpenAI, and Ollama providers
- Structured JSON output enforcement per node
- Validation gate: nodes with `validation` field abort graph on `false`
- Message passing between nodes
