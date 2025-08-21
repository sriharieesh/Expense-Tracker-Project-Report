import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import matplotlib.pyplot as plt
import csv
from datetime import datetime

# --- Database Setup ---
conn = sqlite3.connect("database.db")
c = conn.cursor()
c.execute("""CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    category TEXT,
    amount REAL,
    description TEXT
)""")
conn.commit()

# --- Functions ---
def add_expense():
    date = date_entry.get()
    category = category_entry.get()
    amount = amount_entry.get()
    description = desc_entry.get()

    if not date or not category or not amount:
        messagebox.showerror("Error", "Please fill all required fields!")
        return

    try:
        float(amount)
    except ValueError:
        messagebox.showerror("Error", "Amount must be a number!")
        return

    c.execute("INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)",
              (date, category, amount, description))
    conn.commit()
    messagebox.showinfo("Success", "Expense added successfully!")
    clear_entries()
    view_expenses()

def view_expenses():
    for row in tree.get_children():
        tree.delete(row)
    c.execute("SELECT * FROM expenses")
    rows = c.fetchall()
    for row in rows:
        tree.insert("", tk.END, values=row)

def clear_entries():
    date_entry.delete(0, tk.END)
    category_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)
    desc_entry.delete(0, tk.END)

def export_csv():
    filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")])
    if filename:
        c.execute("SELECT * FROM expenses")
        rows = c.fetchall()
        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Date", "Category", "Amount", "Description"])
            writer.writerows(rows)
        messagebox.showinfo("Exported", "Expenses exported successfully!")

def show_pie_chart():
    c.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    data = c.fetchall()
    if not data:
        messagebox.showerror("Error", "No data to display!")
        return
    categories = [row[0] for row in data]
    amounts = [row[1] for row in data]
    plt.pie(amounts, labels=categories, autopct="%1.1f%%")
    plt.title("Expenses by Category")
    plt.show()

def check_budget():
    budget = float(budget_entry.get())
    c.execute("SELECT SUM(amount) FROM expenses")
    total = c.fetchone()[0]
    if total and total > budget:
        messagebox.showwarning("Alert", f"Budget exceeded! Total = {total}")
    else:
        messagebox.showinfo("Info", f"Total = {total} (Within Budget)")

# --- GUI ---
root = tk.Tk()
root.title("Personal Expense Tracker")
root.geometry("800x600")

# Input Frame
frame = tk.Frame(root)
frame.pack(pady=10)

tk.Label(frame, text="Date (YYYY-MM-DD):").grid(row=0, column=0)
date_entry = tk.Entry(frame)
date_entry.grid(row=0, column=1)

tk.Label(frame, text="Category:").grid(row=1, column=0)
category_entry = tk.Entry(frame)
category_entry.grid(row=1, column=1)

tk.Label(frame, text="Amount:").grid(row=2, column=0)
amount_entry = tk.Entry(frame)
amount_entry.grid(row=2, column=1)

tk.Label(frame, text="Description:").grid(row=3, column=0)
desc_entry = tk.Entry(frame)
desc_entry.grid(row=3, column=1)

tk.Button(frame, text="Add Expense", command=add_expense).grid(row=4, column=0, columnspan=2, pady=5)

# Budget Frame
budget_frame = tk.Frame(root)
budget_frame.pack(pady=10)
tk.Label(budget_frame, text="Set Budget:").grid(row=0, column=0)
budget_entry = tk.Entry(budget_frame)
budget_entry.grid(row=0, column=1)
tk.Button(budget_frame, text="Check Budget", command=check_budget).grid(row=0, column=2)

# Table Frame
tree = ttk.Treeview(root, columns=("ID","Date","Category","Amount","Description"), show="headings")
tree.pack(pady=20, fill="both", expand=True)
for col in ("ID","Date","Category","Amount","Description"):
    tree.heading(col, text=col)

# Buttons
tk.Button(root, text="View Expenses", command=view_expenses).pack(pady=5)
tk.Button(root, text="Export CSV", command=export_csv).pack(pady=5)
tk.Button(root, text="Category Pie Chart", command=show_pie_chart).pack(pady=5)

root.mainloop()
