import gi,os
gi.require_version("Gtk","4.0")

from gi.repository import Gtk,Gio,Gdk


class StarterWindow(Gtk.ApplicationWindow):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.set_decorated(False)
        self.set_default_size(800,600)
        self.approws = []

        self.mainbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=1)
        self.set_child(self.mainbox)


        entry = self.custon_entry()
        self.entry = entry
        self.mainbox.append(entry)

        self.listbox = self.custom_listbox()
        self.swin = self.custion_scroll_window()

        self.mainbox.append(self.swin)

        ctr = Gtk.EventControllerKey.new()
        ctr.connect("key-pressed",self.on_key_press)
        self.add_controller(ctr)

        css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css")
        self.load_css(css_path)

    def load_css(self, path):
        style_provider = Gtk.CssProvider()
        style_provider.load_from_path(path)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            style_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )


    def on_click(self,widget,event):
        for row,app in self.approws:
            if row == widget:
                self.run_app(app)
                return


    def on_key_press(self,ctr,kv,kc,state):
        print(kv)
        name = Gdk.keyval_name(kv)
        print(name)
        if name == "Escape":
            self.close()
            return True

        selected_row = self.listbox.get_selected_row()

        if name in ["Return","KP_Enter"]:
            # 这里要做好，如果在listbox里面，就运行选中的应用，如果在entry里面，就运行第一个可见的应用

            
            if selected_row:
                self.run_now_app(selected_row)
                return True
            for row,app in self.approws:
                if row.get_visible():
                    self.run_app(app)
                    return True
                    break
        visible_rows = [r for r, a in self.approws if r.get_visible()]


        if name in ["Up", "KP_Up"]:
            # 上键：选中前一个可见行
            if visible_rows:
                idx = visible_rows.index(selected_row) if selected_row in visible_rows else 0
                idx = max(0, idx - 1)
                self.listbox.select_row(visible_rows[idx])
            return True
        elif name in ["Down", "KP_Down"]:
            # 下键：选中下一个可见行
            if visible_rows:
                idx = visible_rows.index(selected_row) if selected_row in visible_rows else -1
                idx = min(len(visible_rows)-1, idx + 1)
                self.listbox.select_row(visible_rows[idx])
            return True


        return False

    def run_now_app(self,row):
        for r,app in self.approws:
            if r == row:
                self.run_app(app)
                break

    def run_app(self,app):
        try:
            app.launch([],None)
            self.close()
        except Exception as e:
            # 这里先输出到控制台，后面专门弄个日志文件
            print("无法启动应用",e)




    def custom_listbox(self):
        listbox = Gtk.ListBox()
        listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        listbox.set_name("app_list")
        apps = self.get_app_list()
        for app in apps:
            row = Gtk.ListBoxRow()
            hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL,spacing=5)

            
            label = Gtk.Label(label=app.get_name(),xalign=0)

            icon = app.get_icon()
            if icon:
                image = Gtk.Image.new_from_gicon(icon)
                image.set_pixel_size(32)
            else:
                image = Gtk.Image.new_from_icon_name("application-x-executable")
                image.set_pixel_size(32)
            
            
            
            hbox.append(image)
            hbox.append(label)
            row.set_child(hbox)
            row.get_style_context().add_class("app_row")
            listbox.append(row)
            
            self.approws.append((row,app))
        return listbox

    def custion_scroll_window(self):
        swin = Gtk.ScrolledWindow()
        swin.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        swin.set_child(self.listbox)
        swin.set_vexpand(True)

        return swin



    def custon_entry(self):
        entry = Gtk.Entry()
        entry.set_placeholder_text("搜索应用...")
        entry.set_name("search_entry")
        entry.connect("changed",self.handle_entry_changed)

        return entry

    
    def handle_entry_changed(self,entry):   
        text = entry.get_text().lower()
        for row,app in self.approws:
            app_name = app.get_name().lower()
            if text in app_name:
                row.set_visible(True)
            else:
                row.set_visible(False)

    def get_app_list(self):
        return Gio.AppInfo.get_all()

def do_activate(app):
    win = app.get_active_window()
    if not win:
        win = StarterWindow(application=app)
    

    win.present()

def on_command_line(app,cmdline):
    win = app.get_active_window()
    if not win:
        win = StarterWindow(application=app)
    win.present()
    return 0


app = Gtk.Application(application_id="com.github.easy-starter",flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
app.connect("activate",do_activate)
app.connect("command-line",on_command_line)
app.run(None)