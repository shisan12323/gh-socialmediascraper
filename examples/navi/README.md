# Navi: six offline SocialMediaScraper planning commands

This original CC0 cheatsheet is an optional interface for the existing MIT [GitHub CLI extension](https://github.com/shisan12323/gh-socialmediascraper). It does not implement another SDK, enable execution, or include API credits. [SocialMediaScraper documentation](https://socialmediascraper.org/docs/) describes the separate paid data service.

Prerequisites: Linux x86-64, GitHub CLI, Node >=20, tar, Navi and its supported fzf finder. Install the existing extension and its fixed public client bundle first:

```sh
gh extension install https://github.com/shisan12323/gh-socialmediascraper --pin 3e1331f3d419cdaed28142347daa09a1ebb8b66a
gh socialmediascraper setup
```

The extension clone of the current repository includes this optional example. Point Navi at its `examples/navi` directory (or at your separately reviewed local copy of this directory):

```sh
git clone https://github.com/shisan12323/gh-socialmediascraper socialmediascraper-cli-source
git -C socialmediascraper-cli-source checkout --detach 3e1331f3d419cdaed28142347daa09a1ebb8b66a
navi --path ./socialmediascraper-cli-source/examples/navi --query 'Show CLI help' --best-match --print
navi --path ./socialmediascraper-cli-source/examples/navi
```

`--print` displays the selected shell snippet without executing it. The normal interactive command runs a snippet after the user selects it. The six entries provide help, setup, catalog search, input inspection, a labelled synthetic preview and a caller-owned JSON-file preview. Navi parses/interpolates the latter file argument; file paths containing spaces are quoted. Review interpolated shell commands before executing them. Do not put shell syntax or secrets into interactive file-path answers.

The synthetic entry uses `mktemp`, restricts cleanup to that new file, and returns plan metadata for `synthetic_navi`. It neither overwrites a user fixture nor returns real social data. The caller-file entry rejects arrays, invalid UTF-8/JSON, symlinks/FIFOs and files larger than 64 KiB through the existing CLI. Missing operation input is an error; there is no execution command. Inputs must match the dated 197-operation catalog; this is not live endpoint discovery.

Setup is the only required download here: a fixed public dependency bundle with hash/source checks. With the verified cache present, help/search/inspect/preview are local. The CLI forces execution off, budget zero, and filters child environment variables. Preview is not an account-wide billing cap. Separate live data access requires an account/key, prepaid access and explicit execution/current-price/budget approval in a separate integration. No provider, model or paid-data calls are included in this example or its tests.

The [actual native verification](https://github.com/shisan12323/gh-socialmediascraper/actions/runs/47626172471) at `3e1331f3d419cdaed28142347daa09a1ebb8b66a` passed 22 Navi assertions on Ubuntu 24.04 x86-64: Navi 2.24.0, fzf 0.44.1, Node 22.23.5 and GitHub CLI 2.106.0. It selected all six entries with the native parser/finder and ran them in a nonroot network namespace without a network interface. Synthetic/Unicode input, space-containing paths, temporary cleanup, untouched user files and invalid inputs passed. The original 21 CLI integration checkpoints and separate 18 stdio assertions passed again; repeated tests are not new unique product capabilities. The official Navi release API supplied no digest/signature; the actual 1,418,230-byte cloud download was recorded as SHA256 `f334047479241f7c8b48d091f4e814dcc798a51a74dfd04ee63cbf67e8c921ba`, not asserted independently signed. The standard `navi repo add` interactive import and other operating systems are not verified by the `--path` test.

For removal, delete only a local cheatsheet copy you created. `gh extension remove socialmediascraper` removes the extension, but its separate client cache remains. No user shell profile or global HOME change is required. See the [twenty dated guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md) for operation-specific context. Provider affiliation and Codex assistance are disclosed; there is no official Navi endorsement or merged-list claim.
