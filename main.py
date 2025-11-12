import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from PIL import Image, ImageTk
import mysql.connector
from mysql.connector import Error
from decimal import Decimal

# ---------- CONFIGURATION ----------
ASSET_FOLDER = "assets"
ICON_SIZE = (40, 40)
ICON_EXTENSIONS = [".png", ".jpg", ".jpeg"]

# ---------- DATABASE ----------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "VolkswagenGTI12@",
    "database": "banking_system_db",
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

# ---------- HELPER FUNCTIONS ----------
def load_icon(filename_base, size=ICON_SIZE):
    for ext in ICON_EXTENSIONS:
        path = os.path.join(ASSET_FOLDER, filename_base + ext)
        if os.path.exists(path):
            img = Image.open(path)
            img = img.resize(size, Image.LANCZOS)
            return ImageTk.PhotoImage(img)
    print(f"Warning: Icon file {filename_base} not found!")
    return None

# ---------- MAIN APP CLASS ----------
class BankingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Banking Management System")
        self.geometry("950x650")
        self.configure(bg="#f0f2f5")

        # Icons
        self.icons = {}
        self.load_icons()

        # Users
        self.users = []
        self.current_user = None

        # GUI
        self.create_header()
        self.create_body()
        self.create_footer()

        # Load users and transactions
        self.load_users_from_db()

    # ---------- ICONS ----------
    def load_icons(self):
        icon_names = ["admin", "user", "add_user", "transaction", "exit"]
        for name in icon_names:
            self.icons[name] = load_icon(name)

    # ---------- GUI COMPONENTS ----------
    def create_header(self):
        header = tk.Frame(self, bg="#1f2937", height=60)
        header.pack(side="top", fill="x")
        admin_icon = self.icons.get("admin")
        if admin_icon:
            tk.Label(header, image=admin_icon, bg="#1f2937").pack(side="left", padx=10)
        tk.Label(header, text="Banking Management System",
                 bg="#1f2937", fg="white", font=("Helvetica", 18, "bold")).pack(side="left", padx=10)

    def create_body(self):
        self.body_frame = tk.Frame(self, bg="#f0f2f5")
        self.body_frame.pack(fill="both", expand=True)
        self.show_main_menu()

    def create_footer(self):
        footer = tk.Frame(self, bg="#1f2937", height=30)
        footer.pack(side="bottom", fill="x")
        tk.Label(footer, text="© 2025 BankingApp Inc.", bg="#1f2937", fg="white").pack()

    def clear_body(self):
        for widget in self.body_frame.winfo_children():
            widget.destroy()

    # ---------- LOAD USERS ----------
    def load_users_from_db(self):
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM customers")
            self.users = cursor.fetchall()
            for u in self.users:
                u['transactions'] = []
            self.load_transactions_from_db()
        except Error as e:
            messagebox.showerror("Database Error", f"Error loading users: {e}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    def load_transactions_from_db(self):
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM transactions ORDER BY transaction_id ASC")
            transactions = cursor.fetchall()
            for t in transactions:
                user = next((u for u in self.users if u['customer_id'] == t['customer_id']), None)
                if user:
                    user['transactions'].append({
                        "type": t['type'],
                        "amount": float(t['amount']),
                        "balance": float(t['balance'])
                    })
        except Error as e:
            messagebox.showerror("Database Error", f"Error loading transactions: {e}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    # ---------- MAIN MENU ----------
    def show_main_menu(self):
        self.clear_body()
        tk.Label(self.body_frame, text="Welcome! Choose an option:",
                 bg="#f0f2f5", font=("Helvetica", 16, "bold")).pack(pady=20)
        button_frame = tk.Frame(self.body_frame, bg="#f0f2f5")
        button_frame.pack(pady=10)

        buttons = [
            ("Add User", self.add_user, "add_user"),
            ("Sign In", self.user_login, "user"),
            ("Admin", self.admin_screen, "admin"),
            ("Exit", self.exit_app, "exit")
        ]
        for i, (text, command, icon_key) in enumerate(buttons):
            icon = self.icons.get(icon_key)
            tk.Button(button_frame, text=text, image=icon, compound="left",
                      bg="#3b82f6", fg="white", font=("Helvetica", 12, "bold"),
                      padx=10, pady=5, command=command).grid(row=i, column=0, pady=5, sticky="ew")

    # ---------- ADD USER ----------
    def add_user(self):
        self.clear_body()
        tk.Label(self.body_frame, text="Add New User", bg="#f0f2f5",
                 font=("Helvetica", 16, "bold")).pack(pady=10)
        form_frame = tk.Frame(self.body_frame, bg="#f0f2f5")
        form_frame.pack(pady=5)

        tk.Label(form_frame, text="Username:", bg="#f0f2f5").grid(row=0, column=0, sticky="w")
        username_entry = tk.Entry(form_frame)
        username_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(form_frame, text="Email:", bg="#f0f2f5").grid(row=1, column=0, sticky="w")
        email_entry = tk.Entry(form_frame)
        email_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(form_frame, text="Password:", bg="#f0f2f5").grid(row=2, column=0, sticky="w")
        password_entry = tk.Entry(form_frame, show="*")
        password_entry.grid(row=2, column=1, padx=5, pady=2)

        tk.Button(form_frame, text="Save User", bg="#3b82f6", fg="white",
                  font=("Helvetica", 12, "bold"),
                  command=lambda: self.save_user(username_entry.get(), email_entry.get(), password_entry.get())
                  ).grid(row=3, column=0, columnspan=2, pady=10)

        tk.Button(self.body_frame, text="Back to Menu", bg="#6b7280", fg="white",
                  command=self.show_main_menu).pack(pady=10)

    # ---------- SAVE USER ----------
    def save_user(self, username, email, password):
        if not username.strip() or not email.strip() or not password.strip():
            messagebox.showwarning("Input Error", "All fields are required!")
            return
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM customers WHERE name=%s OR email=%s", (username, email))
            if cursor.fetchone():
                messagebox.showwarning("Duplicate User", "Username or Email already exists!")
                return
            sql = "INSERT INTO customers (name, email, password, balance) VALUES (%s,%s,%s,%s)"
            cursor.execute(sql, (username, email, password, 0.00))
            conn.commit()
            customer_id = cursor.lastrowid
            self.users.append({
                "customer_id": customer_id,
                "name": username,
                "email": email,
                "password": password,
                "balance": 0.0,
                "transactions": []
            })
            messagebox.showinfo("Success", f"User '{username}' created successfully!")
            self.show_main_menu()
        except Error as e:
            messagebox.showerror("Database Error", f"Error saving user: {e}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    # ---------- LOGIN ----------
    def user_login(self):
        self.clear_body()
        tk.Label(self.body_frame, text="User Login", bg="#f0f2f5",
                 font=("Helvetica", 16, "bold")).pack(pady=10)
        tk.Label(self.body_frame, text="Username:", bg="#f0f2f5").pack(pady=5)
        username_entry = tk.Entry(self.body_frame)
        username_entry.pack(pady=5)
        tk.Label(self.body_frame, text="Password:", bg="#f0f2f5").pack(pady=5)
        password_entry = tk.Entry(self.body_frame, show="*")
        password_entry.pack(pady=5)
        tk.Button(self.body_frame, text="Login", bg="#10b981", fg="white",
                  font=("Helvetica", 12, "bold"),
                  command=lambda: self.login_user(username_entry.get(), password_entry.get())
                  ).pack(pady=10)
        tk.Button(self.body_frame, text="Back to Menu", bg="#6b7280", fg="white",
                  command=self.show_main_menu).pack(pady=10)

    def login_user(self, username, password):
        user = next((u for u in self.users if u["name"] == username and u["password"] == password), None)
        if user:
            self.current_user = user
            messagebox.showinfo("Login Success", f"Welcome back, {username}!")
            self.transaction_screen()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password!")

    # ---------- TRANSACTION DASHBOARD ----------
    def transaction_screen(self):
        if not self.current_user:
            messagebox.showwarning("Access Denied", "Please log in first!")
            return

        self.clear_body()
        tk.Label(self.body_frame, text=f"Welcome {self.current_user['name']}",
                 bg="#f0f2f5", font=("Helvetica", 16, "bold")).pack(pady=10)

        # Balance display
        self.balance_var = tk.StringVar()
        self.balance_var.set(f"Current Balance: R {float(self.current_user['balance']):.2f}")
        tk.Label(self.body_frame, textvariable=self.balance_var, bg="#f0f2f5",
                 font=("Helvetica", 14, "bold")).pack(pady=5)

        # Transaction buttons
        button_frame = tk.Frame(self.body_frame, bg="#f0f2f5")
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="Deposit", bg="#22c55e", fg="white", width=15,
                  command=self.deposit_screen).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(button_frame, text="Withdraw", bg="#ef4444", fg="white", width=15,
                  command=self.withdraw_screen).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(button_frame, text="Transfer", bg="#f97316", fg="white", width=15,
                  command=self.transfer_screen).grid(row=0, column=2, padx=5, pady=5)
        tk.Button(button_frame, text="Logout", bg="#6b7280", fg="white", width=15,
                  command=self.logout_user).grid(row=1, column=0, columnspan=3, pady=10)

        # Transaction history (scrollable)
        history_frame = tk.Frame(self.body_frame, bg="#f0f2f5")
        history_frame.pack(pady=10, fill="both", expand=True)
        tk.Label(history_frame, text="Transaction History", bg="#f0f2f5",
                 font=("Helvetica", 14, "bold")).pack(pady=5)

        self.transaction_tree_frame = tk.Frame(history_frame)
        self.transaction_tree_frame.pack(fill="both", expand=True)

        columns = ("Type", "Amount", "Balance")
        self.transaction_tree = ttk.Treeview(self.transaction_tree_frame, columns=columns, show="headings")
        for col in columns:
            self.transaction_tree.heading(col, text=col)
            self.transaction_tree.column(col, width=150, anchor="center")

        scrollbar = ttk.Scrollbar(self.transaction_tree_frame, orient="vertical", command=self.transaction_tree.yview)
        self.transaction_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.transaction_tree.pack(fill="both", expand=True)

        self.refresh_transaction_history()

    def show_transaction_header(self):
        tk.Label(self.body_frame, text=f"Welcome {self.current_user['name']} - {self.balance_var.get() if hasattr(self, 'balance_var') else 'Current Balance: R 0.00'}",
                 bg="#f0f2f5", font=("Helvetica", 16, "bold")).pack(pady=10)
        if not hasattr(self, 'balance_var'):
            self.balance_var = tk.StringVar(value="Current Balance: R 0.00")
            self.refresh_balance_display()

    # ---------- TRANSACTIONS (Deposit, Withdraw, Transfer) ----------
    def deposit_screen(self):
        self.clear_body()
        self.show_transaction_header()  # Shared header for consistency

        # Input form
        form_frame = tk.Frame(self.body_frame, bg="#f0f2f5")
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Amount to Deposit:", bg="#f0f2f5", font=("Helvetica", 12)).grid(row=0, column=0, sticky="w", pady=5)
        amount_entry = tk.Entry(form_frame, font=("Helvetica", 12), width=15)
        amount_entry.grid(row=0, column=1, padx=5, pady=5)

        # Buttons
        button_frame = tk.Frame(self.body_frame, bg="#f0f2f5")
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="Confirm Deposit", bg="#22c55e", fg="white", font=("Helvetica", 12, "bold"),
                  command=lambda: self.process_deposit(amount_entry.get(), lambda: self.transaction_screen())).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Back", bg="#6b7280", fg="white", font=("Helvetica", 12),
                  command=self.transaction_screen).grid(row=0, column=1, padx=10)

    def process_deposit(self, amount_str, on_success_callback):
        if not amount_str.strip():
            messagebox.showwarning("Input Error", "Please enter an amount.")
            return

        # Validate input
        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid positive number.")
            return

        print(f"DEBUG: Attempting deposit of R{amount} for user {self.current_user['name']}")

        # Update in-memory balance
        old_balance = Decimal(str(self.current_user['balance']))  # Use Decimal for precision
        self.current_user['balance'] = float(old_balance + amount)  # Store as float for GUI, but use Decimal for ops

        # Update database
        conn = None
        try:
            conn = get_connection()
            if not conn.is_connected():
                raise Error("Connection failed")
            print(f"DEBUG: DB connected for deposit")

            cursor = conn.cursor()
            cursor.execute(
                "UPDATE customers SET balance=%s WHERE customer_id=%s",
                (self.current_user['balance'], self.current_user['customer_id'])
            )
            updated_rows = cursor.rowcount
            print(f"DEBUG: Deposit balance update affected {updated_rows} rows")

            cursor.execute(
                "INSERT INTO transactions (customer_id, type, amount, balance) VALUES (%s,%s,%s,%s)",
                (self.current_user['customer_id'], "Deposit", float(amount), self.current_user['balance'])
            )
            print(f"DEBUG: Deposit transaction inserted")

            conn.commit()
        except Error as e:
            print(f"DEBUG ERROR (Deposit): {e}")
            messagebox.showerror("Database Error", f"Error saving deposit: {e}")
            self.current_user['balance'] = float(old_balance)
            return
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

        # Update history
        self.current_user['transactions'].append({
            "type": "Deposit",
            "amount": float(amount),
            "balance": self.current_user['balance']
        })
        messagebox.showinfo("Success", f"R {amount} deposited! New balance: R {self.current_user['balance']:.2f}")
        self.refresh_balance_display()  # Immediate GUI update
        on_success_callback()  # Back to transaction screen

    def withdraw_screen(self):
        self.clear_body()
        self.show_transaction_header()

        # Input form
        form_frame = tk.Frame(self.body_frame, bg="#f0f2f5")
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Amount to Withdraw:", bg="#f0f2f5", font=("Helvetica", 12)).grid(row=0, column=0, sticky="w", pady=5)
        amount_entry = tk.Entry(form_frame, font=("Helvetica", 12), width=15)
        amount_entry.grid(row=0, column=1, padx=5, pady=5)

        # Current balance label
        balance_label = tk.Label(form_frame, text=f"Current Balance: R {self.current_user['balance']:.2f}", bg="#f0f2f5", font=("Helvetica", 10))
        balance_label.grid(row=1, column=0, columnspan=2, pady=5)

        # Buttons
        button_frame = tk.Frame(self.body_frame, bg="#f0f2f5")
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="Confirm Withdraw", bg="#ef4444", fg="white", font=("Helvetica", 12, "bold"),
                  command=lambda: self.process_withdraw(amount_entry.get(), lambda: self.transaction_screen())).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Back", bg="#6b7280", fg="white", font=("Helvetica", 12),
                  command=self.transaction_screen).grid(row=0, column=1, padx=10)

    def process_withdraw(self, amount_str, on_success_callback):
        if not amount_str.strip():
            messagebox.showwarning("Input Error", "Please enter an amount.")
            return

        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid positive number.")
            return

        if amount > Decimal(str(self.current_user['balance'])):
            messagebox.showerror("Insufficient Funds", "You don't have enough balance.")
            return

        print(f"DEBUG: Attempting withdraw of R{amount} for user {self.current_user['name']}")

        old_balance = Decimal(str(self.current_user['balance']))
        self.current_user['balance'] = float(old_balance - amount)

        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE customers SET balance=%s WHERE customer_id=%s",
                (self.current_user['balance'], self.current_user['customer_id'])
            )
            print(f"DEBUG: Withdraw balance update affected {cursor.rowcount} rows")

            cursor.execute(
                "INSERT INTO transactions (customer_id, type, amount, balance) VALUES (%s,%s,%s,%s)",
                (self.current_user['customer_id'], 'Withdraw', float(amount), self.current_user['balance'])
            )
            print(f"DEBUG: Withdraw transaction inserted")

            conn.commit()
        except Error as e:
            print(f"DEBUG ERROR (Withdraw): {e}")
            messagebox.showerror("Database Error", f"Error saving withdrawal: {e}")
            self.current_user['balance'] = float(old_balance)
            return
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

        self.current_user['transactions'].append({
            "type": "Withdraw",
            "amount": float(amount),
            "balance": self.current_user['balance']
        })
        messagebox.showinfo("Success", f"R {amount} withdrawn! New balance: R {self.current_user['balance']:.2f}")
        self.refresh_balance_display()
        on_success_callback()

    def transfer_screen(self):
        self.clear_body()
        self.show_transaction_header()

        # Input form
        form_frame = tk.Frame(self.body_frame, bg="#f0f2f5")
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Recipient Username:", bg="#f0f2f5", font=("Helvetica", 12)).grid(row=0, column=0, sticky="w", pady=5)
        recipient_entry = tk.Entry(form_frame, font=("Helvetica", 12), width=15)
        recipient_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Amount to Transfer:", bg="#f0f2f5", font=("Helvetica", 12)).grid(row=1, column=0, sticky="w", pady=5)
        amount_entry = tk.Entry(form_frame, font=("Helvetica", 12), width=15)
        amount_entry.grid(row=1, column=1, padx=5, pady=5)

        # Current balance label
        balance_label = tk.Label(form_frame, text=f"Current Balance: R {self.current_user['balance']:.2f}", bg="#f0f2f5", font=("Helvetica", 10))
        balance_label.grid(row=2, column=0, columnspan=2, pady=5)

        # Buttons
        button_frame = tk.Frame(self.body_frame, bg="#f0f2f5")
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="Confirm Transfer", bg="#f97316", fg="white", font=("Helvetica", 12, "bold"),
                  command=lambda: self.process_transfer(recipient_entry.get(), amount_entry.get(), lambda: self.transaction_screen())).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Back", bg="#6b7280", fg="white", font=("Helvetica", 12),
                  command=self.transaction_screen).grid(row=0, column=1, padx=10)

    def process_transfer(self, recipient_name, amount_str, on_success_callback):
        if not recipient_name.strip() or not amount_str.strip():
            messagebox.showwarning("Input Error", "Please enter recipient and amount.")
            return

        recipient = next((u for u in self.users if u['name'] == recipient_name), None)
        if not recipient:
            messagebox.showerror("Not Found", "Recipient not found!")
            return

        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid positive amount.")
            return

        if amount > Decimal(str(self.current_user['balance'])):
            messagebox.showerror("Insufficient Funds", "You don't have enough balance.")
            return

        print(f"DEBUG: Attempting transfer of R{amount} to {recipient_name}")

        # In-memory updates
        old_sender_balance = Decimal(str(self.current_user['balance']))
        old_recipient_balance = Decimal(str(recipient['balance']))
        self.current_user['balance'] = float(old_sender_balance - amount)
        recipient['balance'] = float(old_recipient_balance + amount)

        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            # Sender update
            cursor.execute("UPDATE customers SET balance=%s WHERE customer_id=%s",
                           (self.current_user['balance'], self.current_user['customer_id']))
            cursor.execute("INSERT INTO transactions (customer_id, type, amount, balance) VALUES (%s,%s,%s,%s)",
                           (self.current_user['customer_id'], f"Transfer to {recipient['name']}", float(amount), self.current_user['balance']))

            # Recipient update
            cursor.execute("UPDATE customers SET balance=%s WHERE customer_id=%s",
                           (recipient['balance'], recipient['customer_id']))
            cursor.execute("INSERT INTO transactions (customer_id, type, amount, balance) VALUES (%s,%s,%s,%s)",
                           (recipient['customer_id'], f"Transfer from {self.current_user['name']}", float(amount), recipient['balance']))

            print(f"DEBUG: Transfer updates/inserts succeeded for {cursor.rowcount} total rows")

            conn.commit()
        except Error as e:
            print(f"DEBUG ERROR (Transfer): {e}")
            messagebox.showerror("Database Error", f"Error saving transfer: {e}")
            # Revert balances
            self.current_user['balance'] = float(old_sender_balance)
            recipient['balance'] = float(old_recipient_balance)
            return
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

        # Update histories
        self.current_user['transactions'].append({
            "type": f"Transfer to {recipient['name']}",
            "amount": float(amount),
            "balance": self.current_user['balance']
        })
        recipient['transactions'].append({
            "type": f"Transfer from {self.current_user['name']}",
            "amount": float(amount),
            "balance": recipient['balance']
        })

        messagebox.showinfo("Success", f"R {amount} transferred to {recipient['name']}! Your new balance: R {self.current_user['balance']:.2f}")
        self.refresh_balance_display()
        on_success_callback()

    # ---------- REFRESH ----------
    def refresh_transaction_history(self):
        if not hasattr(self, "transaction_tree"):
            return
        for i in self.transaction_tree.get_children():
            self.transaction_tree.delete(i)
        for t in self.current_user.get('transactions', []):
            self.transaction_tree.insert("", "end",
                                         values=(t['type'], f"R {float(t['amount']):.2f}", f"R {float(t['balance']):.2f}"))

    def refresh_balance_display(self):
        self.balance_var.set(f"Current Balance: R {float(self.current_user['balance']):.2f}")

    # ---------- ADMIN DASHBOARD ----------
    def admin_screen(self):
        self.clear_body()
        tk.Label(self.body_frame, text="Admin Dashboard", bg="#f0f2f5",
                 font=("Helvetica", 16, "bold")).pack(pady=10)

        # Users Table
        columns = ("ID", "Name", "Email", "Balance")
        self.admin_tree = ttk.Treeview(self.body_frame, columns=columns, show="headings")
        for col in columns:
            self.admin_tree.heading(col, text=col)
            self.admin_tree.column(col, width=150, anchor="center")

        scrollbar = ttk.Scrollbar(self.body_frame, orient="vertical", command=self.admin_tree.yview)
        self.admin_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.admin_tree.pack(fill="both", expand=True)

        self.refresh_admin_users()

        # Delete User Button
        tk.Button(self.body_frame, text="Back to Menu", bg="#6b7280", fg="white",
                  command=self.show_main_menu).pack(pady=10)

    def refresh_admin_users(self):
        for i in self.admin_tree.get_children():
            self.admin_tree.delete(i)
        for u in self.users:
            self.admin_tree.insert("", "end", values=(u['customer_id'], u['name'], u['email'], f"R {float(u['balance']):.2f}"))

    # ---------- LOGOUT ----------
    def logout_user(self):
        self.current_user = None
        messagebox.showinfo("Logout", "You have been logged out successfully.")
        self.show_main_menu()

    # ---------- EXIT ----------
    def exit_app(self):
        self.destroy()

# ---------- RUN ----------
if __name__ == "__main__":
    app = BankingApp()
    app.mainloop()