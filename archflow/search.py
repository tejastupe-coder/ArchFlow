from __future__ import annotations

import ast
from dataclasses import replace
import os
import shlex
import shutil
import subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Callable

from xdg.DesktopEntry import DesktopEntry
from xdg.Exceptions import ParsingError


@dataclass(frozen=True)
class Result:
    title: str
    subtitle: str
    kind: str
    action: Callable[[], None]
    icon_name: str = "application-x-executable"
    search_text: str = ""


def _desktop_dirs() -> list[Path]:
    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    data_dirs = os.environ.get("XDG_DATA_DIRS", "/usr/local/share:/usr/share")
    candidates = [data_home / "applications"]
    candidates.extend(Path(p) / "applications" for p in data_dirs.split(":") if p)
    return list(dict.fromkeys(path for path in candidates if path.is_dir()))


def _launch_desktop(path: Path) -> Callable[[], None]:
    def launch() -> None:
        # Gio parses Exec field codes and launches the desktop entry correctly.
        from gi.repository import Gio
        app_info = Gio.DesktopAppInfo.new_from_filename(str(path))
        if app_info is None:
            raise RuntimeError(f"Could not load desktop entry: {path}")
        if not app_info.launch([], None):
            raise RuntimeError(f"Could not launch: {path}")
    return launch


@lru_cache(maxsize=1)
def _all_app_results() -> tuple[Result, ...]:
    found: list[Result] = []
    seen_ids: set[str] = set()

    # XDG data directories are ordered by precedence: user entries come first.
    for directory in _desktop_dirs():
        for path in sorted(directory.rglob("*.desktop")):
            try:
                entry = DesktopEntry(str(path))
                if entry.getType() != "Application" or entry.getHidden() or entry.getNoDisplay():
                    continue

                desktop_id = str(path.relative_to(directory)).replace("/", "-")
                if desktop_id in seen_ids:
                    continue
                seen_ids.add(desktop_id)

                try_exec = entry.getTryExec()
                if try_exec and not shutil.which(try_exec):
                    continue

                name = entry.getName() or path.stem
                comment = entry.getComment() or entry.getGenericName() or "Application"
                categories = entry.getCategories() or []
                found.append(Result(
                    name,
                    comment,
                    "Application",
                    _launch_desktop(path),
                    entry.getIcon() or "application-x-executable",
                    " ".join(categories),
                ))
            except (ParsingError, OSError, ValueError, TypeError):
                continue

    return tuple(sorted(found, key=lambda item: item.title.casefold()))


def app_results(query: str) -> list[Result]:
    needle = query.casefold().strip()
    if not needle:
        return list(_all_app_results())
    return [
        result for result in _all_app_results()
        if needle in f"{result.title} {result.subtitle} {result.search_text}".casefold()
    ]


def calculate(expression: str) -> str | None:
    expression = expression.strip()
    if not expression or len(expression) > 80:
        return None
    try:
        value = _eval_node(ast.parse(expression, mode="eval").body)
        if isinstance(value, float) and (value != value or abs(value) == float("inf")):
            return None
        if isinstance(value, (int, float)) and abs(value) > 10**15:
            return None
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return format(value, ".12g") if isinstance(value, float) else str(value)
    except (SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError, RecursionError):
        return None


def _eval_node(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("number expected")
        if abs(node.value) > 10**8:
            raise ValueError("number too large")
        return node.value

    if isinstance(node, ast.UnaryOp):
        value = _eval_node(node.operand)
        if isinstance(node.op, ast.UAdd):
            return value
        if isinstance(node.op, ast.USub):
            return -value
        raise ValueError("operator not allowed")

    if isinstance(node, ast.BinOp):
        left, right = _eval_node(node.left), _eval_node(node.right)
        if isinstance(node.op, ast.Add):
            result = left + right
        elif isinstance(node.op, ast.Sub):
            result = left - right
        elif isinstance(node.op, ast.Mult):
            result = left * right
        elif isinstance(node.op, ast.Div):
            result = left / right
        elif isinstance(node.op, ast.FloorDiv):
            result = left // right
        elif isinstance(node.op, ast.Mod):
            result = left % right
        elif isinstance(node.op, ast.Pow) and abs(right) <= 8:
            result = left ** right
        else:
            raise ValueError("operator not allowed")
        if isinstance(result, (int, float)) and abs(result) > 10**15:
            raise ValueError("result too large")
        return result

    raise ValueError("expression not allowed")


def _command_action(command: str, extra_args: tuple[str, ...] = ()) -> Callable[[], None] | None:
    try:
        argv = shlex.split(command)
    except ValueError:
        return None
    if not argv or not shutil.which(argv[0]):
        return None

    def run() -> None:
        subprocess.Popen([*argv, *extra_args], start_new_session=True)

    return run


def _first_available(candidates: tuple[str, ...]) -> str | None:
    for candidate in candidates:
        if shutil.which(candidate):
            return candidate
    return None


def _matches(query: str, *aliases: str) -> bool:
    return any(alias.casefold().startswith(query) for alias in aliases)


def _copy_text(value: str) -> None:
    if shutil.which("wl-copy"):
        try:
            subprocess.run(["wl-copy"], input=value, text=True, check=True)
            return
        except (OSError, subprocess.CalledProcessError):
            pass
    # GTK's clipboard works on both Wayland and X11 when wl-copy is absent.
    from gi.repository import Gdk
    display = Gdk.Display.get_default()
    if display is not None:
        display.get_clipboard().set(value)


def quick_results(query: str, config: dict) -> list[Result]:
    q = query.strip().casefold()
    if not q:
        return []

    results: list[Result] = []
    commands = config["commands"]

    if _matches(q, "terminal", "open terminal"):
        terminal = commands.get("terminal", "auto")
        if terminal == "auto":
            terminal = _first_available((
                "foot", "kitty", "alacritty", "wezterm", "konsole",
                "gnome-terminal", "xfce4-terminal", "xterm",
            )) or ""
        action = _command_action(terminal)
        if action:
            results.append(Result("Open terminal", terminal, "Quick action", action, "utilities-terminal"))

    if _matches(q, "files", "file manager", "open files"):
        manager = commands.get("file_manager", "auto")
        if manager == "auto":
            manager = _first_available(("dolphin", "thunar", "nautilus", "nemo", "pcmanfm", "xdg-open")) or ""
        extra = (str(Path.home()),) if manager == "xdg-open" else ()
        action = _command_action(manager, extra)
        if action:
            results.append(Result("Open file manager", manager, "Quick action", action, "system-file-manager"))

    if _matches(q, "browser", "open browser"):
        action = _command_action(commands.get("browser", "xdg-open"), ("https://duckduckgo.com",))
        if action:
            results.append(Result("Open browser", "Default web browser", "Quick action", action, "web-browser"))

    power_actions = (
        ("lock", "Lock screen", "system-lock-screen"),
        ("suspend", "Suspend", "system-suspend"),
        ("reboot", "Reboot", "system-reboot"),
        ("shutdown", "Shut down", "system-shutdown"),
        ("logout", "Log out", "system-log-out"),
    )
    for key, title, icon in power_actions:
        if key.startswith(q):
            command = config["power"].get(key, "")
            try:
                argv = shlex.split(command.replace("$USER", os.environ.get("USER", "")))
            except ValueError:
                continue
            if argv and shutil.which(argv[0]):
                results.append(Result(
                    title, "System action · press Enter to run", "System",
                    lambda args=argv: subprocess.Popen(args, start_new_session=True), icon,
                ))
    return results


def search(query: str, config: dict) -> list[Result]:
    query = query.strip()
    results = quick_results(query, config)
    apps = app_results(query)
    if config["general"].get("show_categories", True):
        apps = [
            replace(item, subtitle=f"{item.subtitle} · {item.search_text}" if item.search_text else item.subtitle)
            for item in apps
        ]
    results.extend(apps)
    if not results and query:
        value = calculate(query)
        if value is not None:
            results.append(Result(
                value,
                "Calculator result · press Enter to copy",
                "Calculator",
                lambda v=value: _copy_text(v),
                "accessories-calculator",
            ))
    return results[:config["general"]["max_results"]]
