from __future__ import annotations

import ast
import operator
import shutil
from dataclasses import dataclass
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


def _desktop_dirs() -> list[Path]:
    home_data = Path.home() / ".local/share"
    data_home = Path.home() / ".local/share"
    dirs = [data_home / "applications"]
    for raw in ("/usr/local/share", "/usr/share"):
        dirs.append(Path(raw) / "applications")
    xdg_data_dirs = __import__("os").environ.get("XDG_DATA_DIRS", "/usr/local/share:/usr/share")
    dirs.extend(Path(p) / "applications" for p in xdg_data_dirs.split(":") if p)
    # Preserve order while removing duplicates.
    return list(dict.fromkeys(p for p in dirs if p.is_dir()))


def _launch_desktop(path: Path) -> Callable[[], None]:
    def launch() -> None:
        entry = DesktopEntry(str(path))
        entry.launch()
    return launch


def app_results(query: str) -> list[Result]:
    found: list[Result] = []
    needle = query.casefold().strip()
    seen: set[str] = set()
    for directory in _desktop_dirs():
        for path in directory.rglob("*.desktop"):
            try:
                entry = DesktopEntry(str(path))
                if entry.getHidden() or entry.getNoDisplay():
                    continue
                name = entry.getName() or path.stem
                key = (entry.getFileName() or str(path))
                if key in seen:
                    continue
                seen.add(key)
                comment = entry.getComment() or entry.getGenericName() or "Application"
                categories = entry.getCategories() or []
                haystack = " ".join([name, comment, " ".join(categories)]).casefold()
                if needle and needle not in haystack:
                    continue
                found.append(Result(name, comment, "Application", _launch_desktop(path),
                                    entry.getIcon() or "application-x-executable"))
            except (ParsingError, OSError, ValueError):
                continue
    return found


_ALLOWED_BINARIES = {
    "add": operator.add, "sub": operator.sub, "mul": operator.mul,
    "div": operator.truediv, "floordiv": operator.floordiv,
    "mod": operator.mod, "pow": operator.pow,
    "pos": operator.pos, "neg": operator.neg,
}


def calculate(expression: str) -> str | None:
    expression = expression.strip()
    if not expression or len(expression) > 80:
        return None
    try:
        node = ast.parse(expression, mode="eval").body
        value = _eval_node(node)
        if isinstance(value, float) and (not value == value or abs(value) == float("inf")):
            return None
        if isinstance(value, (int, float)) and abs(value) > 10**15:
            return None
        return str(value)
    except (SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError, RecursionError):
        return None


def _eval_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.BinOp):
        left, right = _eval_node(node.left), _eval_node(node.right)
        if abs(right) > 10**8 or abs(left) > 10**8:
            raise ValueError("operand too large")
        if isinstance(node.op, ast.Add): return left + right
        if isinstance(node.op, ast.Sub): return left - right
        if isinstance(node.op, ast.Mult): return left * right
        if isinstance(node.op, ast.Div): return left / right
        if isinstance(node.op, ast.FloorDiv): return left // right
        if isinstance(node.op, ast.Mod): return left % right
        if isinstance(node.op, ast.Pow) and abs(right) <= 8: return left ** right
        raise ValueError("operator not allowed")
    if isinstance(node, ast.UnaryOp):
        if isinstance(node.op, ast.UAdd): return +_eval_node(node.operand)
        if isinstance(node.op, ast.USub): return -_eval_node(node.operand)
    raise ValueError("expression not allowed")


def quick_results(query: str, config: dict) -> list[Result]:
    q = query.strip().casefold()
    if not q:
        return []
    results: list[Result] = []
    shortcuts = {
        "terminal": ("Open terminal", config["commands"]["terminal"]),
        "files": ("Open file manager", config["commands"]["file_manager"]),
        "browser": ("Open browser", config["commands"]["browser"]),
    }
    for key, (title, command) in shortcuts.items():
        if key.startswith(q) or q in title.casefold():
            executable = command.split()[0] if command else ""
            if executable and shutil.which(executable):
                results.append(Result(title, command, "Quick action",
                                      lambda c=command: __import__("subprocess").Popen(c.split()),
                                      "utilities-terminal" if key == "terminal" else "system-file-manager"))
    for key, title in [("lock", "Lock screen"), ("suspend", "Suspend"), ("reboot", "Reboot"), ("shutdown", "Shut down"), ("logout", "Log out")]:
        if key.startswith(q):
            command = config["power"].get(key, "")
            if command:
                import os, subprocess
                expanded = command.replace("$USER", os.environ.get("USER", ""))
                results.append(Result(title, "System action · confirm by selecting", "System",
                                      lambda c=expanded: subprocess.Popen(c.split()),
                                      "system-shutdown"))
    return results


def search(query: str, config: dict) -> list[Result]:
    query = query.strip()
    if not query:
        return []
    results = quick_results(query, config)
    if not results:
        results = app_results(query)
    if not results:
        value = calculate(query)
        if value is not None:
            results = [Result(value, "Calculator result · press Enter to copy", "Calculator",
                              lambda v=value: __import__("subprocess").run(["wl-copy"], input=v, text=True)
                              if shutil.which("wl-copy") else None,
                              "accessories-calculator")]
    return results[:config["general"]["max_results"]]
