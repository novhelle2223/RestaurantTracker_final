"""Shared vintage-burgundy theme and reusable Tkinter widgets."""
import tkinter as tk
from tkinter import ttk

BG_COLOR = "#3A090B"
PANEL_COLOR = "#682323"
PANEL_DARK = "#4B1115"
BUTTON_COLOR = "#842C32"
BUTTON_HOVER = "#A7474D"
TEXT_COLOR = "#F8E8DF"
ENTRY_COLOR = "#F4DEDA"
MUTED_COLOR = "#D8B7AE"
GOLD = "#D4AE79"
TITLE_FONT = ("Times New Roman", 25)
LABEL_FONT = ("Georgia", 10)
BUTTON_FONT = ("Georgia", 10, "bold")


def style_ttk(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("Treeview", background="#F8EAE6", foreground="#351013",
                    fieldbackground="#F8EAE6", rowheight=29, font=("Arial", 9))
    style.configure("Treeview.Heading", background="#79272D", foreground="white",
                    font=("Georgia", 9, "bold"), padding=7)
    style.map("Treeview", background=[("selected", "#D6A49B")],
              foreground=[("selected", "#2D090B")])
    style.configure("TCombobox", fieldbackground=ENTRY_COLOR, background=ENTRY_COLOR,
                    foreground="#321014", padding=5)
    style.map("TCombobox", fieldbackground=[("readonly", ENTRY_COLOR)])
    return style


def make_label(parent, text, **kwargs):
    return tk.Label(parent, text=text, bg=kwargs.pop("bg", PANEL_COLOR),
                    fg=kwargs.pop("fg", TEXT_COLOR), font=kwargs.pop("font", LABEL_FONT),
                    **kwargs)


def make_button(parent, text, command, width=13):
    b = tk.Button(parent, text=text, command=command, width=width, bg=BUTTON_COLOR,
                  fg="white", activebackground=BUTTON_HOVER, activeforeground="white",
                  relief="flat", bd=0, font=BUTTON_FONT, cursor="hand2", padx=9, pady=7)
    b.bind("<Enter>", lambda _e: b.configure(bg=BUTTON_HOVER))
    b.bind("<Leave>", lambda _e: b.configure(bg=BUTTON_COLOR))
    return b


def section_title(parent, title, subtitle=None):
    wrap = tk.Frame(parent, bg=BG_COLOR)
    wrap.pack(fill="x", padx=24, pady=(18, 10))
    make_label(wrap, title, font=TITLE_FONT, bg=BG_COLOR, fg="#F6E3D4").pack(anchor="w")
    if subtitle:
        make_label(wrap, subtitle, font=("Georgia", 9, "italic"), bg=BG_COLOR,
                   fg=MUTED_COLOR).pack(anchor="w", pady=(2, 0))
    return wrap


def panel(parent, **kwargs):
    return tk.Frame(parent, bg=kwargs.pop("bg", PANEL_COLOR), bd=0,
                    highlightthickness=1, highlightbackground="#8D4A46", **kwargs)


def configure_tree(tree):
    tree.tag_configure("odd", background="#F8EAE6")
    tree.tag_configure("even", background="#EED8D2")
    tree.tag_configure("cancelled", foreground="#8C7773")


def _rounded_shape(canvas, width, height, radius, fill, outline="", line_width=1):
    radius = min(radius, width / 2, height / 2)
    return canvas.create_polygon(radius, 0, width-radius, 0, width, 0, width, radius,
        width, height-radius, width, height, width-radius, height, radius, height,
        0, height, 0, height-radius, 0, radius, 0, 0, smooth=True,
        splinesteps=20, fill=fill, outline=outline, width=line_width)

class RoundedCard(tk.Canvas):
    def __init__(self, parent, width, height, fill=PANEL_COLOR, radius=26, inset=14):
        super().__init__(parent, width=width, height=height, bg=parent.cget("bg"),
                         bd=0, highlightthickness=0)
        _rounded_shape(self, width, height, radius, fill)
        self.content = tk.Frame(self, bg=fill)
        self.create_window(inset, inset, anchor="nw", window=self.content,
                           width=width-2*inset, height=height-2*inset)

class RoundedEntry(tk.Canvas):
    def __init__(self, parent, width=340, height=46, show=""):
        super().__init__(parent, width=width, height=height, bg=parent.cget("bg"),
                         bd=0, highlightthickness=0)
        _rounded_shape(self, width, height, height/2, ENTRY_COLOR, "#4B1717", 2)
        self.entry = tk.Entry(self, bg=ENTRY_COLOR, fg="#321010", insertbackground="#321010",
                              relief="flat", bd=0, highlightthickness=0, font=("Arial", 11), show=show)
        self.create_window(20, height/2, anchor="w", window=self.entry, width=width-40)
    def get(self): return self.entry.get()
    def bind(self, sequence=None, func=None, add=None):
        return self.entry.bind(sequence, func, add)
    def focus_set(self): self.entry.focus_set()

class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command, width=220, height=46):
        super().__init__(parent, width=width, height=height, bg=parent.cget("bg"),
                         bd=0, highlightthickness=0, cursor="hand2")
        self.command, self.enabled = command, True
        self.shape = _rounded_shape(self, width, height, height/2, BUTTON_COLOR)
        self.label = self.create_text(width/2, height/2, text=text, fill="white", font=BUTTON_FONT)
        self.bind("<Button-1>", self._click); self.bind("<Enter>", self._hover); self.bind("<Leave>", self._leave)
    def _click(self, _event):
        if self.enabled: self.command()
    def _hover(self, _event):
        if self.enabled: self.itemconfigure(self.shape, fill=BUTTON_HOVER)
    def _leave(self, _event):
        self.itemconfigure(self.shape, fill=BUTTON_COLOR if self.enabled else "#684040")
    def set_enabled(self, enabled):
        self.enabled = enabled; self.configure(cursor="hand2" if enabled else "arrow")
        self.itemconfigure(self.label, fill="white" if enabled else MUTED_COLOR)
        self.itemconfigure(self.shape, fill=BUTTON_COLOR if enabled else "#684040")
