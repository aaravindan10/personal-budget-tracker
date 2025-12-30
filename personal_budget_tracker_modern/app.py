import tkinter as tk
from tkinter import messagebox, filedialog
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from datetime import date
import csv

from db import init_db, add_transaction, fetch_transactions, totals, get_today_expense, get_no_spend_streak, get_setting, set_setting

class BudgetApp(ttk.Window):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title("Personal Budget Tracker")
        self.geometry("880x560")
        self.minsize(820, 520)
        init_db()

        self._build_menu()
        self._build_layout()
        self._refresh_all()

    def _build_menu(self):
        menubar = tk.Menu(self)
        self.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Export CSV...", command=self._export_csv)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.destroy)
        menubar.add_cascade(label="File", menu=file_menu)

        settings_menu = tk.Menu(menubar, tearoff=0)
        settings_menu.add_command(label="Set Daily Limit", command=self._set_limit_dialog)
        menubar.add_cascade(label="Settings", menu=settings_menu)

        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="Show Pie Chart", command=self._show_pie_chart)
        view_menu.add_command(label="Show No-Spend Streak", command=self._show_streak)
        menubar.add_cascade(label="View", menu=view_menu)

        theme_menu = tk.Menu(menubar, tearoff=0)
        for theme in ["solar","darkly","flatly","minty","superhero","cyborg","journal","sandstone","morph"]:
            theme_menu.add_command(label=theme, command=lambda t=theme: self.style.theme_use(t))
        menubar.add_cascade(label="Theme", menu=theme_menu)

    def _build_layout(self):
        top = ttk.Frame(self, padding=10)
        top.pack(fill=X)

        self.card_income = self._summary_card(top, "Total Income", "₹0.00")
        self.card_income.pack(side=LEFT, padx=(0,10), fill=X, expand=True)

        self.card_expense = self._summary_card(top, "Total Expense", "₹0.00")
        self.card_expense.pack(side=LEFT, padx=(0,10), fill=X, expand=True)

        self.card_balance = self._summary_card(top, "Balance", "₹0.00")
        self.card_balance.pack(side=LEFT, fill=X, expand=True)

        body = ttk.Frame(self, padding=10)
        body.pack(fill=BOTH, expand=True)

        lf = ttk.LabelFrame(body, text="Add Transaction", padding=12)
        lf.pack(side=LEFT, fill=Y)

        ttk.Label(lf, text="Type").grid(row=0, column=0, sticky=W, pady=4)
        self.var_type = tk.StringVar(value="expense")
        ttk.Radiobutton(lf, text="Expense", variable=self.var_type, value="expense").grid(row=0, column=1, sticky=W)
        ttk.Radiobutton(lf, text="Income", variable=self.var_type, value="income").grid(row=0, column=2, sticky=W)

        ttk.Label(lf, text="Category").grid(row=1, column=0, sticky=W, pady=4)
        self.var_cat = tk.StringVar(value="misc")
        self.cmb_cat = ttk.Combobox(lf, textvariable=self.var_cat, values=["food","rent","transport","shopping","salary","misc"], state="readonly", width=18)
        self.cmb_cat.grid(row=1, column=1, columnspan=2, sticky=EW)

        ttk.Label(lf, text="Amount").grid(row=2, column=0, sticky=W, pady=4)
        self.ent_amt = ttk.Entry(lf, width=20)
        self.ent_amt.grid(row=2, column=1, columnspan=2, sticky=EW)

        ttk.Label(lf, text="Description").grid(row=3, column=0, sticky=W, pady=4)
        self.ent_desc = ttk.Entry(lf, width=20)
        self.ent_desc.grid(row=3, column=1, columnspan=2, sticky=EW)

        ttk.Label(lf, text="Date (YYYY-MM-DD)").grid(row=4, column=0, sticky=W, pady=4)
        self.ent_date = ttk.Entry(lf, width=20)
        self.ent_date.insert(0, date.today().isoformat())
        self.ent_date.grid(row=4, column=1, columnspan=2, sticky=EW)

        ttk.Button(lf, text="Save", bootstyle=SUCCESS, command=self._save).grid(row=5, column=1, pady=10)
        ttk.Button(lf, text="Reset", command=self._reset_form).grid(row=5, column=2, pady=10)

        ttk.Separator(lf).grid(row=6, column=0, columnspan=3, sticky=EW, pady=(8,8))
        ttk.Button(lf, text="Set Daily Limit", command=self._set_limit_dialog).grid(row=7, column=0, columnspan=3, sticky=EW, pady=4)
        ttk.Button(lf, text="Show No-Spend Streak", command=self._show_streak).grid(row=8, column=0, columnspan=3, sticky=EW, pady=4)

        for i in range(3):
            lf.grid_columnconfigure(i, weight=1)

        right = ttk.Frame(body)
        right.pack(side=LEFT, fill=BOTH, expand=True, padx=(12,0))

        self.tree = ttk.Treeview(right, columns=("id","date","type","category","amount","description"), show="headings", height=14, bootstyle=INFO)
        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="Date")
        self.tree.heading("type", text="Type")
        self.tree.heading("category", text="Category")
        self.tree.heading("amount", text="Amount (₹)")
        self.tree.heading("description", text="Description")
        self.tree.column("id", width=40, anchor=CENTER)
        self.tree.column("date", width=100, anchor=CENTER)
        self.tree.column("type", width=70, anchor=CENTER)
        self.tree.column("category", width=100, anchor=CENTER)
        self.tree.column("amount", width=110, anchor=E)
        self.tree.column("description", width=220, anchor=W)

        vsb = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky=NSEW)
        vsb.grid(row=0, column=1, sticky=NS)

        btnbar = ttk.Frame(right)
        btnbar.grid(row=1, column=0, columnspan=2, sticky=EW, pady=(8,0))
        ttk.Button(btnbar, text="Refresh", command=self._refresh_all).pack(side=LEFT)
        ttk.Button(btnbar, text="Export CSV", command=self._export_csv).pack(side=LEFT, padx=6)
        ttk.Button(btnbar, text="Pie Chart", command=self._show_pie_chart).pack(side=LEFT)

        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)

        self.lbl_feedback = ttk.Label(self, text="", padding=10, font=("Segoe UI", 11))
        self.lbl_feedback.pack(fill=X, side=BOTTOM)

    def _summary_card(self, parent, title, value_text):
        card = ttk.Frame(parent, padding=10, bootstyle=SECONDARY)
        ttk.Label(card, text=title, font=("Segoe UI", 11, "bold")).pack(anchor=W)
        lbl = ttk.Label(card, text=value_text, font=("Segoe UI", 14))
        lbl.pack(anchor=W, pady=(4,0))
        card.value_label = lbl
        return card

    def _reset_form(self):
        self.var_cat.set("misc")
        self.var_type.set("expense")
        self.ent_amt.delete(0, "end")
        self.ent_desc.delete(0, "end")
        self.ent_date.delete(0, "end")
        self.ent_date.insert(0, date.today().isoformat())

    def _save(self):
        try:
            amount = float(self.ent_amt.get())
        except ValueError:
            messagebox.showerror("Invalid input", "Amount must be a number.")
            return
        if amount <= 0:
            messagebox.showerror("Invalid input", "Amount must be greater than 0.")
            return
        t_type = self.var_type.get()
        category = self.var_cat.get().strip() or "misc"
        desc = self.ent_desc.get().strip()
        date_str = self.ent_date.get().strip()

        add_transaction(t_type, category, amount, desc, date_str)
        messagebox.showinfo("Saved", "Transaction added successfully.")
        self._check_spending_limit(amount if t_type == "expense" else 0.0)
        self._reset_form()
        self._refresh_all()

    def _check_spending_limit(self, added_expense: float):
        try:
            limit = float(get_setting("daily_limit", "1000") or "1000")
        except ValueError:
            limit = 1000.0
        today_total = get_today_expense()
        if today_total > limit:
            messagebox.showwarning("Limit exceeded", f"⚠️ Today's expenses are ₹{today_total:.2f}, which exceeds your limit of ₹{limit:.2f}.")
        elif today_total > 0.8 * limit and added_expense > 0:
            messagebox.showinfo("Near limit", f"You're nearing your daily limit (₹{today_total:.2f} / ₹{limit:.2f}).")

    def _refresh_all(self):
        income, expense, balance = totals()
        self.card_income.value_label.config(text=f"₹{income:.2f}")
        self.card_expense.value_label.config(text=f"₹{expense:.2f}")
        self.card_balance.value_label.config(text=f"₹{balance:.2f}")
        self.lbl_feedback.config(text=self._balance_emoji(balance))

        for row in self.tree.get_children():
            self.tree.delete(row)
        for row in fetch_transactions():
            _id, t_type, cat, amt, desc, dte = row
            display_amt = amt if t_type == "income" else -amt
            self.tree.insert("", "end", values=(_id, dte, t_type, cat, f"{display_amt:.2f}", desc))

    def _export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            title="Export transactions to CSV"
        )
        if not path:
            return
        rows = fetch_transactions()
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id","date","type","category","amount","description"])
            for _id, t_type, cat, amt, desc, dte in rows:
                amount = amt if t_type == "income" else -amt
                writer.writerow([_id, dte, t_type, cat, amount, desc])
        messagebox.showinfo("Exported", f"Transactions exported to {path}")

    def _show_pie_chart(self):
        try:
            import matplotlib.pyplot as plt
        except Exception:
            messagebox.showerror("Matplotlib not available", "Install matplotlib to see charts:\n\n    pip install matplotlib")
            return
        rows = fetch_transactions()
        income = sum(r[3] for r in rows if r[1] == "income")
        expense = sum(r[3] for r in rows if r[1] == "expense")
        labels = ["Income", "Expense"]
        values = [income, expense]
        plt.figure()
        plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        plt.title("Income vs Expense")
        plt.axis("equal")
        plt.show()

    def _show_streak(self):
        streak = get_no_spend_streak()
        if streak == 0:
            msg = "You spent money yesterday. No current no-spend streak."
        elif streak == 1:
            msg = "🔥 1 day no-spend streak! Keep it going."
        else:
            msg = f"🔥 {streak} days no-spend streak! Awesome discipline."
        messagebox.showinfo("No-Spend Streak", msg)

    def _set_limit_dialog(self):
        win = ttk.Toplevel(self)
        win.title("Daily Spending Limit")
        win.geometry("320x140")
        ttk.Label(win, text="Daily limit (₹)").pack(pady=(12,4))
        val = tk.StringVar(value=get_setting("daily_limit", "1000") or "1000")
        ent = ttk.Entry(win, textvariable=val)
        ent.pack(padx=12, fill=X)
        def save():
            try:
                x = float(val.get())
                if x <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid", "Please enter a positive number.")
                return
            set_setting("daily_limit", str(x))
            messagebox.showinfo("Saved", f"Daily limit set to ₹{x:.2f}")
            win.destroy()
            self._refresh_all()
        ttk.Button(win, text="Save", bootstyle=SUCCESS, command=save).pack(pady=12)

    def _balance_emoji(self, balance: float) -> str:
        if balance > 5000:
            return "😊 Great job — your balance looks healthy!"
        elif balance >= 1000:
            return "😐 You're doing fine. Keep an eye on spending."
        else:
            return "😢 Low balance — consider pausing non-essentials."

if __name__ == "__main__":
    app = BudgetApp(themename="solar")
    app.mainloop()
