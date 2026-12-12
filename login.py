from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageOps, ImageTk
from admin import RegisterWindow
from style import *

LOGIN_PANEL_COLOR = "#662A25"

class LoginPage(tk.Frame):
    def __init__(self, parent, db, on_login):
        super().__init__(parent, bg=BG_COLOR)
        self.db, self.on_login = db, on_login
        image_path = Path(__file__).resolve().parent / "images" / "background.jpg"
        self._background_original = Image.open(image_path).convert("RGB")
        self._background_photo = None
        self.background_label = tk.Label(self, bd=0)
        self.background_label.place(x=0, y=0, relwidth=1, relheight=1)
        self.bind("<Configure>", self._resize_background)

        layout = tk.Frame(self, bg=LOGIN_PANEL_COLOR)
        layout.place(relx=0.5, rely=0.5, anchor="center")

        make_label(layout, "Restaurant Reservation", font=("Times New Roman", 30),
                   bg=LOGIN_PANEL_COLOR).pack(pady=(0, 8))

        panel = RoundedCard(layout, 470, 430, fill=LOGIN_PANEL_COLOR, radius=30, inset=22)
        panel.pack()
        form = panel.content
        make_label(form, "Please log in to continue", font=("Georgia", 13),
                   bg=LOGIN_PANEL_COLOR).pack(pady=(12, 24))

        make_label(form, "Username", font=("Georgia", 11, "italic"),
                   bg=LOGIN_PANEL_COLOR).pack(anchor="w", padx=18, pady=(0, 6))
        self.username = RoundedEntry(form, width=350)
        self.username.pack(padx=12, pady=(0, 14))
        make_label(form, "Password", font=("Georgia", 11, "italic"),
                   bg=LOGIN_PANEL_COLOR).pack(anchor="w", padx=18, pady=(0, 6))
        self.password = RoundedEntry(form, width=350, show="*")
        self.password.pack(padx=12, pady=(0, 20))

        RoundedButton(form, "Login", self.login, width=210).pack(pady=(0, 14))
        self.register_btn = RoundedButton(
            form, "Create admin account", self.register, width=250)
        self.register_btn.pack()
        self.refresh_registration()
        self.password.bind("<Return>", lambda _e: self.login())

    def _resize_background(self, _event):
        width, height = self.winfo_width(), self.winfo_height()
        if width <= 1 or height <= 1:
            return
        resized = ImageOps.fit(
            self._background_original,
            (width, height),
            method=Image.Resampling.LANCZOS,
        )
        self._background_photo = ImageTk.PhotoImage(resized, master=self)
        self.background_label.configure(image=self._background_photo)

    def refresh_registration(self):
        self.register_btn.set_enabled(not self.db.has_admin())

    def register(self):
        RegisterWindow(self, self.db, self.refresh_registration)

    def login(self):
        row = self.db.authenticate(self.username.get().strip(), self.password.get())
        if row:
            self.on_login(dict(row))
        else:
            messagebox.showerror("Login failed", "Incorrect username or password.", parent=self)
