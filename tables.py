
import tkinter as tk
from tkinter import ttk, messagebox
from style import *

STATUS_COLORS = {
    "Available": "#47734D",
    "Occupied": "#A64A45",
    "Reserved": "#B58A48"
}


class TablesPanel(tk.Frame):

    def __init__(self, parent, db):
        super().__init__(parent, bg=BG_COLOR)

        self.db = db
        self.selected_id = None
        self.status_filter = tk.StringVar(value="All Tables")

        section_title(
            self,
            "Tables & Seating",
            "Restaurant floor overview • Select a table to manage its details"
        )

        # =====================================
        # STATUS FILTER BUTTONS
        # =====================================

        toolbar = tk.Frame(self, bg=BG_COLOR)
        toolbar.pack(fill="x", padx=24, pady=(0, 8))

        make_label(
            toolbar, "SHOW:", bg=BG_COLOR, fg=GOLD
        ).pack(side="left", padx=(0, 8))

        filters = [
            ("All Tables", BUTTON_COLOR),
            ("Available", "#47734D"),
            ("Reserved", "#94703B"),
            ("Occupied", "#913E3A")
        ]

        for label, color in filters:
            tk.Radiobutton(
                toolbar,
                text=label,
                value=label,
                variable=self.status_filter,
                command=self.refresh,
                indicatoron=False,
                bg=color,
                fg="white",
                selectcolor=color,
                activebackground=color,
                activeforeground="white",
                relief="flat",
                bd=0,
                padx=11,
                pady=6,
                font=BUTTON_FONT,
                cursor="hand2"
            ).pack(side="left", padx=3)

        # =====================================
        # TABLE MANAGEMENT FORM
        # =====================================

        controls = panel(self, padx=12, pady=10)
        controls.pack(fill="x", padx=22, pady=(5, 8))

        self.number = tk.StringVar()
        self.capacity = tk.StringVar(value="4")
        self.status = tk.StringVar(value="Available")
        self.occupant_name = tk.StringVar()
        self.vip = tk.BooleanVar()

        for col in range(4):
            controls.columnconfigure(col, weight=1)

        # Labels

        make_label(
            controls, "Table Number", bg=PANEL_COLOR
        ).grid(row=0, column=0, sticky="w", padx=5, pady=3)

        make_label(
            controls, "Chair Capacity", bg=PANEL_COLOR
        ).grid(row=0, column=1, sticky="w", padx=5, pady=3)

        make_label(
            controls, "Status", bg=PANEL_COLOR
        ).grid(row=0, column=2, sticky="w", padx=5, pady=3)

        make_label(
            controls, "Reserved / Occupied By", bg=PANEL_COLOR
        ).grid(row=0, column=3, sticky="w", padx=5, pady=3)

        # Input fields

        tk.Entry(
            controls,
            textvariable=self.number,
            bg=ENTRY_COLOR,
            fg="#321014",
            relief="flat"
        ).grid(
            row=1, column=0, sticky="ew",
            padx=5, ipady=5
        )

        tk.Entry(
            controls,
            textvariable=self.capacity,
            bg=ENTRY_COLOR,
            fg="#321014",
            relief="flat"
        ).grid(
            row=1, column=1, sticky="ew",
            padx=5, ipady=5
        )

        ttk.Combobox(
            controls,
            textvariable=self.status,
            values=["Available", "Reserved", "Occupied"],
            state="readonly"
        ).grid(
            row=1, column=2, sticky="ew",
            padx=5, ipady=2
        )

        # CUSTOMER DROPDOWN

        self.occupant_box = ttk.Combobox(
            controls,
            textvariable=self.occupant_name,
            state="readonly"
        )

        self.occupant_box.grid(
            row=1, column=3, sticky="ew",
            padx=5, ipady=2
        )

        self.customer_name_by_choice = {}
        self.customer_choice_by_name = {}

        self.refresh_customer_choices()

        # VIP checkbox

        tk.Checkbutton(
            controls,
            text="VIP Table",
            variable=self.vip,
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            selectcolor=BG_COLOR,
            activebackground=PANEL_COLOR,
            activeforeground=TEXT_COLOR
        ).grid(
            row=2, column=0,
            sticky="w", padx=5, pady=10
        )

        # =====================================
        # ACTION BUTTONS
        # =====================================

        button_frame = tk.Frame(
            controls,
            bg=PANEL_COLOR
        )

        button_frame.grid(
            row=2,
            column=1,
            columnspan=3,
            sticky="e",
            pady=8
        )

        buttons = [
            ("Add Table", self.add),
            ("Update", self.update),
            ("Delete", self.delete),
            ("Clear", self.clear)
        ]

        for text, command in buttons:
            make_button(
                button_frame,
                text,
                command,
                10
            ).pack(side="left", padx=4)

        # Instructions

        make_label(
            controls,
            "Choose a customer from the list for Reserved or Occupied tables. "
            "Add the customer in Customers first if they are not listed.",
            bg=PANEL_COLOR,
            fg=MUTED_COLOR,
            font=("Georgia", 8, "italic")
        ).grid(
            row=3,
            column=0,
            columnspan=4,
            sticky="w",
            padx=5,
            pady=3
        )

        # =====================================
        # RESTAURANT FLOOR MAP
        # =====================================

        area = tk.Frame(
            self,
            bg="#4B171A",
            highlightbackground=GOLD,
            highlightthickness=1
        )

        area.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=(5, 14)
        )

        self.map = tk.Frame(
            area,
            bg="#4B171A",
            padx=12,
            pady=12
        )

        self.map.pack(
            fill="both",
            expand=True
        )

        for col in range(5):
            self.map.columnconfigure(col, weight=1)

        self.refresh()

    # =====================================
    # LOAD CUSTOMERS INTO DROPDOWN
    # =====================================

    def refresh_customer_choices(self):
        """Load the current Customers records into the table occupant dropdown."""

        customers = self.db.list_customers()

        self.customer_name_by_choice = {}
        self.customer_choice_by_name = {}

        choices = []

        for customer in customers:

            full_name = (
                f'{customer["first_name"]} '
                f'{customer["last_name"]}'
            ).strip()

            choice = (
                f'{full_name} '
                f'(Customer #{customer["customer_id"]})'
            )

            choices.append(choice)

            self.customer_name_by_choice[choice] = full_name

            self.customer_choice_by_name.setdefault(
                full_name, choice
            )

        self.occupant_box["values"] = choices

    # =====================================
    # DISPLAY TABLES
    # =====================================

    def refresh(self):

        self.refresh_customer_choices()

        for widget in self.map.winfo_children():
            widget.destroy()

        all_rows = self.db.list_tables()
        selected_filter = self.status_filter.get()

        if selected_filter != "All Tables":

            if selected_filter == "Occupied":
                rows = [
                    r for r in all_rows
                    if r["status"] in ("Occupied", "Seated")
                ]
            else:
                rows = [
                    r for r in all_rows
                    if r["status"] == selected_filter
                ]

        else:
            rows = all_rows

        if not rows:

            if not all_rows:
                message = (
                    "No tables have been added yet.\n"
                    "Use the form above to create your floor plan."
                )
            else:
                message = "No tables match this filter."

            make_label(
                self.map,
                message,
                bg="#4B171A",
                fg=MUTED_COLOR,
                font=("Georgia", 12, "italic")
            ).grid(
                row=0,
                column=0,
                columnspan=5,
                pady=35
            )

            return

        # Smaller table boxes

        for i, record in enumerate(rows):

            row, col = divmod(i, 5)

            vip = " ★" if record["is_vip"] else ""

            name = (record["occupant_name"] or "").strip()

            status = record["status"]

            if status == "Seated":
                status = "Occupied"

            if status == "Available":
                detail = ""
            else:
                detail = name if name else "Name not set"

            button = tk.Button(
                self.map,
                text=(
                    f'{record["table_number"]}{vip}\n'
                    f'{record["capacity"]} seats\n'
                    f'{status}'
                    + (f'\n{detail}' if detail else '')
                ),
                command=lambda r=record: self.select_record(r),
                bg=STATUS_COLORS.get(status, "#47734D"),
                fg="white",
                activebackground=BUTTON_HOVER,
                activeforeground="white",
                relief="raised",
                bd=2,
                font=("Georgia", 8, "bold"),
                cursor="hand2",
                width=10,
                height=5,
                wraplength=100,
                justify="center"
            )

            button.grid(
                row=row,
                column=col,
                padx=5,
                pady=5,
                sticky="nsew"
            )

    # =====================================
    # SELECT TABLE
    # =====================================

    def select_record(self, record):

        self.selected_id = record["table_id"]

        self.number.set(record["table_number"])

        self.capacity.set(str(record["capacity"]))

        status = record["status"]

        if status == "Seated":
            status = "Occupied"

        self.status.set(status)

        saved_name = (record["occupant_name"] or "").strip()

        self.occupant_name.set(
            self.customer_choice_by_name.get(saved_name, "")
        )

        self.vip.set(bool(record["is_vip"]))

    # =====================================
    # VALIDATE INPUTS
    # =====================================

    def _validated(self):

        number = self.number.get().strip()

        try:
            capacity = int(self.capacity.get())

        except ValueError:
            raise ValueError(
                "Chair capacity must be a whole number."
            )

        if not number:
            raise ValueError(
                "Please enter a table number."
            )

        if capacity < 1:
            raise ValueError(
                "Chair capacity must be at least 1."
            )

        status = self.status.get()

        selected_customer = self.occupant_name.get().strip()

        name = self.customer_name_by_choice.get(
            selected_customer, ""
        )

        if status in ("Reserved", "Occupied") and not name:

            if not self.customer_name_by_choice:
                raise ValueError(
                    "There are no customers to choose from. "
                    "Add a customer first in the Customers section."
                )

            raise ValueError(
                f"Please choose the customer who "
                f"{status.lower()} this table."
            )

        return number, capacity, status, name

    # =====================================
    # ADD TABLE
    # =====================================

    def add(self):

        try:

            number, capacity, status, name = self._validated()

            self.db.add_table(
                number,
                capacity,
                self.vip.get()
            )

            if status != "Available":

                record = self.db.connection.execute(
                    "SELECT table_id FROM tables_chairs "
                    "WHERE table_number = ?",
                    (number,)
                ).fetchone()

                self.db.update_table(
                    record["table_id"],
                    number,
                    capacity,
                    status,
                    self.vip.get(),
                    name
                )

            self.clear()
            self.refresh()

            messagebox.showinfo(
                "Success",
                "Table added successfully!",
                parent=self
            )

        except ValueError as error:

            messagebox.showerror(
                "Invalid Table",
                str(error),
                parent=self
            )

        except Exception as error:

            messagebox.showerror(
                "Could Not Add Table",
                str(error),
                parent=self
            )

    # =====================================
    # UPDATE TABLE
    # =====================================

    def update(self):

        if not self.selected_id:

            messagebox.showwarning(
                "Select Table",
                "Please select a table from the floor plan first.",
                parent=self
            )

            return

        try:

            number, capacity, status, name = self._validated()

            self.db.update_table(
                self.selected_id,
                number,
                capacity,
                status,
                self.vip.get(),
                name
            )

            self.refresh()
            self.clear()

            messagebox.showinfo(
                "Success",
                "Table updated successfully!",
                parent=self
            )

        except ValueError as error:

            messagebox.showerror(
                "Invalid Table",
                str(error),
                parent=self
            )

        except Exception as error:

            messagebox.showerror(
                "Could Not Update",
                str(error),
                parent=self
            )

    # =====================================
    # DELETE TABLE
    # =====================================

    def delete(self):

        if not self.selected_id:

            messagebox.showwarning(
                "Select Table",
                "Please select a table first.",
                parent=self
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this table?\n"
            "Its associated reservations will also be deleted.",
            parent=self
        )

        if confirm:

            try:

                self.db.delete_table(self.selected_id)

                self.clear()
                self.refresh()

                messagebox.showinfo(
                    "Success",
                    "Table deleted successfully!",
                    parent=self
                )

            except Exception as error:

                messagebox.showerror(
                    "Could Not Delete",
                    str(error),
                    parent=self
                )

    # ======================================
    # CLEAR FORM
    # ======================================

    def clear(self):

        self.selected_id = None

        self.number.set("")
        self.capacity.set("4")
        self.status.set("Available")
        self.occupant_name.set("")
        self.vip.set(False)
