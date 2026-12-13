import tkinter as tk
from tkinter import messagebox, simpledialog
import sqlite3
from database import Database
from login import LoginPage
from dashboard import DashboardPanel
from customer import CustomerPanel
from tables import TablesPanel
from reservation import ReservationPanel
from style import *

class RestaurantTracker:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Restaurant Reservation Tracker")
        self.root.geometry("1240x780")
        self.root.minsize(1000, 650)
        self.root.configure(bg=BG_COLOR)
        style_ttk(self.root)
        self.db = Database()
        self.admin = None
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.show_login()

    def clear(self):
        for widget in self.root.winfo_children(): widget.destroy()

    def show_login(self):
        self.clear()
        LoginPage(self.root, self.db, self.on_login).pack(fill="both", expand=True)

    def on_login(self, admin):
        self.admin = admin
        self.show_main()

    def show_main(self):
        self.clear()
        sidebar = tk.Frame(self.root, bg="#260609", width=218,
                           highlightbackground="#8D514A", highlightthickness=1)
        sidebar.pack(side="left", fill="y"); sidebar.pack_propagate(False)
        make_label(sidebar, "RESTAURANT", bg="#260609", fg=GOLD,
                   font=("Times New Roman", 22)).pack(pady=(27, 0))
        make_label(sidebar, "RESERVATION TRACKER", bg="#260609", fg=MUTED_COLOR,
                   font=("Georgia", 8, "bold")).pack(pady=(2, 25))
        tk.Frame(sidebar, bg="#8D514A", height=1).pack(fill="x", padx=18, pady=(0, 15))
        content = tk.Frame(self.root, bg=BG_COLOR); content.pack(side="left", fill="both", expand=True)
        self.content = content
        self.page_factories = {
            "Home": lambda: DashboardPanel(content, self.db, self.admin),
            "Customers": lambda: CustomerPanel(content, self.db),
            "Tables & Seating": lambda: TablesPanel(content, self.db),
            "Reservations": lambda: ReservationPanel(content, self.db),
        }
        self.nav_buttons = {}
        for name, symbol in [("Home", "⌂"), ("Customers", "♙"),
                             ("Tables & Seating", "▦"), ("Reservations", "▤")]:
            btn = tk.Button(sidebar, text=f"  {symbol}   {name}",
                command=lambda n=name: self.show_page(n), bg="#260609", fg=TEXT_COLOR,
                activebackground=BUTTON_COLOR, activeforeground="white", relief="flat",
                anchor="w", font=("Georgia", 11), padx=17, pady=14, cursor="hand2", bd=0)
            btn.pack(fill="x", padx=9, pady=2); self.nav_buttons[name] = btn
        tk.Frame(sidebar, bg="#8D514A", height=1).pack(fill="x", padx=18, side="bottom", pady=(0, 8))
        make_label(sidebar, f"Signed in as\n{self.admin.get('first_name','Admin')} {self.admin.get('last_name','')}",
                   bg="#260609", fg=MUTED_COLOR, font=("Georgia", 9)).pack(side="bottom", pady=(0, 8))
        tk.Button(sidebar, text="  ⇥   Logout", command=self.logout, bg="#260609", fg=TEXT_COLOR,
                  activebackground=BUTTON_COLOR, activeforeground="white", relief="flat",
                  anchor="w", font=("Georgia", 10), padx=17, pady=12, cursor="hand2").pack(side="bottom", fill="x", padx=9, pady=(0, 8))
        tk.Button(sidebar, text="  Delete Admin", command=self.delete_admin,
                  bg="#260609", fg="#E7A09A", activebackground="#64272A",
                  activeforeground="white", relief="flat", anchor="w",
                  font=("Georgia", 9), padx=17, pady=10, cursor="hand2").pack(
                      side="bottom", fill="x", padx=9, pady=(0, 4))
        self.show_page("Home")

    def show_page(self, name):
        for widget in self.content.winfo_children(): widget.destroy()
        for key, button in self.nav_buttons.items():
            button.configure(bg=BUTTON_COLOR if key == name else "#260609")
        self.current = name
        self.page_factories[name]().pack(fill="both", expand=True)

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to log out?", parent=self.root):
            self.admin = None; self.show_login()

    def delete_admin(self):
        username = self.admin.get("username", "this administrator")
        confirmed = messagebox.askyesno(
            "Delete Admin",
            f"Permanently delete the admin account '{username}'? "
            "You will be signed out, and admin registration will be available again.",
            parent=self.root,
            default=messagebox.NO
        )
        if not confirmed:
            return
        entered_username = simpledialog.askstring(
            "Confirm Admin Identity",
            "Enter the current admin username:",
            parent=self.root
        )
        if entered_username is None:
            return
        entered_password = simpledialog.askstring(
            "Confirm Admin Identity",
            "Enter the current admin password:",
            show="*",
            parent=self.root
        )
        if entered_password is None:
            return
        authenticated = self.db.authenticate(entered_username.strip(), entered_password)
        if not authenticated or authenticated["id"] != self.admin["id"]:
            messagebox.showerror(
                "Delete Admin Failed",
                "The username or password is incorrect.",
                parent=self.root
            )
            return
        try:
            deleted = self.db.delete_admin(self.admin["id"])
        except sqlite3.Error as error:
            messagebox.showerror("Delete Admin Failed", str(error), parent=self.root)
            return
        if not deleted:
            messagebox.showerror(
                "Delete Admin Failed",
                "The admin account could not be found.",
                parent=self.root
            )
            return
        self.admin = None
        self.show_login()

    def close(self):
        try: self.db.close()
        finally: self.root.destroy()

    def run(self): self.root.mainloop()

if __name__ == "__main__":
    RestaurantTracker().run()
