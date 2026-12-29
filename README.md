<p align="center"><img src="assets/naga-cobra.png" alt="Naga Codex cobra logo" width="220"></p>

<h1 align="center">Naga Codex Pilot</h1>

<p align="center">
  <img alt="macOS 14+" src="https://img.shields.io/badge/macOS-14%2B-000?logo=apple">
  <img alt="Apple silicon" src="https://img.shields.io/badge/Apple%20silicon-arm64-555">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white">
  <img alt="Licence: MIT" src="https://img.shields.io/badge/licence-MIT-2ee59d">
</p>

<p align="center"><a href="https://nagacodex.cloud">nagacodex.cloud</a></p>

**Talk to your Mac and it gets things done.** Naga Codex Pilot is an open-source desktop agent. Tell it
what you want by voice or text; it watches the screen and works the mouse and keyboard to do it, or
draws on screen to show you how.

- **Your model, your choice:** your Claude or ChatGPT plan, an API key, or a local model.
- **Voice on your Mac:** download a speech model and your audio stays local.
- **Four modes:** Dry-run (plan only), Guide (show me), Background (do it, pointer stays put), Drive.
- **Stop any time:** press Esc twice.

> **Status:** early preview, built in Hamburg. No signed release yet, so build from source. Expect rough
> edges, and watch it while it works. The command line and Python package still use the `openskydive` name.

## Quick start

Needs macOS 14+ on Apple silicon, Swift 6 and Python 3.11+ (or `uv`).

```sh
make app       # brain in .venv plus the app bundle
make demo      # scripted dry run, no key needed
make doctor    # what is missing, in plain words
make dmg       # disk image in dist/
```

## First run

1. Open `NagaCodex.app`. It adds a Dock icon and a menu-bar icon.
2. Allow **Screen Recording**, **Accessibility** and the **Microphone** when macOS asks, then quit and reopen.
3. Pick a model in Settings, Models.
4. For on-device voice, open Settings, Voice and download a speech model.

Ad-hoc signed builds lose these permissions after each rebuild.

## Bring your own model

| You have | Use |
|---|---|
| A ChatGPT plan | `chatgpt:` (your signed-in Codex CLI) |
| A Claude plan | `claudecode:` (your signed-in Claude Code CLI) |
| An API key | `openai:`, `anthropic:`, `gemini:`, `openrouter:`, `deepseek:` |
| Punani | `punani:` (your signed-in [Punani](https://punani.agency/) CLI, with a model that reads images) |
| A local model | `ollama:`, `lmstudio:`, `vllm:`, `rapid-mlx:` or any OpenAI-compatible server |

## How it works

1. Downscaled screenshots and your request go to the planner model.
2. The planner writes one command per line.
3. Every line passes a safety gate before it runs on your machine.
4. Fresh frames come back, until the task is done.

Guide mode draws on screen to show you where to click. `openskydive mcp` lets other agents use it.

## Safety

- The command line is dry-run unless you pass `--live` and confirm.
- Press **Esc twice** to stop. Touching the mouse or keyboard pauses it.
- It asks before anything hard to undo: sending, deleting, paying, entering credentials.
- Password fields are never read or sent.
- No telemetry. Screen frames go only to the model provider you choose.

It can control your whole account, so try it on a spare Mac or a separate user account first.

## Privacy

See [PRIVACY.md](PRIVACY.md): what leaves your Mac, what is stored and how to delete it.

## Layout

| Path | Contents |
|---|---|
| `src/openskydive/` | Python brain: planner, providers, safety gate, voice, MCP server |
| `app/` | macOS app (SwiftUI) |
| `clients/` | Windows and Linux clients (Rust) |
| `protocol/` | Wire protocol between brain and clients |
| `scripts/` | Build and install helpers |
| `tests/` | Python test suite (`make test`) |

## Credits

Based on [Open Skydive](https://github.com/Anil-matcha/open-skydive), itself built on
[Freefall](https://github.com/walidboulanouar/freefall). MIT licence, see [LICENSE](LICENSE).
