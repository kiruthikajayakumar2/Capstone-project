import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
from datetime import datetime, timedelta
import csv
import os

class ExpenseTracker:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Personal Finance Tracker Pro")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Data file
        self.data_file = "expenses.csv"
        self.transactions = []
        
        # Categories
        self.expense_categories = ["Food & Dining", "Transportation", "Shopping", 
                                 "Entertainment", "Bills & Utilities", "Healthcare", 
                                 "Education", "Travel", "Other"]
        self.income_categories = ["Salary", "Freelance", "Business", "Investment", 
                                "Gift", "Other"]
        
        # Initialize data
        self.load_data()
        self.create_widgets()
        self.update_dashboard()
        
    
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        title_label = ttk.Label(main_frame, text="💰 Personal Finance Tracker Pro", 
                               font=("Arial", 20, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        left_frame = ttk.LabelFrame(main_frame, text="Add Transaction", padding="10")
        left_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        self.create_transaction_form(left_frame)
        
        right_frame = ttk.Frame(main_frame)
        right_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=1)
        
        self.create_dashboard(right_frame)
        
        self.notebook = ttk.Notebook(right_frame)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        # Page 1 - Analytics
        analytics_frame = ttk.Frame(self.notebook)
        self.notebook.add(analytics_frame, text="📊 Analytics")
        self.create_charts_analytics(analytics_frame)
        
        # Page 2 - Transactions
        transactions_frame = ttk.Frame(self.notebook)
        self.notebook.add(transactions_frame, text="📋 Transactions")
        self.create_transactions_table(transactions_frame)

        # Page 3 - Comparison
        comparison_frame = ttk.Frame(self.notebook)
        self.notebook.add(comparison_frame, text="📈 Comparison")
        self.create_charts_comparison(comparison_frame)

    def create_transaction_form(self, parent):
        ttk.Label(parent, text="Type:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.type_var = tk.StringVar(value="Expense")
        type_combo = ttk.Combobox(parent, textvariable=self.type_var, 
                                 values=["Expense", "Income"], state="readonly")
        type_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        type_combo.bind('<<ComboboxSelected>>', self.update_categories)
        
        ttk.Label(parent, text="Amount (₹):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.amount_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.amount_var).grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(parent, text="Category:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(parent, textvariable=self.category_var, 
                                          values=self.expense_categories, state="readonly")
        self.category_combo.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(parent, text="Description:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.description_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.description_var).grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(parent, text="Date:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(parent, textvariable=self.date_var).grid(row=4, column=1, sticky=(tk.W, tk.E), pady=5)
        
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Add Transaction", 
                  command=self.add_transaction).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear Form", 
                  command=self.clear_form).pack(side=tk.LEFT, padx=5)
        
        export_frame = ttk.LabelFrame(parent, text="Data Management", padding="10")
        export_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=20)
        ttk.Button(export_frame, text="Export CSV", 
                  command=self.export_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(export_frame, text="Import CSV", 
                  command=self.import_data).pack(side=tk.LEFT, padx=5)
        
        filter_frame = ttk.LabelFrame(parent, text="Filters", padding="10")
        filter_frame.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=20)
        ttk.Label(filter_frame, text="Period:").grid(row=0, column=0, sticky=tk.W)
        self.period_var = tk.StringVar(value="All Time")
        period_combo = ttk.Combobox(filter_frame, textvariable=self.period_var,
                                   values=["All Time", "Last 7 days", "Last 30 days", "Last 90 days"],
                                   state="readonly")
        period_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        period_combo.bind('<<ComboboxSelected>>', lambda e: (self.update_dashboard(), self.update_transactions_table(), self.update_charts()))
        parent.columnconfigure(1, weight=1)
        
    def create_dashboard(self, parent):
        dashboard_frame = ttk.LabelFrame(parent, text="Financial Overview", padding="10")
        dashboard_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        dashboard_frame.columnconfigure((0, 1, 2, 3), weight=1)
        
        self.income_label = ttk.Label(dashboard_frame, text="Total Income\n₹0.00", 
                                     font=("Arial", 12, "bold"), foreground="green")
        self.income_label.grid(row=0, column=0, padx=10, pady=10)
        
        self.expense_label = ttk.Label(dashboard_frame, text="Total Expenses\n₹0.00", 
                                      font=("Arial", 12, "bold"), foreground="red")
        self.expense_label.grid(row=0, column=1, padx=10, pady=10)
        
        self.balance_label = ttk.Label(dashboard_frame, text="Net Balance\n₹0.00", 
                                      font=("Arial", 12, "bold"), foreground="blue")
        self.balance_label.grid(row=0, column=2, padx=10, pady=10)
        
        self.count_label = ttk.Label(dashboard_frame, text="Transactions\n0", 
                                    font=("Arial", 12, "bold"), foreground="purple")
        self.count_label.grid(row=0, column=3, padx=10, pady=10)
        
    
    def create_charts_analytics(self, parent):
        self.fig1, (self.ax1, self.ax2, self.ax3) = plt.subplots(1, 3, figsize=(14, 4))
        self.fig1.patch.set_facecolor('#f0f0f0')
        self.canvas1 = FigureCanvasTkAgg(self.fig1, parent)
        self.canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def create_charts_comparison(self, parent):
        self.fig2, (self.ax4, self.ax5) = plt.subplots(1, 2, figsize=(12, 4))
        self.fig2.patch.set_facecolor('#f0f0f0')
        self.canvas2 = FigureCanvasTkAgg(self.fig2, parent)
        self.canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def create_transactions_table(self, parent):
        columns = ("Date", "Type", "Category", "Description", "Amount")
        self.tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<Double-1>", self.edit_transaction)
        self.tree.bind("<Delete>", self.delete_transaction)
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Edit Selected", command=lambda: self.edit_transaction(None)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Selected", command=lambda: self.delete_transaction(None)).pack(side=tk.LEFT, padx=5)

    def update_categories(self, event=None):
        transaction_type = self.type_var.get()
        if transaction_type == "Income":
            self.category_combo.configure(values=self.income_categories)
        else:
            self.category_combo.configure(values=self.expense_categories)
        self.category_var.set("")
        
    def add_transaction(self):
        try:
            amount = float(self.amount_var.get())
            category = self.category_var.get()
            description = self.description_var.get()
            date_str = self.date_var.get()
            transaction_type = self.type_var.get()
            if not category:
                messagebox.showwarning("Input Error", "Please select a category.")
                return
            datetime.strptime(date_str, "%Y-%m-%d")
            transaction = {
                "Date": date_str,
                "Type": transaction_type,
                "Category": category,
                "Description": description,
                "Amount": amount if transaction_type == "Income" else -amount
            }
            self.transactions.append(transaction)
            self.save_data()
            self.update_dashboard()
            self.update_transactions_table()
            self.update_charts()
            self.clear_form()
            messagebox.showinfo("Success", "Transaction added successfully!")
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid values.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
        
    def clear_form(self):
        self.amount_var.set("")
        self.category_var.set("")
        self.description_var.set("")
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        
    def get_filtered_transactions(self):
        period = self.period_var.get()
        filtered = self.transactions.copy()
        if period != "All Time":
            days_map = {"Last 7 days": 7, "Last 30 days": 30, "Last 90 days": 90}
            days = days_map[period]
            cutoff_date = datetime.now() - timedelta(days=days)
            filtered = [t for t in filtered if datetime.strptime(t["Date"], "%Y-%m-%d") >= cutoff_date]
        return filtered
        
    def update_dashboard(self):
        transactions = self.get_filtered_transactions()
        if not transactions:
            self.income_label.config(text="Total Income\n₹0.00")
            self.expense_label.config(text="Total Expenses\n₹0.00")
            self.balance_label.config(text="Net Balance\n₹0.00")
            self.count_label.config(text="Transactions\n0")
            return
        df = pd.DataFrame(transactions)
        income = df[df["Amount"] > 0]["Amount"].sum()
        expenses = abs(df[df["Amount"] < 0]["Amount"].sum())
        balance = income - expenses
        count = len(df)
        self.income_label.config(text=f"Total Income\n₹{income:.2f}")
        self.expense_label.config(text=f"Total Expenses\n₹{expenses:.2f}")
        balance_color = "green" if balance >= 0 else "red"
        self.balance_label.config(text=f"Net Balance\n₹{balance:.2f}", foreground=balance_color)
        self.count_label.config(text=f"Transactions\n{count}")
        
    def update_transactions_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        transactions = self.get_filtered_transactions()
        for transaction in reversed(transactions):
            amount_display = f"₹{abs(transaction['Amount']):.2f}"
            if transaction['Amount'] < 0:
                amount_display = f"-{amount_display}"
            else:
                amount_display = f"+{amount_display}"
            self.tree.insert("", tk.END, values=(
                transaction["Date"],
                transaction["Type"],
                transaction["Category"],
                transaction["Description"],
                amount_display
            ))
            
    
    def update_charts(self):
        self.update_analytics_charts()
        self.update_comparison_charts()

    def update_analytics_charts(self):
        transactions = self.get_filtered_transactions()
        for ax in [self.ax1, self.ax2, self.ax3]:
            ax.clear()

        if not transactions:
            for ax in [self.ax1, self.ax2, self.ax3]:
                ax.text(0.5, 0.5, 'No data available', ha='center', va='center')
            self.canvas1.draw()
            return

        df = pd.DataFrame(transactions)
        df["Date"] = pd.to_datetime(df["Date"])

        
        # Expense Bar by Category
        expenses_df = df[df["Amount"] < 0]
        if not expenses_df.empty:
            expense_by_category = expenses_df.groupby("Category")["Amount"].sum().abs()
            self.ax1.bar(expense_by_category.index, expense_by_category.values, color="red", alpha=0.7)
            self.ax1.set_title("Expenses by Category")
            # Rotate labels, smaller font to avoid overlap
            self.ax1.tick_params(axis='x', rotation=30, labelsize=8)
            self.fig1.autofmt_xdate(rotation=30)
            self.fig1.tight_layout()
        else:
            self.ax1.text(0.3, 0.3, 'No expense data', ha='center', va='center')

        # Income Bar by Category
        income_df = df[df["Amount"] > 0]
        if not income_df.empty:
            income_by_category = income_df.groupby("Category")["Amount"].sum()
            self.ax2.bar(income_by_category.index, income_by_category.values, color="green", alpha=0.7)
            self.ax2.set_title("Income by Category")
            self.ax2.tick_params(axis='x', rotation=45)
        else:
            self.ax2.text(0.5, 0.5, 'No income data', ha='center', va='center')

        # Daily Spending Trend (Bar by Date)
        daily_expenses = df[df["Amount"] < 0].groupby(df["Date"].dt.date)["Amount"].sum().abs()
        if not daily_expenses.empty:
            self.ax3.bar(daily_expenses.index, daily_expenses.values, color="orange", alpha=0.7)
            self.ax3.set_title("Daily Spending Trend")
            self.ax3.tick_params(axis='x', rotation=45)
        else:
            self.ax3.text(0.5, 0.5, 'No expense data', ha='center', va='center')

        self.fig1.tight_layout()
        self.canvas1.draw()

    def update_comparison_charts(self):
        transactions = self.get_filtered_transactions()
        for ax in [self.ax4, self.ax5]:
            ax.clear()

        if not transactions:
            for ax in [self.ax4, self.ax5]:
                ax.text(0.5, 0.5, 'No data available', ha='center', va='center')
            self.canvas2.draw()
            return

        df = pd.DataFrame(transactions)
        df["Date"] = pd.to_datetime(df["Date"])

        # Income vs Expenses (total bar)
        income_total = df[df["Amount"] > 0]["Amount"].sum()
        expense_total = abs(df[df["Amount"] < 0]["Amount"].sum())
        self.ax4.bar(["Income", "Expenses"], [income_total, expense_total],
                     color=["green", "red"], alpha=0.7)
        self.ax4.set_title("Income vs Expenses")

        # Month-wise Income & Expenses (Grouped Bar)
        monthly = df.groupby([df["Date"].dt.to_period("M"), "Type"])["Amount"].sum().unstack(fill_value=0)
        if not monthly.empty:
            monthly = monthly.rename(columns=lambda x: "Expenses" if x == "Expense" else "Income")
            month_names = [d.strftime("%B") for d in monthly.index.to_timestamp()]
            x = range(len(monthly))
            self.ax5.bar([i - 0.2 for i in x], monthly.get("Expenses", [0]*len(x)).abs(), width=0.4, label="Expenses", color="red", alpha=0.7)
            self.ax5.bar([i + 0.2 for i in x], monthly.get("Income", [0]*len(x)), width=0.4, label="Income", color="green", alpha=0.7)
            self.ax5.set_xticks(x)
            self.ax5.set_xticklabels(month_names, rotation=45)
            self.ax5.set_title("Month-wise Income & Expenses")
            self.ax5.legend()
        else:
            self.ax5.text(0.5, 0.5, 'No monthly data', ha='center', va='center')

        self.fig2.tight_layout()
        self.canvas2.draw()

    def edit_transaction(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            item = self.tree.item(selected_item[0])
            values = item["values"]
            self.date_var.set(values[0])
    def delete_transaction(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            result = messagebox.askyesno("Confirm Delete", 
                                       "Are you sure you want to delete this transaction?")
            if result:
                item = self.tree.item(selected_item[0])
                values = item["values"]
                
                # Find and remove the transaction from the list
                for i, transaction in enumerate(self.transactions):
                    if (transaction["Date"] == values[0] and 
                        transaction["Type"] == values[1] and
                        transaction["Category"] == values[2] and
                        transaction["Description"] == values[3]):
                        del self.transactions[i]
                        break
                
                self.save_data()
                self.update_dashboard()
                self.update_transactions_table()
                self.update_charts()
                messagebox.showinfo("Success", "Transaction deleted successfully!")
                
    def load_data(self):
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', newline='', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    self.transactions = []
                    for row in reader:
                        self.transactions.append({
                            "Date": row["Date"],
                            "Type": row["Type"],
                            "Category": row["Category"],
                            "Description": row["Description"],
                            "Amount": float(row["Amount"])
                        })
        except Exception as e:
            messagebox.showerror("Error", f"Error loading data: {str(e)}")
            
    def save_data(self):
        try:
            with open(self.data_file, 'w', newline='', encoding='utf-8') as file:
                if self.transactions:
                    fieldnames = ["Date", "Type", "Category", "Description", "Amount"]
                    writer = csv.DictWriter(file, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(self.transactions)
        except Exception as e:
            messagebox.showerror("Error", f"Error saving data: {str(e)}")
            
    def export_data(self):
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            if filename:
                with open(filename, 'w', newline='', encoding='utf-8') as file:
                    if self.transactions:
                        fieldnames = ["Date", "Type", "Category", "Description", "Amount"]
                        writer = csv.DictWriter(file, fieldnames=fieldnames)
                        writer.writeheader()
                        writer.writerows(self.transactions)
                        messagebox.showinfo("Success", f"Data exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Error exporting data: {str(e)}")
            
    def import_data(self):
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            if filename:
                with open(filename, 'r', newline='', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    imported_transactions = []
                    for row in reader:
                        imported_transactions.append({
                            "Date": row["Date"],
                            "Type": row["Type"],
                            "Category": row["Category"],
                            "Description": row["Description"],
                            "Amount": float(row["Amount"])
                        })
                    
                self.transactions.extend(imported_transactions)
                self.save_data()
                self.update_dashboard()
                self.update_transactions_table()
                self.update_charts()
                messagebox.showinfo("Success", f"Imported {len(imported_transactions)} transactions")
        except Exception as e:
            messagebox.showerror("Error", f"Error importing data: {str(e)}")
            
    def run(self):
        # Initial updates
        self.update_transactions_table()
        self.update_charts()
        self.root.mainloop()

if __name__ == "__main__":
    app = ExpenseTracker()
    app.run()


            
