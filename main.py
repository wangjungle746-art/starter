import gi
import os
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gio, Gdk

def get_app_list():
    return Gio.AppInfo.get_all()

class RofiWindow(Gtk.ApplicationWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.set_decorated(False)
        self.set_default_size(800, 600)

        # ListBox 作为主容器
        self.listbox = Gtk.ListBox()
        self.listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.listbox.set_name("app_list")

        # Entry 作为第一行
        entry_row = Gtk.ListBoxRow()
        self.entry = Gtk.Entry()
        self.entry.set_placeholder_text("搜索应用...")
        self.entry.set_name("search_entry")
        self.entry.connect("changed", self.handle_entry_changed)
        entry_row.set_child(self.entry)
        self.listbox.append(entry_row)

        # 自动聚焦
        self.entry.grab_focus()

        # 后续行：应用列表
        self.app_rows = []
        for app in get_app_list():
            row = Gtk.ListBoxRow()
            label = Gtk.Label(label=app.get_name(), xalign=0)
            label.set_margin_top(3)
            label.set_margin_bottom(3)
            row.set_child(label)
            self.listbox.append(row)
            self.app_rows.append((row, app))

        # row-activated 信号（双击或 Enter）
        self.listbox.connect("row-activated", lambda lb, row: self.run_row_app(row))

        # 滚动窗口
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_child(self.listbox)
        scrolled.set_vexpand(True)
        self.set_child(scrolled)

        # CSS
        css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css")
        self.load_css(css_path)

        # 键盘事件（Esc 关闭，Enter 启动选中行）
        controller = Gtk.EventControllerKey.new()
        controller.connect("key-pressed", self.on_key_press)
        self.add_controller(controller)

    # Esc / Enter / Arrow 键
    def on_key_press(self, controller, keyval, keycode, state):
        name = Gdk.keyval_name(keyval)
        selected_row = self.listbox.get_selected_row()

        if name == "Escape":
            self.close()
            return True

        # Enter 启动选中行
        if name == "Return":
            if selected_row in [row for row, _ in self.app_rows]:
                self.run_row_app(selected_row)
            return True

        # 上下箭头切换
        if name in ("Up", "Down"):
            children = self.listbox.get_children()
            if selected_row is None:
                # 初始选择 Entry 行
                self.listbox.select_row(children[0])
            else:
                idx = children.index(selected_row)
                if name == "Down" and idx + 1 < len(children):
                    self.listbox.select_row(children[idx + 1])
                elif name == "Up" and idx - 1 >= 0:
                    self.listbox.select_row(children[idx - 1])
            return True

        return False

    # 双击或 Enter 运行选中行
    def run_row_app(self, row):
        for r, app in self.app_rows:
            if r == row:
                self.run_app(app)
                return

    # 运行应用
    def run_app(self, app):
        try:
            app.launch([], None)
            self.close()
        except Exception as e:
            print("无法启动应用:", e)

    # 输入变化时过滤应用列表
    def handle_entry_changed(self, entry):
        text = entry.get_text().lower()
        for row, app in self.app_rows:
            label = row.get_child()
            row.set_visible(text in label.get_text().lower() or text == "")

    # 加载 CSS
    def load_css(self, path):
        style_provider = Gtk.CssProvider()
        style_provider.load_from_path(path)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            style_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

# 单实例启动
def on_activate(app):
    win = app.get_active_window()
    if not win:
        win = RofiWindow(application=app)

    gdk_window = win.get_surface().get_toplevel()
    gdk_window.set_type_hint(Gdk.WindowTypeHint.POPUP_MENU)
    win.present()

def on_command_line(app, command_line):
    win = app.get_active_window()
    if not win:
        win = RofiWindow(application=app)
    win.present()
    return 0

app = Gtk.Application(
    application_id="com.example.myrofi",
    flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE
)
app.connect("activate", on_activate)
app.connect("command-line", on_command_line)
app.run(None)
