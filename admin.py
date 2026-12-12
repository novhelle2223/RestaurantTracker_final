import tkinter as tk
from tkinter import messagebox
from database import Database
from style import *

class AdminManager:
    def __init__(self, db):
        self.db = db

    def register(self, first, last, username, password, confirm):
        if not all([first.strip(), last.strip(), username.strip(), password]):
            return False, "Please complete all fields."
        if len(password) < 4:
            return False, "Password must contain at least 4 characters."
        if password != confirm:
            return False, "Passwords do not match."
        if self.db.has_admin():
            return False, "Registration is disabled because an admin account already exists."
        return self.db.register_admin(first.strip(), last.strip(), username.strip(), password)

class RegisterWindow(tk.Toplevel):
    def __init__(self, parent, db, on_done=None):
        super().__init__(parent)
        self.title("Admin Registration")
        self.geometry("430x560")
        self.configure(bg=BG_COLOR)
        self.resizable(False, False)

        self.manager = AdminManager(db)
        self.on_done = on_done
        self.entries = {}

        content = tk.Frame(self, bg=BG_COLOR, padx=20, pady=18)
        content.pack(fill="both", expand=True)
        card = RoundedCard(content, 370, 510, fill="#71302E", radius=28, inset=18)
        card.pack()
        form = card.content
        make_label(form, "Create admin account", font=("Times New Roman", 22),
                   bg="#71302E").pack(pady=(4, 12))

        for key, label in (
            ("first", "First name"),
            ("last", "Last name"),
            ("username", "Username"),
            ("password", "Password"),
            ("confirm", "Confirm password"),
        ):
            make_label(form, label, font=("Georgia", 10, "italic"),
                       bg="#71302E").pack(anchor="w", padx=12, pady=(2, 3))
            entry = RoundedEntry(
                form, width=290, height=40,
                show="*" if key in ("password", "confirm") else "",
            )
            entry.pack(padx=6, pady=(0, 5))
            self.entries[key] = entry

        RoundedButton(form, "Create account", self.save, width=205, height=42).pack(
            pady=(6, 3))
        RoundedButton(form, "Cancel", self.destroy, width=205, height=42).pack(pady=3)
        self.entries["first"].focus_set()
        self.bind("<Return>", lambda _event: self.save())

    def save(self):
        vals = {k:e.get() for k,e in self.entries.items()}
        ok, msg = self.manager.register(vals["first"], vals["last"], vals["username"],
                                         vals["password"], vals["confirm"])
        (messagebox.showinfo if ok else messagebox.showerror)("Registration", msg, parent=self)
        if ok:
            if self.on_done: self.on_done()
            self.destroy()
