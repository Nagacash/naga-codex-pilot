# Privacy

Naga Codex Pilot runs on your Mac. The project has no server, account or telemetry.

## What leaves your Mac

When you ask for something, your request, screenshots and app text go to the model provider you choose
(Claude, OpenAI, Google, OpenRouter, Punani's configured provider and so on). Their privacy terms apply,
and they may be outside the EU. Free models may log what you send or train on it. A local model
(`ollama:`, `lmstudio:`) keeps screens on your Mac.

Voice stays on your Mac when an on-device speech model is selected. With "Cloud" speech, audio goes to the
speech provider. Downloading a speech model contacts Hugging Face.

Private mode sends only the windows of one app you pick.

## What is stored on your Mac

| Data | Where | How to remove |
|---|---|---|
| Task history, last 200 tasks | `~/Library/Application Support/NagaCodex/history.json` | History window, Delete all history |
| Speech models | `~/Library/Application Support/NagaCodex/models` | Settings, Voice, Remove |
| Memory, if you turn it on | `~/.openskydive` | Delete the folder |
| Session logs, if you turn them on | `runs/` | Delete the folder |
| API keys entered in the app | macOS Keychain | Keychain Access |

To remove everything, delete the folders above, the app, and its Keychain entries.

## Your rights under GDPR

The data above stays under your control on your Mac. For data sent to a model provider, ask that provider
for access or deletion.

## Contact

Responsible: Maurice Holda, Naga Codex, Hamburg. Email: maurice@nagacodex.cloud.
[Impressum](https://www.nagacodex.cloud/impressum.html) and
[website privacy policy](https://www.nagacodex.cloud/datenschutz.html).

Report security problems as described in [SECURITY.md](SECURITY.md).

This notice describes what the software does. It is not legal advice.
