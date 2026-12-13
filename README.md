# ArchFlow

A lightweight, keyboard-first application launcher and productivity palette for Arch Linux and other Linux distributions running Wayland or X11.

ArchFlow is designed to stay out of the way: open it with a shortcut, type what you need, and launch an app or run a small action.

## Features

- Application search using installed `.desktop` entries (including localized names and categories).
- Keyboard navigation: Up/Down, Enter, Escape.
- Calculator expressions (safe arithmetic parser; no eval).
- Quick actions: open a terminal, file manager, browser, and power menu commands.
- Optional Hyprland-friendly launch command; works with other Wayland compositors and X11.
- TOML configuration with configurable hotkey integration documented separately.
- Low-dependency Python + GTK 4 + libadwaita UI.
- No background daemon, network connection, telemetry, accounts, or elevated privileges.

## Requirements

- Python 3.11+
- GTK 4 and PyGObject
- libadwaita (recommended)
- `python-pyxdg` (for .desktop parsing)
- `python` standard library

Arch packages:

```bash
sudo pacman -S --needed python gtk4 libadwaita python-gobject python-pyxdg
```

## Run from source

```bash
git clone https://github.com/tejastupe-coder/ArchFlow.git
cd ArchFlow
python -m archflow
```

For the first run, ArchFlow creates a config file at `~/.config/archflow/config.toml`.

## Install (PKGBUILD)

Review the PKGBUILD, then build with:

```bash
makepkg -si
```

## Keyboard shortcuts

| Key | Action |
|---|---|
| Type | Search apps or enter a calculation |
| Up / Down | Move through results |
| Enter | Launch selected result / calculate |
| Escape | Clear search, then close |
| Ctrl+Q | Quit |

## Configuration

See [config.example.toml](config.example.toml). The launcher reads:

`~/.config/archflow/config.toml`

## Hyprland example

Add this to your Hyprland config:

```ini
bind = SUPER, SPACE, exec, archflow
```

For other compositors, bind a shortcut to `archflow` using their settings.

## Project status

Early development. The first release focuses on a small, dependable launcher. System controls and clipboard history are intentionally not included yet; they need compositor-specific and security-conscious design.

## Safety notes

ArchFlow does not execute arbitrary shell text typed into the search field. Only configured quick actions are executable. Calculator input is parsed as arithmetic and never passed to Python's `eval`. Power actions are shown as explicit menu results and require selection.

## License

MIT. See [LICENSE](LICENSE).
