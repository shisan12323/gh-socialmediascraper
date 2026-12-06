# Carapace completion for the existing offline planning CLI

This is a proposed Linux completer for the existing MIT [SocialMediaScraper GitHub CLI extension](https://github.com/shisan12323/gh-socialmediascraper), not a new SDK, an execution command or an official released Carapace package. [PR #3972](https://github.com/carapace-sh/carapace-bin/pull/3972) is pending. Do not assume an ordinary released Carapace binary contains this completer.

It completes the CLI's real `help`, `setup`, `search`, `inspect` and `preview` commands, their actual space-separated flags, search limits 1–20, 197 fixed dated operation identifiers and local parameter-file paths. It does not dynamically discover endpoints or validate the contents of a suggested file. The CLI performs input validation when a user subsequently runs a command. [Provider documentation](https://socialmediascraper.org/docs/) covers the separate paid data service.

## Review and build the exact proposed source

Prerequisites are Linux x86-64 or ARM64, Git, Go compatible with the proposal's `go.mod` and GitHub CLI. The cloud build used Go 1.26.3. This source build downloads ordinary public Go dependencies; it is not a precompiled official Carapace release. Keep the upstream source's license and notices intact.

```sh
gh extension install https://github.com/shisan12323/gh-socialmediascraper --pin 4f5806a001f4927361992c8a4847b991e4761ec7
git clone https://github.com/shisan12323/carapace-bin carapace-socialmediascraper-source
git -C carapace-socialmediascraper-source checkout --detach 4082176295fa4b34b15b1f617b4f90054dceb810
cd carapace-socialmediascraper-source
go generate ./cmd/...
GOBIN="$PWD/review-bin" go install -tags release,force_all ./cmd/carapace
export PATH="$PWD/review-bin:$PATH"
```

Use a new reviewed destination for the clone; the command fails rather than overwrites an existing destination. No global `HOME`, user shell profile or root-owned binary is changed. The generated build metadata is local to this checkout. A source build and completion do not need a provider key, data credits or the optional client bundle. Running `gh socialmediascraper setup` later downloads that bundle only if you want to execute local plans.

## Enable only GitHub CLI completion in the current Bash process

The [official Carapace setup](https://carapace-sh.github.io/carapace-bin/setup.html) allows selecting a single completer instead of registering all commands. In a reviewed Bash session:

```bash
export CARAPACE_BRIDGES='' # this disposable review session only
source <(carapace gh bash)
complete -p gh
# Type this prefix and press Tab to request operation suggestions:
# gh socialmediascraper inspect --operation tiktok_pro
```

Review generated shell code before sourcing it. This example affects the current process only and does not append anything to `.bashrc`. It integrates with the existing `gh` extension route; the standalone command name is not a newly installed second executable. The fixed source does not add a completion subcommand to the product CLI.

## Actual native validation and boundaries

The [original full native suite](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47630045110) verified the exact eight proposed Go files: normal and optimized builds, required Go/man tests, current custom static checks, 28 completion/MCP assertions per build variant, and the original independent CLI/stdio suites. The same28 assertions repeated across builds are not56 distinct product features. No product client was executed during completion.

The separate [Bash installation/usability run47635527659](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47635527659), QA source `d4af30f1d3eca2ba874357284d43b761625a2f52`, rebuilt the exact proposed source at `4082176295fa4b34b15b1f617b4f90054dceb810`, installed the real GitHub extension with task-local XDG directories, and passed17 QA assertions on Ubuntu24.04 x86-64. The generated Bash registration returned the exact197 fixed operation IDs, filtered prefixes, real flags/limits and Unicode-space file paths through its actual callback. Three real Readline Tab cases in independent task-owned pseudo-terminals visibly displayed operation-prefix candidates, preview flags and the Unicode-space file. The test closed each disposable terminal without ever pressing Enter on a product line. Those actual Readline cases had no out-of-context `compopt` warning; separate non-Readline callback controls can emit that warning and are not presented as terminal-UI evidence.

All completion checks ran nonroot in a namespace without an external network interface. A poisoned extension launcher remained untouched and no client bundle/cache was created. Native extension removal and preservation of the caller fixture passed. Earlier failures in fixture paths and test synchronization around Bash clearing `COMPREPLY`/redrawing prompts are preserved; the product completer source did not change to make these tests pass. The local synthetic PTY control was only a test-driver check, not product/Linux validation. That run covers Bash on Linux x64; the separate native ARM64 follow-up below covers the second architecture. Other shells, operating systems, workstation keyboard hardware and GUI hosts remain unverified.

### Native ARM64 follow-up using the same proposed source

[Actual native ARM64 run47639401428](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47639401428), QA source `8b39e3d8f4fa30eda98c74ed565490f59b06cc6a`, passed on Ubuntu24.04 ARM64 with native Go1.26.3, Node22.23.5 and kernel `aarch64`. It built the same unchanged eight Go files at `4082176295fa4b34b15b1f617b4f90054dceb810`; their byte hashes match the original x64 proof. Native generation, ordinary `force_all` and optimized `release,force_all` builds, all required Go/man tests and the full custom golangci-lint2.15.0 suite passed.

Each ARM64 build passed the same28 completion/default-MCP assertions: exact197 dated identifiers, flags/limits/prefixes/files, actual installed extension routing, and author-required macro inventory and completion tools. Repeating them across CPU/build modes is not112 unique product features. The ARM64 run also passed17 Bash QA assertions with three actual Readline Tab cases and no out-of-context terminal warning, plus the original21 CLI and separate18 stdio assertions. Completion phases ran nonroot without an external network interface, never executed the poisoned extension launcher, and preserved caller files. Native removal of the actual test extension passed.

The tested CLI core is the published native x64/ARM64 implementation at `4f5806a001f4927361992c8a4847b991e4761ec7`; the QA commit adds test fixtures only. That CLI launches the immutable SDK's declared Node bin, with its own platform/integrity checks and paid execution disabled. The fixed client archive, original SDK sources, schema and locks are unchanged. The [CLI's own native public-main run](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47637729161) independently verified both architectures. The completer remains a pending proposal, not an official Carapace release or a claim about other shells/package-manager targets.

## Fees, inputs and removal

Suggestions are metadata, not real social data. The original free MIT client uses a dated 197-operation catalog, with its own archived schema hash; current provider inputs/prices may differ. The original preview path forces execution off and budget zero. That local guard is not an account-wide billing cap. Real data requires a separate provider account/key, prepaid access and explicit current-price/budget/execution approval in another integration. This completion example performs no provider, model or paid-data requests.

A suggested file name is not proof its JSON is valid. The existing CLI rejects malformed or incomplete inputs, arrays, unsafe file types and oversized parameter files. If you see no suggestions, first confirm your `carapace` executable is the reviewed proposed build, the extension is actually installed, and the shell registration exists; do not infer that the pending upstream PR has shipped.

For removal, close this test Bash process to remove its registration. Delete only the reviewed build checkout/binary you created. `gh extension remove socialmediascraper` removes the separate GitHub extension; a client cache created by a previous explicit setup remains separate. Normal Go build/download caches can remain. Leave unrelated completions, source checkouts, user configuration and caches alone.

Provider affiliation and Codex assistance are disclosed. The original [twenty dated guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md) provide scenario-specific context. Pending upstream review is not endorsement, a current official release or a generic search-ranking claim.
