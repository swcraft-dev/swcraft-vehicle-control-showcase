# SWCraft Vehicle Control Showcase

A synthetic vehicle-control software architecture built with
[SWCraft](https://github.com/swcraft-dev/swcraft) ([site](https://swcraft.tarandevich.org/)).
The model is plain YAML in git. The build turns it into AUTOSAR ARXML, diagrams and a requirements
trace. An AI assistant in VS Code can answer questions about the model and propose changes;
SWCraft checks each one, and nothing lands until you approve it.

[![A change the assistant proposed, waiting for review in VS Code: the exact delta, with Approve and Reject](.github/readme/review-a-proposed-change.png)](https://swcraft.tarandevich.org/)

*You asked the assistant for a change, SWCraft refused its first attempt, and the corrected change
waits for your decision.*

## Try it

You need VS Code and git; the chat also needs GitHub Copilot or Kiro. SWCraft installs once per machine
from one zip, under your user profile: no administrator rights, no Python, no Node.js. Download the
zip for your system from the SWCraft release that
[the install page](docs/guide/install-on-a-workstation.md) names (this project is pinned to that
release), unpack it, then:

**Windows** (PowerShell). Double-click `swcraft_install.cmd` in the unpacked folder, then open a new
terminal:

```powershell
git clone https://github.com/swcraft-dev/swcraft-vehicle-control-showcase.git
cd swcraft-vehicle-control-showcase
swcraft validate --project swcraft.yaml
code .
```

**macOS**. The archive is not signed, so clear the quarantine flag first:

```sh
xattr -dr com.apple.quarantine <unpacked folder>
(cd <unpacked folder> && ./swcraft_install.sh)
export PATH="$HOME/.swcraft/current/bin:$PATH"   # also add this line to your shell profile
git clone https://github.com/swcraft-dev/swcraft-vehicle-control-showcase.git
cd swcraft-vehicle-control-showcase
swcraft validate --project swcraft.yaml
code .   # or File → Open Folder… in VS Code
```

**Linux**:

```sh
(cd <unpacked folder> && ./swcraft_install.sh)
export PATH="$HOME/.swcraft/current/bin:$PATH"   # also add this line to your shell profile
git clone https://github.com/swcraft-dev/swcraft-vehicle-control-showcase.git
cd swcraft-vehicle-control-showcase
swcraft validate --project swcraft.yaml
code .
```

`swcraft validate` checks the model and writes `dist/model.arxml`. In VS Code, open the SWCraft view
and press *Model → Build* for the whole build: ARXML, diagrams and the requirements trace.

## What to look at

| | |
|---|---|
| **The story** | Brake thermal protection in a three-level vehicle: an ASIL safety goal split over two channels, down to tasks on a two-core processor. [Model tour](docs/guide/model-tour.md) |
| **Rejected changes** | Small edits to the model, each refused by the one rule it breaks. [demos/README.md](demos/README.md#rejected-changes) |
| **Requirements exchange** | A delivery of requirements imported, linked to the architecture from an AI assistant's proposals that a person approves, and published back to the authors' Sphinx-Needs site. [requirements-exchange.md](demos/requirements-exchange.md) |
| **Diagrams in VS Code** | Ctrl+click (Cmd+click on macOS) a drawn element to open its model file, and go back. [demos/README.md](demos/README.md#diagrams-in-vs-code) |
| **Test tables** | What a test team verifies, as tables, with a test team's review in every state. [test-tables.md](demos/test-tables.md) |
| **Chat with the model** | Ask about the model in GitHub Copilot or Kiro, get a change proposed, approve or reject it. [chat-with-the-model.md](demos/chat-with-the-model.md) |

The [model tour](docs/guide/model-tour.md) has the details: everything the model holds, how the
project is built and tested, and how the demo is released.

## Synthetic data

Everything here is synthetic. The safety levels are illustrative declarations that exercise
SWCraft's checks, not a safety concept.

## License

Apache License 2.0: [LICENSE](LICENSE) and [NOTICE](NOTICE). The requirements exchange's ready-made
sites and the presentation carry third-party code under its own licences, listed in
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md). The name "SWCraft" is not licensed.
