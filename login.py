from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from tkinter import font as tkfont
from PIL import Image, ImageOps, ImageTk
from admin import RegisterWindow


class LoginPage(tk.Frame):
    """Responsive, vintage-style login screen using the project's original artwork."""

    def __init__(self, parent, db, on_login):
        super().__init__(parent, bg="#3A090B")
        self.db = db
        self.on_login = on_login
        self._background_original = Image.open(
            Path(__file__).resolve().parent / "images" / "background.jpg"
        ).convert("RGB")
        self._background_photo = None
        self._entry_windows = []
        self._login_enabled = True

        self.canvas = tk.Canvas(
            self, highlightthickness=0, bd=0, bg="#3A090B"
        )
        self.canvas.pack(fill="both", expand=True)

        families = set(tkfont.families(self))
        self.script_font = next(
            (name for name in ("Monotype Corsiva", "Edwardian Script ITC",
                               "French Script MT", "Segoe Script", "URW Chancery L")
             if name in families),
            "Georgia"
        )

        self.canvas.bind("<Configure>", self._draw_screen)
        self.bind("<Return>", lambda _event: self.login())

    def _draw_screen(self, event=None):
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        if width < 2 or height < 2:
            return

        bg = ImageOps.fit(
            self._background_original,
            (width, height),
            method=Image.Resampling.LANCZOS
        )
        self._background_photo = ImageTk.PhotoImage(bg, master=self.canvas)
        for old_entry in self._entry_windows:
            try:
                old_entry.destroy()
            except tk.TclError:
                pass
        self._entry_windows.clear()
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self._background_photo, anchor="nw")

        # A stippled canvas shape lets the original wallpaper show through,
        # creating the soft translucent burgundy glass effect in the reference.
        panel_w = min(650, int(width * 0.58))
        panel_h = min(410, int(height * 0.57))
        panel_w = max(390, panel_w)
        panel_h = max(330, panel_h)
        panel_w = min(panel_w, width - 28)
        panel_h = min(panel_h, height - 30)
        cx = width / 2
        panel_top = max(int(height * 0.34), int((height - panel_h) / 2 + height * 0.10))
        panel_bottom = min(height - 12, panel_top + panel_h)
        panel_left = cx - panel_w / 2
        panel_right = cx + panel_w / 2

        self.canvas.create_rectangle(
            panel_left + 16, panel_top + 12, panel_right - 16, panel_bottom - 12,
            fill="#A85A55", stipple="gray50", outline="#D6A18D", width=1
        )
        self.canvas.create_rectangle(
            panel_left + 21, panel_top + 17, panel_right - 21, panel_bottom - 17,
            outline="#E0B8A4", stipple="gray75", width=1
        )

        # Elegant script heading, matching the lettering in the supplied reference.
        title_size = max(35, min(60, int(width * 0.050)))
        self.canvas.create_text(
            cx, max(48, height * 0.270),
            text="Restaurant Reservation",
            fill="#F8E9DF",
            font=(self.script_font, title_size),
            anchor="center"
        )

        # Form dimensions scale with the window while staying close to the reference.
        content_w = min(panel_w * 0.78, 470)
        content_top = panel_top + panel_h * 0.17
        self.canvas.create_text(
            cx, content_top,
            text="Please log in to continue",
            fill="#F5E2D8",
            font=("Georgia", max(10, min(13, int(height * 0.017)))),
            anchor="center"
        )

        label_font = (self.script_font, max(13, min(19, int(height * 0.023))))
        entry_w = max(210, int(content_w))
        entry_h = max(27, min(36, int(height * 0.047)))
        label_x = cx - entry_w / 2
        username_y = content_top + height * 0.075
        self.canvas.create_text(
            label_x, username_y, text="Username",
            fill="#F3D8CE", font=label_font, anchor="sw"
        )
        self._draw_entry(cx, username_y + height * 0.052, entry_w, entry_h, "username")

        password_label_y = username_y + height * 0.145
        self.canvas.create_text(
            label_x, password_label_y, text="Password",
            fill="#F3D8CE", font=label_font, anchor="sw"
        )
        self._draw_entry(cx, password_label_y + height * 0.052, entry_w, entry_h, "password")

        button_w = min(210, int(content_w * 0.58))
        button_h = max(27, min(36, int(height * 0.047)))
        button_y = password_label_y + height * 0.135
        self._draw_button(cx, button_y, button_w, button_h)

        register_y = button_y + height * 0.050
        self.register_text = self.canvas.create_text(
            cx, register_y,
            text="Don't have an account? Register",
            fill="#E9C9BC",
            font=("Georgia", max(8, min(11, int(height * 0.014))), "italic"),
            anchor="center",
            tags=("register_link",)
        )
        self.canvas.tag_bind("register_link", "<Button-1>", lambda _e: self.register())
        self.canvas.tag_bind("register_link", "<Enter>",
                             lambda _e: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind("register_link", "<Leave>",
                             lambda _e: self.canvas.configure(cursor=""))

        self.refresh_registration()

    def _draw_entry(self, center_x, center_y, width, height, kind):
        # Draw a dark rounded outline behind a clean inset Tk entry.
        x1, x2 = center_x - width / 2, center_x + width / 2
        self.canvas.create_oval(
            x1, center_y - height / 2, x1 + height, center_y + height / 2,
            fill="#552020", outline="#321313", width=1
        )
        self.canvas.create_oval(
            x2 - height, center_y - height / 2, x2, center_y + height / 2,
            fill="#552020", outline="#321313", width=1
        )
        self.canvas.create_rectangle(
            x1 + height / 2, center_y - height / 2,
            x2 - height / 2, center_y + height / 2,
            fill="#552020", outline="#321313", width=1
        )
        entry = tk.Entry(
            self.canvas, bg="#552020", fg="#F5E5DC",
            insertbackground="#F5E5DC", relief="flat", bd=0,
            highlightthickness=0, font=("Georgia", max(9, int(height * 0.34))),
            show="*" if kind == "password" else ""
        )
        self.canvas.create_window(
            center_x, center_y, window=entry,
            width=max(80, width - height * 0.85), height=max(18, height - 7)
        )
        if kind == "username":
            self.username = entry
        else:
            self.password = entry
        entry.bind("<Return>", lambda _e: self.login())
        self._entry_windows.append(entry)

    def _draw_button(self, center_x, center_y, width, height):
        x1, x2 = center_x - width / 2, center_x + width / 2
        self.canvas.create_oval(
            x1, center_y - height / 2, x1 + height, center_y + height / 2,
            fill="#64272A", outline="#64272A", width=1
        )
        self.canvas.create_oval(
            x2 - height, center_y - height / 2, x2, center_y + height / 2,
            fill="#64272A", outline="#64272A", width=1
        )
        self.canvas.create_rectangle(
            x1 + height / 2, center_y - height / 2,
            x2 - height / 2, center_y + height / 2,
            fill="#64272A", outline="#64272A", width=1
        )
        text_id = self.canvas.create_text(
            center_x, center_y, text="Login", fill="#F8E9DF",
            font=("Georgia", max(10, int(height * 0.38))), anchor="center",
            tags=("login_button",)
        )
        self.canvas.tag_bind("login_button", "<Button-1>", lambda _e: self.login())
        self.canvas.tag_bind("login_button", "<Enter>",
                             lambda _e: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind("login_button", "<Leave>",
                             lambda _e: self.canvas.configure(cursor=""))

    def refresh_registration(self):
        if hasattr(self, "register_text"):
            enabled = not self.db.has_admin()
            self.canvas.itemconfigure(
                self.register_text,
                fill="#F1D8C9" if enabled else "#A88A82"
            )

    def register(self):
        if self.db.has_admin():
            messagebox.showinfo(
                "Registration unavailable",
                "An administrator account already exists.",
                parent=self
            )
            return
        RegisterWindow(self, self.db, self.refresh_registration)

    def login(self):
        row = self.db.authenticate(self.username.get().strip(), self.password.get())
        if row:
            self.on_login(dict(row))
        else:
            messagebox.showerror(
                "Login failed", "Incorrect username or password.", parent=self
            )
