from __future__ import annotations

import sys
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, Gtk

from .config import load_config
from .search import search


class ArchFlowWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="ArchFlow")
        self.config = load_config()
        self.set_default_size(620, 440)
        self.set_resizable(False)
        self.set_decorated(False)
        self.add_css_class("archflow-window")

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        root.set_margin_top(20)
        root.set_margin_bottom(16)
        root.set_margin_start(20)
        root.set_margin_end(20)
        self.set_content(root)

        heading = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        title = Gtk.Label(label="ArchFlow")
        title.add_css_class("title-2")
        title.set_xalign(0)
        subtitle = Gtk.Label(label="Find apps. Do things.")
        subtitle.add_css_class("dim-label")
        subtitle.set_xalign(0)
        heading.append(title)
        heading.append(subtitle)
        root.append(heading)

        self.entry = Gtk.SearchEntry()
        self.entry.set_placeholder_text("Search apps, quick actions or calculate…")
        self.entry.add_css_class("archflow-search")
        root.append(self.entry)

        self.listbox = Gtk.ListBox()
        self.listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.listbox.set_activate_on_single_click(True)
        self.listbox.add_css_class("boxed-list")
        self.listbox.connect("row-activated", self.activate_row)
        scroller = Gtk.ScrolledWindow()
        scroller.set_vexpand(True)
        scroller.set_child(self.listbox)
        root.append(scroller)

        footer = Gtk.Label(label="↑ ↓ navigate   ·   Enter launch   ·   Esc close   ·   Ctrl+Q quit")
        footer.add_css_class("dim-label")
        footer.set_xalign(0)
        root.append(footer)

        self.results = []
        self.entry.connect("search-changed", self.on_search_changed)
        self.entry.connect("activate", self.on_activate)

        key = Gtk.EventControllerKey()
        key.connect("key-pressed", self.on_key_pressed)
        self.add_controller(key)
        self.apply_theme()
        self.populate("")

    def apply_theme(self):
        manager = Adw.StyleManager.get_default()
        theme = self.config["general"]["theme"]
        if theme == "dark":
            manager.set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        elif theme == "light":
            manager.set_color_scheme(Adw.ColorScheme.FORCE_LIGHT)
        else:
            manager.set_color_scheme(Adw.ColorScheme.DEFAULT)

    def on_key_pressed(self, _controller, keyval, _keycode, state):
        if keyval == Gdk.KEY_Escape:
            if self.entry.get_text():
                self.entry.set_text("")
            else:
                self.close()
            return True
        if keyval == Gdk.KEY_q and state & Gdk.ModifierType.CONTROL_MASK:
            self.close()
            return True
        if keyval == Gdk.KEY_Down:
            self.move_selection(1)
            return True
        if keyval == Gdk.KEY_Up:
            self.move_selection(-1)
            return True
        return False

    def move_selection(self, delta):
        if not self.results:
            return
        row = self.listbox.get_selected_row()
        index = row.get_index() if row else -1
        index = max(0, min(len(self.results) - 1, index + delta))
        self.listbox.select_row(self.listbox.get_row_at_index(index))

    def on_search_changed(self, *_):
        self.populate(self.entry.get_text())

    def populate(self, query):
        child = self.listbox.get_first_child()
        while child:
            nxt = child.get_next_sibling()
            self.listbox.remove(child)
            child = nxt

        self.results = search(query, self.config)
        for result in self.results:
            row = Gtk.ListBoxRow()
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            box.set_margin_top(9)
            box.set_margin_bottom(9)
            box.set_margin_start(10)
            box.set_margin_end(10)

            image = Gtk.Image.new_from_icon_name(result.icon_name)
            image.set_pixel_size(24)
            text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            name = Gtk.Label(label=result.title)
            name.set_xalign(0)
            name.add_css_class("heading")
            detail = Gtk.Label(label=result.subtitle)
            detail.set_xalign(0)
            detail.add_css_class("dim-label")
            detail.set_ellipsize(3)
            text_box.append(name)
            text_box.append(detail)
            box.append(image)
            box.append(text_box)
            row.set_child(box)
            self.listbox.append(row)

        if self.results:
            self.listbox.select_row(self.listbox.get_row_at_index(0))

    def activate_row(self, _listbox, row):
        index = row.get_index()
        if 0 <= index < len(self.results):
            try:
                self.results[index].action()
            except Exception as exc:
                print(f"ArchFlow: action failed: {exc}", file=sys.stderr)
        self.close()

    def on_activate(self, *_):
        row = self.listbox.get_selected_row()
        if row is not None:
            self.activate_row(self.listbox, row)
        elif self.results:
            try:
                self.results[0].action()
            except Exception as exc:
                print(f"ArchFlow: action failed: {exc}", file=sys.stderr)
            self.close()


class ArchFlowApplication(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id="io.github.tejastupe_coder.ArchFlow",
            flags=Gio.ApplicationFlags.DEFAULT_FLAGS,
        )
        self.connect("activate", self.on_activate)

    def on_activate(self, app):
        window = ArchFlowWindow(app)
        window.present()
        window.entry.grab_focus()


def main():
    app = ArchFlowApplication()
    raise SystemExit(app.run(sys.argv))
