# AI Hooks

Currently, a python package to provide hooks for AI tooling for certain behaviors.
Future scope is a one-stop shop for working with agents.
Mainly to work with AI coding projects with nix, as it's my personal use case.

Right now, the following is planned to be implemented.

- [*] Preferred python package management
- [ ] Preferred node package management
- [ ] Dev environment templates to be provided (devShells).
- [ ] Containarization and isolation for running agents using nix.

# Usage

Detailed documents are generated in the `docs/` folder.

## Hooks

Provided are hooks to harness agents.

### Claude

Edit your settings.json to include the hooks; here is a section of mine.

```~/.claude/settings.json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "hooks": {
    "Notification": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": ["ai-hooks --agent=claude uv pre-tool-use"],
            "timeout": 10
          }
        ]
      }
    ],
    "PostToolUse": [],
    "PreToolUse": [
      {
        "matcher": "Bash|Run",
        "hooks": [
          {
            "type": "command",
            "command": ["ai-hooks --agent=claude uv notification"],
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

If using nix, I recommend providing this flake to your home-manager,
and configuring claude's settings through home-manager.
That way, you can provide `ai-hooks` binary from the package output.

```nix
# Claude hooks specification
{inputs, pkgs, ...}: let
    hookPkgs = inputs.ai-hooks.packages.${pkgs.stdenv.hostPlatform.system}.default;
    hookCmd = "${hookPkgs}/bin/ai-hooks";
in {
  # Claude code config
  programs.claude-code.settings.hooks = {
    PreToolUse = [
      {
        matcher = "Bash|Run";
        description = "Block python package managers besides uv";
        hooks = [
          {
            type = "command";
            command = "${hookCmd} --agent=claude uv pre-tool-use";
            timeout = 10;
          }
        ];
      }
    ];
    Notification = [
      {
        matcher = "";
        description = "Reminds to use uv for python";
        hooks = [
          {
            type = "command";
            command = "${hookCmd} --agent=claude uv notification";
            timeout = 10;
          }
        ];
      }
    ];
  };
}
```

# Disclaimer

Coded with AI, overseen by human.
