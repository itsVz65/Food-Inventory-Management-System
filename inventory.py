import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

import mysql.connector
from mysql.connector import Error


DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "kali123",
    "database": "inventory",
}

selected_food_id = None
waste_window = None
waste_table = None


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def show_database_error(operation, error):
    messagebox.showerror("Database Error", f"{operation}:\n{error}")


root = tk.Tk()
root.title("FOOD INVENTORY MANAGEMENT SYSTEM")
root.geometry("1150x750")
root.minsize(950, 600)
root.configure(bg="#edf1f5")

style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview",
    background="white",
    foreground="#222222",
    rowheight=30,
    fieldbackground="white",
    font=("Arial", 10),
)
style.configure(
    "Treeview.Heading",
    font=("Arial", 10, "bold"),
    background="#263746",
    foreground="white",
)
style.map(
    "Treeview",
    background=[("selected", "#2878b5")],
    foreground=[("selected", "white")],
)
style.configure("TCombobox", padding=5)

header = tk.Frame(root, bg="#263746", height=75)
header.pack(fill="x")

tk.Label(
    header,
    text="FOOD INVENTORY SYSTEM",
    font=("Arial", 21, "bold"),
    bg="#263746",
    fg="white",
).pack(pady=20)

input_frame = tk.LabelFrame(
    root,
    text="Food Items",
    font=("Arial", 11, "bold"),
    bg="#edf1f5",
    padx=15,
    pady=12,
)
input_frame.pack(fill="x", padx=20, pady=12)

tk.Label(
    input_frame, text="Food Name:", bg="#edf1f5"
).grid(row=0, column=0, padx=8, pady=8, sticky="w")
name_entry = tk.Entry(input_frame, width=22, font=("Arial", 10))
name_entry.grid(row=0, column=1, padx=8, pady=8)

tk.Label(
    input_frame, text="Quantity:", bg="#edf1f5"
).grid(row=0, column=2, padx=8, pady=8, sticky="w")
quantity_entry = tk.Entry(input_frame, width=15, font=("Arial", 10))
quantity_entry.grid(row=0, column=3, padx=8, pady=8)

tk.Label(
    input_frame, text="Unit:", bg="#edf1f5"
).grid(row=0, column=4, padx=8, pady=8, sticky="w")
unit_combo = ttk.Combobox(
    input_frame,
    values=["kg", "g", "l", "ml", "pcs", "pack", "box"],
    width=12,
    state="readonly",
)
unit_combo.grid(row=0, column=5, padx=8, pady=8)
unit_combo.set("kg")

tk.Label(
    input_frame, text="Expiry Date:", bg="#edf1f5"
).grid(row=1, column=0, padx=8, pady=8, sticky="w")
expiry_entry = tk.Entry(input_frame, width=22, font=("Arial", 10))
expiry_entry.grid(row=1, column=1, padx=8, pady=8)
expiry_entry.insert(0, "YYYY-MM-DD")

tk.Label(
    input_frame, text="Category:", bg="#edf1f5"
).grid(row=1, column=2, padx=8, pady=8, sticky="w")
category_entry = tk.Entry(input_frame, width=22, font=("Arial", 10))
category_entry.grid(row=1, column=3, padx=8, pady=8)

button_frame = tk.Frame(root, bg="#edf1f5")
button_frame.pack(pady=8)


def create_button(parent, text, command, color):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg="white",
        font=("Arial", 10, "bold"),
        width=14,
        relief="flat",
        cursor="hand2",
        padx=5,
        pady=9,
    )


def get_food_input():
    name = name_entry.get().strip()
    quantity_text = quantity_entry.get().strip()
    unit = unit_combo.get()
    expiry = expiry_entry.get().strip()
    category = category_entry.get().strip()

    if not name or not quantity_text or not category or not unit:
        messagebox.showwarning(
            "Missing Information", "Please fill all required fields."
        )
        return None

    try:
        quantity = float(quantity_text)
        if quantity <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror(
            "Invalid Quantity",
            "Enter a valid quantity greater than zero.",
        )
        return None

    if expiry in ("", "YYYY-MM-DD"):
        expiry = None
    else:
        try:
            datetime.strptime(expiry, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror(
                "Invalid Date", "Use YYYY-MM-DD format for expiry date."
            )
            return None

    return name, quantity, unit, expiry, category


def clear_fields():
    global selected_food_id
    selected_food_id = None

    name_entry.delete(0, tk.END)
    quantity_entry.delete(0, tk.END)
    expiry_entry.delete(0, tk.END)
    expiry_entry.insert(0, "YYYY-MM-DD")
    category_entry.delete(0, tk.END)
    unit_combo.set("kg")


def load_food_items():
    for row in food_table.get_children():
        food_table.delete(row)

    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT f_id, f_name, quantity, unit, f_expdate, category
            FROM food_items
            ORDER BY f_id DESC
            """
        )
        records = cursor.fetchall()
        for record in records:
            food_table.insert("", tk.END, values=record)
    except Error as error:
        show_database_error("Could not load food items", error)
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


def add_item():
    data = get_food_input()
    if data is None:
        return

    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO food_items
            (f_name, quantity, unit, f_expdate, category)
            VALUES (%s, %s, %s, %s, %s)
            """,
            data,
        )
        connection.commit()
        messagebox.showinfo("Success", "Food item added successfully.")
        clear_fields()
        load_food_items()
    except Error as error:
        show_database_error("Could not add food item", error)
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


def select_food_item(event):
    del event
    global selected_food_id

    selected = food_table.selection()
    if not selected:
        return

    values = food_table.item(selected[0], "values")
    selected_food_id = int(values[0])

    name_entry.delete(0, tk.END)
    name_entry.insert(0, values[1])

    quantity_entry.delete(0, tk.END)
    quantity_entry.insert(0, values[2])

    unit_combo.set(values[3])

    expiry_entry.delete(0, tk.END)
    expiry_entry.insert(0, values[4] if values[4] else "YYYY-MM-DD")

    category_entry.delete(0, tk.END)
    category_entry.insert(0, values[5])


def update_item():
    global selected_food_id
    if selected_food_id is None:
        messagebox.showwarning(
            "Select Item", "Please select a food item from the table first."
        )
        return

    data = get_food_input()
    if data is None:
        return

    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            UPDATE food_items
            SET f_name=%s, quantity=%s, unit=%s, f_expdate=%s, category=%s
            WHERE f_id=%s
            """,
            data + (selected_food_id,),
        )
        connection.commit()
        messagebox.showinfo("Updated", "Food item updated successfully.")
        clear_fields()
        load_food_items()
    except Error as error:
        show_database_error("Could not update food item", error)
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


def delete_item():
    global selected_food_id
    if selected_food_id is None:
        messagebox.showwarning(
            "Select Item", "Please select a food item from the table first."
        )
        return

    if not messagebox.askyesno(
        "Confirm Deletion", "Are you sure you want to delete this item?"
    ):
        return

    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM food_items WHERE f_id=%s",
            (selected_food_id,),
        )
        connection.commit()
        messagebox.showinfo("Deleted", "Food item deleted successfully.")
        clear_fields()
        load_food_items()
        if waste_window is not None and waste_window.winfo_exists():
            refresh_food_combo()
    except Error as error:
        show_database_error("Could not delete food item", error)
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


create_button(button_frame, "ADD ITEM", add_item, "#219653").pack(
    side="left", padx=10
)
create_button(button_frame, "UPDATE ITEM", update_item, "#2878b5").pack(
    side="left", padx=10
)
create_button(button_frame, "DELETE ITEM", delete_item, "#d64545").pack(
    side="left", padx=10
)
create_button(button_frame, "CLEAR", clear_fields, "#657786").pack(
    side="left", padx=10
)

table_frame = tk.LabelFrame(
    root,
    text="Available Food Items",
    font=("Arial", 11, "bold"),
    bg="#edf1f5",
    padx=10,
    pady=10,
)
table_frame.pack(fill="both", expand=True, padx=20, pady=10)

columns = ("ID", "Food Name", "Quantity", "Unit", "Expiry Date", "Category")
food_table = ttk.Treeview(
    table_frame, columns=columns, show="headings"
)
column_widths = [60, 200, 120, 90, 140, 180]
for col, width in zip(columns, column_widths):
    food_table.heading(col, text=col)
    food_table.column(col, width=width, anchor="center")

scrollbar = ttk.Scrollbar(
    table_frame, orient="vertical", command=food_table.yview
)
food_table.configure(yscrollcommand=scrollbar.set)
food_table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")
food_table.bind("<<TreeviewSelect>>", select_food_item)


def refresh_food_combo():
    if "food_combo" not in globals():
        return

    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT f_id, f_name, quantity, unit
            FROM food_items
            WHERE quantity > 0
            ORDER BY f_name
            """
        )
        records = cursor.fetchall()
        food_combo["values"] = [
            f"{record[0]} - {record[1]} ({record[2]} {record[3]})"
            for record in records
        ]
        food_combo.set("")
    except Error as error:
        show_database_error("Could not refresh food items", error)
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


def load_waste_records():
    global waste_table
    if waste_table is None or not waste_table.winfo_exists():
        return

    for row in waste_table.get_children():
        waste_table.delete(row)

    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT w_id, f_id, w_name, quantity, unit, reason
            FROM waste_record
            ORDER BY w_id DESC
            """
        )
        records = cursor.fetchall()
        for record in records:
            waste_table.insert("", tk.END, values=record)
    except Error as error:
        show_database_error("Could not load waste records", error)
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


def open_waste_window():
    global waste_window, waste_table, food_combo, waste_quantity, reason_combo

    if waste_window is not None and waste_window.winfo_exists():
        waste_window.lift()
        return

    waste_window = tk.Toplevel(root)
    waste_window.title("Food Waste Inventory")
    waste_window.geometry("1050x650")
    waste_window.configure(bg="#edf1f5")

    tk.Label(
        waste_window,
        text="WASTE RECORDS",
        font=("Arial", 20, "bold"),
        bg="#263746",
        fg="white",
        pady=20,
    ).pack(fill="x")

    waste_input = tk.LabelFrame(
        waste_window,
        text=" Add Waste Record ",
        font=("Arial", 11, "bold"),
        bg="#edf1f5",
        padx=15,
        pady=15,
    )
    waste_input.pack(fill="x", padx=20, pady=15)

    tk.Label(
        waste_input, text="Select Food:", bg="#edf1f5"
    ).grid(row=0, column=0, padx=10, pady=10)
    food_combo = ttk.Combobox(
        waste_input, width=30, state="readonly"
    )
    food_combo.grid(row=0, column=1, padx=10, pady=10)

    tk.Label(
        waste_input, text="Wasted Quantity:", bg="#edf1f5"
    ).grid(row=1, column=0, padx=10, pady=10)
    waste_quantity = tk.Entry(waste_input, width=33)
    waste_quantity.grid(row=1, column=1, padx=10, pady=10)

    tk.Label(
        waste_input, text="Reason:", bg="#edf1f5"
    ).grid(row=0, column=2, padx=10, pady=10)
    reason_combo = ttk.Combobox(
        waste_input,
        values=[
            "Expired",
            "Spoiled",
            "Damaged",
            "Overcooked",
            "Contaminated",
            "Other",
        ],
        width=25,
        state="readonly",
    )
    reason_combo.grid(row=0, column=3, padx=10, pady=10)
    reason_combo.set("Expired")

    def add_waste():
        selected_food = food_combo.get()
        quantity = waste_quantity.get().strip()
        reason = reason_combo.get()

        if not selected_food or not quantity or not reason:
            messagebox.showwarning(
                "Missing Information",
                "Please fill all waste record fields.",
            )
            return

        try:
            food_id = int(selected_food.split(" - ")[0])
            waste_amount = float(quantity)
            if waste_amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Enter a valid wasted quantity greater than zero.",
            )
            return

        connection = None
        cursor = None
        try:
            connection = get_connection()
            connection.start_transaction()
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT f_name, quantity, unit
                FROM food_items
                WHERE f_id=%s
                FOR UPDATE
                """,
                (food_id,),
            )
            food = cursor.fetchone()
            if food is None:
                raise ValueError("Selected food item no longer exists.")

            food_name, available_quantity, unit = food
            if waste_amount > float(available_quantity):
                raise ValueError(
                    f"Insufficient stock.\nAvailable: "
                    f"{available_quantity} {unit}"
                )

            cursor.execute(
                """
                UPDATE food_items
                SET quantity = quantity - %s
                WHERE f_id=%s AND quantity >= %s
                """,
                (waste_amount, food_id, waste_amount),
            )
            if cursor.rowcount != 1:
                raise ValueError(
                    "Inventory could not be reduced. Refresh the food list "
                    "and try again."
                )

            cursor.execute(
                """
                INSERT INTO waste_record
                (f_id, w_name, quantity, unit, reason)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (food_id, food_name, waste_amount, unit, reason),
            )
            connection.commit()
            messagebox.showinfo(
                "Success",
                "Waste record added successfully.\n"
                "Available inventory has been reduced.",
            )
            waste_quantity.delete(0, tk.END)
            refresh_food_combo()
            load_food_items()
            load_waste_records()
        except ValueError as error:
            if connection is not None and connection.is_connected():
                connection.rollback()
            messagebox.showerror("Waste Error", str(error))
        except Error as error:
            if connection is not None and connection.is_connected():
                connection.rollback()
            show_database_error("Could not add waste record", error)
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None and connection.is_connected():
                connection.close()

    tk.Button(
        waste_input,
        text="ADD WASTE RECORD",
        command=add_waste,
        bg="#d64545",
        fg="white",
        font=("Arial", 10, "bold"),
        padx=15,
        pady=9,
        relief="flat",
    ).grid(row=1, column=2, columnspan=2, padx=10)

    waste_table_frame = tk.LabelFrame(
        waste_window,
        text=" Waste History ",
        font=("Arial", 11, "bold"),
        bg="#edf1f5",
        padx=10,
        pady=10,
    )
    waste_table_frame.pack(
        fill="both", expand=True, padx=20, pady=10
    )

    waste_columns = (
        "Waste ID",
        "Food ID",
        "Food Name",
        "Quantity",
        "Unit",
        "Reason",
    )
    waste_table = ttk.Treeview(
        waste_table_frame,
        columns=waste_columns,
        show="headings",
    )
    for col in waste_columns:
        waste_table.heading(col, text=col)
        waste_table.column(col, anchor="center", width=150)

    waste_scrollbar = ttk.Scrollbar(
        waste_table_frame,
        orient="vertical",
        command=waste_table.yview,
    )
    waste_table.configure(yscrollcommand=waste_scrollbar.set)
    waste_table.pack(side="left", fill="both", expand=True)
    waste_scrollbar.pack(side="right", fill="y")

    refresh_food_combo()
    load_waste_records()


waste_button_frame = tk.Frame(root, bg="#edf1f5")
waste_button_frame.pack(pady=8)

tk.Button(
    waste_button_frame,
    text="OPEN WASTE RECORDS",
    command=open_waste_window,
    bg="#c07827",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=20,
    pady=10,
    relief="flat",
    cursor="hand2",
).pack()

load_food_items()
root.mainloop()
