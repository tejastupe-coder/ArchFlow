# ArchFlow

**A lightweight, keyboard-first application launcher for Arch Linux and other Linux desktops.**

ArchFlow opens a compact GTK 4 / libadwaita palette. Search installed applications, trigger useful desktop actions, or calculate arithmetic expressions without reaching for a terminal.

## Features

- Search installed `.desktop` applications, including localized names, descriptions and categories.
- Cached desktop-entry discovery for responsive typing.
- Keyboard navigation: Up/Down, Enter, Escape and Ctrl+Q.
- Calculator with a restricted arithmetic parser. It never uses Python `eval`.
- Quick actions for a terminal, file manager, browser, lock, suspend, reboot, shutdown and logout.
- Automatic detection of common terminal and file-manager applications.
- TOML configuration in `~/.config/archflow/config.toml`.
- Dark, light and system color schemes.
- Works on Wayland and X11. Hyprland users can bind a shortcut to it.
- No daemon, network requests, telemetry, account system or root privileges.

## Install on Arch Linux

Install the system dependencies:

```bash
sudo pacman -S --needed gtk4 libadwaita python python-gobject python-pyxdg xdg-utils
```

Clone the project and build the package:

```bash
git clone https://github.com/tejastupe-coder/ArchFlow.git
cd ArchFlow
makepkg -si
```

Or run directly from source:

```bash
python -m archflow
```

## Hyprland shortcut

Add this to `~/.config/hypr/hyprland.conf`:

```ini
bind = SUPER, SPACE, exec, archflow
```

Reload Hyprland with `hyprctl reload`, then press Super + Space.

For other compositors, create a keyboard shortcut that runs `archflow`.

## Search examples

| Input | Result |
|---|---|
| `firefox` | Matching installed applications |
| `terminal` | Opens the detected terminal |
| `files` | Opens the detected file manager |
| `browser` | Opens the default browser |
| `lock` | Locks the session |
| `suspend` | Suspends the machine |
| `reboot` | Reboots after selection |
| `12 * (8 + 2)` | Calculates and copies `120` |

The calculator supports numbers, parentheses, addition, subtraction, multiplication, division, floor division, modulo and small integer powers. It rejects names, function calls and arbitrary Python expressions.

## Configuration

ArchFlow creates a default config on first launch. See [config.example.toml](config.example.toml) for all supported options.

Set `terminal` or `file_manager` to `auto` to detect an installed application, or provide a command explicitly. Commands are split into arguments and started without a shell.

## Development

Run the unit tests:

```bash
python -m unittest discover -s tests -v
```

Required Python packages: `PyGObject` and `pyxdg`. GTK 4 and libadwaita system libraries are also required to launch the graphical application.

## Project status

Early development (0.1.0). The initial release focuses on dependable app search and quick actions. Clipboard history, plugin support and system monitoring are not included yet.

## License

MIT. See [LICENSE](LICENSE).
