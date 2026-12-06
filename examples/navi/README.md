# Navi: six offline SocialMediaScraper planning commands

This original CC0 cheatsheet is an optional interface for the existing MIT [GitHub CLI extension](https://github.com/shisan12323/gh-socialmediascraper). It does not implement another SDK, enable execution, or include API credits. [SocialMediaScraper documentation](https://socialmediascraper.org/docs/) describes the separate paid data service.

Prerequisites: Linux x86-64 or ARM64, GitHub CLI, Node >=20, tar, Navi and its supported fzf finder. Install the existing extension and its fixed public client bundle first:

```sh
gh extension install https://github.com/shisan12323/gh-socialmediascraper --pin b6a502590191673158b41a89abf03b374d1d372a
gh socialmediascraper setup
```

The extension clone of the current repository includes this optional example. Point Navi at its `examples/navi` directory (or at your separately reviewed local copy of this directory):

```sh
git clone https://github.com/shisan12323/gh-socialmediascraper socialmediascraper-cli-source
git -C socialmediascraper-cli-source checkout --detach b6a502590191673158b41a89abf03b374d1d372a
navi --path ./socialmediascraper-cli-source/examples/navi --query 'Show CLI help' --best-match --print
navi --path ./socialmediascraper-cli-source/examples/navi
```

`--print` displays the selected shell snippet without executing it. The normal interactive command runs a snippet after the user selects it. The six entries provide help, setup, catalog search, input inspection, a labelled synthetic preview and a caller-owned JSON-file preview. Navi parses/interpolates the latter file argument; file paths containing spaces are quoted. Review interpolated shell commands before executing them. Do not put shell syntax or secrets into interactive file-path answers.

The synthetic entry uses `mktemp`, restricts cleanup to that new file, and returns plan metadata for `synthetic_navi`. It neither overwrites a user fixture nor returns real social data. The caller-file entry rejects arrays, invalid UTF-8/JSON, symlinks/FIFOs and files larger than 64 KiB through the existing CLI. Missing operation input is an error; there is no execution command. Inputs must match the dated 197-operation catalog; this is not live endpoint discovery.

Setup is the only required download here: a fixed public dependency bundle with hash/source checks. With the verified cache present, help/search/inspect/preview are local. The CLI forces execution off, budget zero, and filters child environment variables. Preview is not an account-wide billing cap. Separate live data access requires an account/key, prepaid access and explicit execution/current-price/budget approval in a separate integration. No provider, model or paid-data calls are included in this example or its tests.

The [actual native verification](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47626172471) at `3e1331f3d419cdaed28142347daa09a1ebb8b66a` passed 22 Navi assertions on Ubuntu 24.04 x86-64: Navi 2.24.0, fzf 0.44.1, Node 22.23.5 and GitHub CLI 2.106.0. It selected all six entries with the native parser/finder and ran them in a nonroot network namespace without a network interface. Synthetic/Unicode input, space-containing paths, temporary cleanup, untouched user files and invalid inputs passed. The original 21 CLI integration checkpoints and separate 18 stdio assertions passed again; repeated tests are not new unique product capabilities. The official Navi release API supplied no digest/signature; the actual 1,418,230-byte cloud download was recorded as SHA256 `f334047479241f7c8b48d091f4e814dcc798a51a74dfd04ee63cbf67e8c921ba`, not asserted independently signed. The `--path` suite did not test repository import; the separate print-only remote-import run below covers that route. Other operating systems and interactive terminal/widget UI remain unverified.

## Import through Navi's normal remote-repository route

To import a reviewed copy of this one sheet into Navi's default data directory, use its native command and choose **Yes** to import the repository's sheets:

```sh
navi --print repo add https://github.com/shisan12323/gh-socialmediascraper
navi --query 'Show CLI help' --best-match --print
```

Keep `--print` while reviewing: it displays the selected command instead of executing it. This command imports the current default branch, not an immutable release, so review the source first. The pinned local-checkout alternative above is reproducible. The repository contained only one `.cheat` file during verification; a future repository change could add more. The import copies the sheet into Navi's default data directory; it does not install the GitHub CLI extension or its client bundle.

[Actual public remote-import verification](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47633015906) used Navi 2.24.0 and fzf 0.44.1 on Ubuntu 24.04 x86-64. Native `navi repo add` copied exactly one sheet with SHA256 `3f563f14bc21eb8a251c71093301952ef7cc53ac548c4ed16bb9ccc4384744b6`. All six plans were then found from the default data directory without `--path`, inside a nonroot empty-network namespace; a Unicode/space-containing caller path was preserved. A poisoned `gh` execution sentinel remained untouched. The cloud test used fzf's standard `FZF_DEFAULT_OPTS=--filter Yes` to answer the ordinary import choice without a terminal, not an interactive UI test. No selected plan or paid-data call was executed. The first attempt incorrectly used a snippet-only finder override for the import prompt and failed with a nonterminal `ioctl` error; that failure remains in the run history.

The observed imported file was `navi/cheats/shisan12323__gh-socialmediascraper/examples__navi__socialmediascraper.cheat` under the isolated XDG data root. To remove it, first locate your own Navi data directory, review that exact imported file, and delete only the copy you created. Do not remove unrelated cheatsheets or user configuration. This source import is not registration as a featured repository or approval of the pending upstream proposal.

## Native x64 and ARM64 follow-up

[Actual native six-command run47638804785](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47638804785), source `b6a502590191673158b41a89abf03b374d1d372a`, passed the same22 Navi assertions separately on Ubuntu24.04 x64 and ARM64 with native Navi2.24.0/fzf0.44.1/Node22.23.5. Both runs selected and actually executed all six existing planning commands nonroot with no external network interface, including Unicode-space file paths, synthetic parameters, safe temporary cleanup and invalid inputs. The same original21 CLI checkpoints and separate18 stdio assertions also passed per architecture. These repetitions are not44 new Navi features or a live provider contract test. Only the sheet's prerequisite comment changed; its six command bodies, the fixed client archive/schema/locks and paid-execution boundaries remain unchanged.

[Current public remote-import run47640190438](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47640190438), QA source `fded247c29b0782bc96bdc42db99efbc037319db`, then verified normal `navi --print repo add` on both native CPUs. Exactly one current sheet was copied with SHA256 `d16d44c5a4c3012c0066038a6cfdfa49e8535976de2cf9c99b11cc6742c697fe`; all six plans were found from the default data directory without `--path` in an empty-network namespace. A poisoned `gh` sentinel proved no printed command was executed during import/discovery. The test used fzf's public `FZF_DEFAULT_OPTS=--filter Yes` to answer the ordinary source-import choice; an interactive terminal/widget UI is still not claimed tested.

The native ARM64 tool was the official `navi-v2.24.0-aarch64-unknown-linux-gnu.tar.gz` asset,1,234,121bytes, observed SHA256 `de99e69906a0e06ffd30a329645e15f9e96a6b42c49eaac8baccac9bc314768a`. The x64 asset/hash above was reused. The official release API supplies no independent digest/signature for these old assets; hashes identify the actual HTTPS downloads and were pinned for the import follow-up, not presented as independent signature verification. Positive architecture checks used actual kernel/Node identities; no emulation or architecture override was used.

The updated extension uses the immutable package's declared Node bin after its own Linux/Node/integrity checks. The archive's extra historical proto launcher remains unchanged and x64-only; it is not the command invoked by the current extension. Archive version0.1.1, protocol serverInfo0.1.0 and dated197-operation metadata remain distinct. This is source import plus a tested offline interface, not an official featured repository, merged cheatsheet or free data service.

For removal, delete only a local cheatsheet copy you created. `gh extension remove socialmediascraper` removes the extension, but its separate client cache remains. No user shell profile or global HOME change is required. See the [twenty dated guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md) for operation-specific context. Provider affiliation and Codex assistance are disclosed; there is no official Navi endorsement or merged-list claim.
