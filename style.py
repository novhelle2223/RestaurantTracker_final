import tkinter as tk
from tkinter import ttk

BG_COLOR = "#350909"
PANEL_COLOR = "#641919"
BUTTON_COLOR = "#8B2929"
TEXT_COLOR = "#F5DADA"
ENTRY_COLOR = "#F4DADA"
MUTED_COLOR = "#D6AAAA"
TITLE_FONT = ("Times New Roman", 20)
LABEL_FONT = ("Georgia", 11)
BUTTON_FONT = ("Arial", 10, "bold")

def create_frame(parent, **kwargs):
    return tk.Frame(parent, bg=kwargs.pop("bg", PANEL_COLOR), **kwargs)

def style_ttk(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("Treeview", background="#F8EAEA", foreground="#321010",
                    fieldbackground="#F8EAEA", rowheight=25, font=("Arial", 9))
    style.configure("Treeview.Heading", background=BUTTON_COLOR, foreground="white",
                    font=("Arial", 9, "bold"))
    style.map("Treeview", background=[("selected", "#B96A6A")],
              foreground=[("selected", "#180707")])
    style.configure("TCombobox", fieldbackground=ENTRY_COLOR)
    return style

def make_button(parent, text, command, width=12):
    return tk.Button(parent, text=text, command=command, width=width,
                     bg=BUTTON_COLOR, fg="white", activebackground="#A94B4B",
                     activeforeground="white", relief="flat", font=BUTTON_FONT,
                     cursor="hand2", padx=7, pady=5)

def _rounded_shape(canvas, width, height, radius, fill, outline="", line_width=1):
    radius = min(radius, width / 2, height / 2)
    return canvas.create_polygon(
        radius, 0, width - radius, 0, width, 0, width, radius,
        width, height - radius, width, height, width - radius, height,
        radius, height, 0, height, 0, height - radius, 0, radius, 0, 0,
        smooth=True, splinesteps=20, fill=fill, outline=outline, width=line_width,
    )

class RoundedCard(tk.Canvas):
    def __init__(self, parent, width, height, fill=PANEL_COLOR, radius=26,
                 inset=14):
        super().__init__(parent, width=width, height=height, bg=parent.cget("bg"),
                         bd=0, highlightthickness=0)
        _rounded_shape(self, width, height, radius, fill)
        self.content = tk.Frame(self, bg=fill)
        self.create_window(
            inset, inset, anchor="nw", window=self.content,
            width=width - 2 * inset, height=height - 2 * inset,
        )

class RoundedEntry(tk.Canvas):
    def __init__(self, parent, width=340, height=46, show=""):
        super().__init__(parent, width=width, height=height,
                         bg=parent.cget("bg"), bd=0, highlightthickness=0)
        self.border = _rounded_shape(
            self, width, height, height / 2, ENTRY_COLOR, "#4B1717", 2)
        self.entry = tk.Entry(
            self, bg=ENTRY_COLOR, fg="#321010", insertbackground="#321010",
            relief="flat", bd=0, highlightthickness=0,
            font=("Arial", 11), show=show,
        )
        self.create_window(
            20, height / 2, anchor="w", window=self.entry, width=width - 40,
        )

    def get(self):
        return self.entry.get()

    def bind(self, sequence=None, func=None, add=None):
        return self.entry.bind(sequence, func, add)

    def focus_set(self):
        self.entry.focus_set()

class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command, width=220, height=46):
        super().__init__(parent, width=width, height=height,
                         bg=parent.cget("bg"), bd=0, highlightthickness=0,
                         cursor="hand2")
        self.command = command
        self.enabled = True
        self.shape = _rounded_shape(
            self, width, height, height / 2, BUTTON_COLOR)
        self.label = self.create_text(
            width / 2, height / 2, text=text, fill="white", font=BUTTON_FONT)
        self.bind("<Button-1>", self._click)
        self.bind("<Enter>", self._hover)
        self.bind("<Leave>", self._leave)

    def _click(self, _event):
        if self.enabled:
            self.command()

    def _hover(self, _event):
        if self.enabled:
            self.itemconfigure(self.shape, fill="#A94B4B")

    def _leave(self, _event):
        self.itemconfigure(self.shape, fill=BUTTON_COLOR if self.enabled else "#684040")

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        self.itemconfigure(self.label, fill="white" if enabled else MUTED_COLOR)
        self.itemconfigure(self.shape, fill=BUTTON_COLOR if enabled else "#684040")

def make_label(parent, text, **kwargs):
    return tk.Label(parent, text=text, bg=kwargs.pop("bg", PANEL_COLOR),
                    fg=kwargs.pop("fg", TEXT_COLOR), font=kwargs.pop("font", LABEL_FONT),
                    **kwargs)
