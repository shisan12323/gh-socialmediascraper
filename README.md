# SocialMediaScraper request planning for GitHub CLI

Preview a social-data API request from a JSON parameter file before enabling any separate paid execution. This original MIT [GitHub CLI extension](https://docs.github.com/en/github-cli/github-cli/using-github-cli-extensions) runs the real, unchanged [SocialMediaScraper](https://socialmediascraper.org/) stdio MCP client. It exposes offline catalog search, operation inspection and request preview; it does not fetch social data, create GitHub issues/PRs, or execute paid requests.

## Requirements and installation

GitHub CLI, Node.js >=20, `tar`, and **Linux x64 or ARM64**. Windows, macOS and other CPUs remain unsupported by this extension. Native verification used Node22.23.5 on both architectures; the minimum Node20 requirement is retained from the original client. Install GitHub CLI/Node from their official distributions first. No npm install, lifecycle scripts, global Node module or provider API key is used.

```sh
gh extension install https://github.com/shisan12323/gh-socialmediascraper
gh socialmediascraper --help
gh socialmediascraper setup
```

This is a third-party extension, **not certified or endorsed by GitHub** and not a GitHub Marketplace App or Action. Review the source before installing or upgrading. For reproducibility, GitHub CLI also supports `gh extension install URL --pin COMMIT`; use a tested commit from the verification section. No new OAuth application, personal token scope or private-repository permission is requested by the extension. GitHub CLI's own normal authentication/network rules apply to installation.

## File-driven search → inspect → preview

```sh
gh socialmediascraper search --query 'instagram profile' --limit 3
gh socialmediascraper inspect --operation tiktok_profile
printf '%s\n' '{"handle":"example"}' > parameters.json
gh socialmediascraper preview --operation tiktok_profile --parameters-file parameters.json > request-plan.json
```

The handle `example` is synthetic input; it is not a real account response. The preview reads one UTF-8 JSON **object**, validates it with the actual client's operation schema and prints the actual JSON plan. GET parameter values are URL encoded. Every successful tool response must contain `request_sent: false`. This is suitable for checking a repository's parameter fixture in a developer terminal or CI without enabling its paid execution step. No hosted GitHub integration or customer workflow is claimed.

`search` requires a 1–200-character query and an optional integer limit 1–20. `inspect` requires an exact operation ID. `preview` accepts one regular parameter file, at most 64 KiB; it rejects symlinks, FIFOs, arrays, invalid UTF-8/JSON and extra/repeated flags before setup. JSON goes to stdout; errors go to stderr and return nonzero. Shell redirection controls output files; the extension does not silently write over your repository files.

The bundled catalog contains a **dated 197-operation snapshot**, not live endpoint discovery. Archive version **0.1.1** and protocol `serverInfo.version` **0.1.0** are distinct. Current parameters, auth and prices can drift: read the [current provider docs](https://socialmediascraper.org/docs/) before any separate execution integration. Preview's estimate is not a billing cap.

## Setup and integrity

Explicit setup, or the first valid planning command, downloads the existing dependency-complete [public MIT client bundle](https://github.com/shisan12323/proto-socialmediascraper-mcp/releases/tag/v0.1.1): 3,191,548 bytes, SHA256 `d3c9416421430b08efc1021b1fad5f8aa619a71c19704fde6d068b75203e9495`. This is the same original client used by other package-manager integrations, not a new SDK. Thirteen original source files, launcher, smoke test, lock files, eight dependency versions/licenses and license texts are verified. The full archive hash is checked before extraction. Downloads are bounded to 60 seconds and fixed bytes; archive commands to 15 seconds with SIGKILL on timeout. Archive traversal, links and special files are rejected.

The cache defaults to `$XDG_CACHE_HOME/socialmediascraper-gh/0.1.1-linux-<arch>` or `~/.cache/socialmediascraper-gh/0.1.1-linux-<arch>`, where `<arch>` is Node's actual `x64` or `arm64`. The existing x64 cache path is unchanged; ARM64 has a separate default directory. Set `SOCIALMEDIASCRAPER_GH_CACHE` to an empty, dedicated user-owned directory to choose another. An existing unknown cache, changed fixed original files/locks or dependency metadata causes failure rather than replacement. Dependency payload files are not individually rehashed after setup; keep this ordinary executable-code cache private and trusted. No HOME or global shell profile is modified by this extension.

Only `search_operations`, `inspect_operation` and `preview_request` are exposed. The child environment is filtered and forces paid execution off and process budget zero; provider keys and `NODE_OPTIONS` are not forwarded. Replies are limited to 4 MiB/15 seconds. Malformed requests and unknown operations return errors; they do not trigger a fallback data call.

## Costs, updates and removal

The wrapper and adapter are free MIT software. The independent social-data backend is paid. A separate account, key, prepaid credits, explicit opt-in, positive process budget and current-price approval would be required in a separate execution integration. None are supplied or tested here. A process budget is not an account billing cap. There are no free data credits, hidden provider execution or model calls in this extension.

```sh
gh extension upgrade socialmediascraper
gh extension remove socialmediascraper
```

Normal CLI upgrade rules apply, including any chosen pin. Removal deletes the extension; the separately downloaded client cache remains. Inspect and remove only your own dedicated cache if no longer needed. Do not assume this removes GitHub CLI's own auth/configuration or all its caches.

## Verification and publication scope

**Actual verification passed:** [run 47098820893](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47098820893) at source `700aa3784ec7715392ab51c33a0e484f811cc6ea`, Ubuntu24.04 Linux x64, gh version 2.106.0 (2026-11-25), Node v22.23.5. All 21 integration checkpoints and the separate original 18 MCP assertions passed. Native extension removal used the runner's existing read-only short-lived Actions token; an earlier failure where sudo dropped that normal auth context remains public. No personal token was requested, stored, or printed. That historical run covered the original x64 implementation. The later native architecture update below has separate evidence for its cache-key and declared-entrypoint changes. The manual public Ubuntu24.04 workflow tests native `gh extension install --pin`, executable mode and cloned source bytes, help/invalid-file rejection before downloads, fixed bundle setup, actual stdio search/inspect/Unicode-file preview in a fresh Linux network namespace, client tamper rejection, the original 18 MCP assertions and native extension uninstall. No paid/provider request is made. Topic metadata and search discovery are verified separately; this README does not assert official listing/certification or a maintainer acceptance.

### Native Linux x64 and ARM64 follow-up

[Actual native candidate run47637101003](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47637101003), source `ce361b89e95751523af9ec805b2f2610a0db0534`, passed separately on the standard Ubuntu24.04 x64 and Ubuntu24.04 ARM64 runners, both with Node22.23.5. Kernel `x86_64`/`aarch64` and Node `x64`/`arm64` were checked directly; no architecture emulation or process-architecture override was used for positive validation. Each architecture passed the original21 CLI integration checkpoints and separate original18 stdio assertions. Repeating those same tests on another architecture is not a claim of78 unique features.

Additional checks exercised the actual architecture-specific default cache through native `gh socialmediascraper setup`, all original source/lock/dependency/notice guards, and removal of only the extra test cache. The unchanged bundle contained no native ELF/Mach-O/addon/shared-library payloads. Four isolated VM negative controls rejected unsupported OS/CPU/old-Node inputs before any filesystem operation; these are synthetic guard tests, not native Windows/macOS/32-bit validation. Planning and original stdio tests ran nonroot in an empty-network namespace. Setup downloaded only the existing fixed public bundle.

The first ARM64 candidate installed and verified the archive but its stdio test failed because the archive's **optional proto distribution launcher** explicitly allows only x64. That failure remains recorded. The current CLI instead launches the immutable package's declared Node bin, `src/cli.js`, after its own Linux/Node/integrity checks. The fixed archive, its historical `linux-x64` filename, optional launcher, original13 sources, lock files and eight dependency payloads remain unchanged. The CLI's environment filtering, disabled paid execution, budget zero, reply/output limits, JSON-file validation and no-execution-command interface remain in place. This does not publish a new SDK, change the provider API, or extend the support claim to other package managers or architectures.

Further installation and use: [original Node adapter](https://github.com/aistudio12/socialmediascraper-mcp-node), [20 scenario guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md), and [SocialMediaScraper website](https://socialmediascraper.org/).

AI-assisted implementation on behalf of SocialMediaScraper. The original file-driven CLI is MIT; bounded setup and stdio transport reuse the author's tested Fish/Nushell integration code, with their MIT provenance retained. The upstream client, dependency licenses and catalog are preserved. This is not independent human-only review, a new model, a new SDK or a paid-host validation.
