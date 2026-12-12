import tkinter as tk
from tkinter import messagebox
from database import Database
from login import LoginPage
from dashboard import DashboardPanel
from customer import CustomerPanel
from tables import TablesPanel
from reservation import ReservationPanel
from style import *

#edit
class RestaurantTracker:
    def __init__(self):
        self.root=tk.Tk()
        self.root.title("Restaurant Reservation Tracker")
        self.root.geometry("1120x700")
        self.root.minsize(900,600)
        self.root.configure(bg=BG_COLOR)
        style_ttk(self.root)
        self.db=Database()
        self.admin=None
        self.show_login()
        self.root.protocol("WM_DELETE_WINDOW",self.close)

    def clear(self):
        for widget in self.root.winfo_children():widget.destroy()

    def show_login(self):
        self.clear()
        LoginPage(self.root,self.db,self.on_login).pack(fill="both",expand=True)

    def on_login(self,admin):
        self.admin=admin
        self.show_main()

    def show_main(self):
        self.clear()
        sidebar=tk.Frame(self.root,bg="#260606",width=205)
        sidebar.pack(side="left",fill="y");sidebar.pack_propagate(False)
        make_label(sidebar,"Restaurant Tracker",font=("Times New Roman",18),bg="#260606").pack(pady=25)
        content=tk.Frame(self.root,bg=BG_COLOR);content.pack(side="left",fill="both",expand=True)
        self.content=content
        self.current="Home"
        self.pages={}
        self.page_factories={
            "Home":lambda:DashboardPanel(content,self.db,self.admin),
            "Customers":lambda:CustomerPanel(content,self.db),
            "Tables & Seating":lambda:TablesPanel(content,self.db),
            "Reservations":lambda:ReservationPanel(content,self.db)}
        for name in self.page_factories:
            tk.Button(sidebar,text=name,command=lambda n=name:self.show_page(n),
                      bg="#260606",fg=TEXT_COLOR,activebackground=BUTTON_COLOR,
                      activeforeground="white",relief="flat",anchor="w",
                      font=("Georgia",11),padx=20,pady=13).pack(fill="x")
        tk.Button(sidebar,text="Logout",command=self.logout,bg="#260606",fg=TEXT_COLOR,
                  activebackground=BUTTON_COLOR,relief="flat",anchor="w",
                  font=("Georgia",11),padx=20,pady=13).pack(side="bottom",fill="x",pady=18)
        self.show_page("Home")

    def show_page(self,name):
        for w in self.content.winfo_children():w.destroy()
        self.current=name
        page=self.page_factories[name]()
        page.pack(fill="both",expand=True)
        self.pages[name]=page

    def logout(self):
        if messagebox.askyesno("Logout","Are you sure you want to log out?",parent=self.root):
            self.admin=None;self.show_login()

    def close(self):
        self.db.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()

if __name__=="__main__":
    RestaurantTracker().run()

import tkinter as tk
from tkinter import messagebox
from database import Database
from login import LoginPage
from dashboard import DashboardPanel
from customer import CustomerPanel
from tables import TablesPanel
from reservation import ReservationPanel
from style import *

class RestaurantTracker:
    def __init__(self):
        self.root=tk.Tk()
        self.root.title("Restaurant Reservation Tracker")
        self.root.geometry("1120x700")
        self.root.minsize(900,600)
        self.root.configure(bg=BG_COLOR)
        style_ttk(self.root)
        self.db=Database()
        self.admin=None
        self.show_login()
        self.root.protocol("WM_DELETE_WINDOW",self.close)

    def clear(self):
        for widget in self.root.winfo_children():widget.destroy()

    def show_login(self):
        self.clear()
        LoginPage(self.root,self.db,self.on_login).pack(fill="both",expand=True)

    def on_login(self,admin):
        self.admin=admin
        self.show_main()

    def show_main(self):
        self.clear()
        sidebar=tk.Frame(self.root,bg="#260606",width=205)
        sidebar.pack(side="left",fill="y");sidebar.pack_propagate(False)
        make_label(sidebar,"Restaurant Tracker",font=("Times New Roman",18),bg="#260606").pack(pady=25)
        content=tk.Frame(self.root,bg=BG_COLOR);content.pack(side="left",fill="both",expand=True)
        self.content=content
        self.current="Home"
        self.pages={}
        self.page_factories={
            "Home":lambda:DashboardPanel(content,self.db,self.admin),
            "Customers":lambda:CustomerPanel(content,self.db),
            "Tables & Seating":lambda:TablesPanel(content,self.db),
            "Reservations":lambda:ReservationPanel(content,self.db)}
        for name in self.page_factories:
            tk.Button(sidebar,text=name,command=lambda n=name:self.show_page(n),
                      bg="#260606",fg=TEXT_COLOR,activebackground=BUTTON_COLOR,
                      activeforeground="white",relief="flat",anchor="w",
                      font=("Georgia",11),padx=20,pady=13).pack(fill="x")
        tk.Button(sidebar,text="Logout",command=self.logout,bg="#260606",fg=TEXT_COLOR,
                  activebackground=BUTTON_COLOR,relief="flat",anchor="w",
                  font=("Georgia",11),padx=20,pady=13).pack(side="bottom",fill="x",pady=18)
        self.show_page("Home")

    def show_page(self,name):
        for w in self.content.winfo_children():w.destroy()
        self.current=name
        page=self.page_factories[name]()
        page.pack(fill="both",expand=True)
        # Keep dashboard counts current when returning to Home.
        self.pages[name]=page

    def logout(self):
        if messagebox.askyesno("Logout","Are you sure you want to log out?",parent=self.root):
            self.admin=None;self.show_login()

    def close(self):
        self.db.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()

if __name__=="__main__":
    RestaurantTracker().run()
