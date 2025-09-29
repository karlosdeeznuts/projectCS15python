import os
import customtkinter as ctk
from tkinter import messagebox, simpledialog
from datetime import datetime

# Files
ACCOUNTS_FILE = "accounts.txt"
TRANSACTIONS_FILE = "transactions.txt"

# ---------------- File Helpers ----------------
def load_accounts():
    accounts = {}
    if os.path.exists(ACCOUNTS_FILE):
        with open(ACCOUNTS_FILE, "r") as f:
            for line in f:
                username, password, balance = line.strip().split(",")
                accounts[username] = {"password": password, "balance": float(balance)}
    return accounts

def save_accounts(accounts):
    with open(ACCOUNTS_FILE, "w") as f:
        for username, data in accounts.items():
            f.write(f"{username},{data['password']},{data['balance']}\n")

def log_transaction(username, action, amount, balance, fee=0, receiver=None):
    with open(TRANSACTIONS_FILE, "a") as f:
        if receiver:
            f.write(f"{datetime.now()}, {username}, {action} -> {receiver}, {amount}, Fee: {fee}, Balance: {balance}\n")
        else:
            f.write(f"{datetime.now()}, {username}, {action}, {amount}, Fee: {fee}, Balance: {balance}\n")


# ---------------- GUI App ----------------
class BankApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Modern Banking System")
        self.root.geometry("500x420")

        # Modern theme
        ctk.set_appearance_mode("system")  
        ctk.set_default_color_theme("blue")

        self.accounts = load_accounts()
        self.current_user = None

        self.login_screen()

    # ---------- Screens ----------
    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def login_screen(self):
        self.clear_screen()

        frame = ctk.CTkFrame(self.root)
        frame.pack(pady=40, padx=40, fill="both", expand=True)

        ctk.CTkLabel(frame, text="💳 Modern Banking System", font=("Arial", 20, "bold")).pack(pady=20)

        ctk.CTkLabel(frame, text="Username:").pack()
        self.username_entry = ctk.CTkEntry(frame, width=200)
        self.username_entry.pack(pady=5)

        ctk.CTkLabel(frame, text="Password:").pack()
        self.password_entry = ctk.CTkEntry(frame, show="*", width=200)
        self.password_entry.pack(pady=5)

        ctk.CTkButton(frame, text="Login", command=self.login).pack(pady=10)
        ctk.CTkButton(frame, text="Create Account", command=self.create_account).pack(pady=5)

    def dashboard(self):
        self.clear_screen()

        frame = ctk.CTkFrame(self.root)
        frame.pack(pady=40, padx=40, fill="both", expand=True)

        ctk.CTkLabel(frame, text=f"👋 Welcome, {self.current_user}", font=("Arial", 18, "bold")).pack(pady=20)

        ctk.CTkButton(frame, text="Deposit", command=self.deposit, width=200).pack(pady=5)
        ctk.CTkButton(frame, text="Withdraw", command=self.withdraw, width=200).pack(pady=5)
        ctk.CTkButton(frame, text="Transfer Money", command=self.transfer, width=200).pack(pady=5)
        ctk.CTkButton(frame, text="Check Balance", command=self.check_balance, width=200).pack(pady=5)
        ctk.CTkButton(frame, text="View Transactions", command=self.view_transactions, width=200).pack(pady=5)
        ctk.CTkButton(frame, text="Logout", command=self.logout, fg_color="red", width=200).pack(pady=20)

    # ---------- Actions ----------
    def create_account(self):
        username = simpledialog.askstring("Create Account", "Enter username:")
        if not username:
            return
        if username in self.accounts:
            messagebox.showerror("Error", "Account already exists!")
            return

        password = simpledialog.askstring("Create Account", "Set password:", show="*")
        if not password:
            return

        self.accounts[username] = {"password": password, "balance": 0.0}
        save_accounts(self.accounts)
        messagebox.showinfo("Success", f"Account created for {username}")

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if username in self.accounts and self.accounts[username]["password"] == password:
            self.current_user = username
            self.dashboard()
        else:
            messagebox.showerror("Error", "Invalid username or password")

    def logout(self):
        self.current_user = None
        self.login_screen()

    def deposit(self):
        amount = simpledialog.askfloat("Deposit", "Enter amount to deposit:")
        if amount and amount > 0:
            self.accounts[self.current_user]["balance"] += amount
            save_accounts(self.accounts)
            log_transaction(self.current_user, "Deposit", amount, self.accounts[self.current_user]["balance"])
            messagebox.showinfo("Success", f"Deposited {amount}. New Balance: {self.accounts[self.current_user]['balance']}")

    def withdraw(self):
        amount = simpledialog.askfloat("Withdraw", "Enter amount to withdraw:")
        if amount and amount > 0:
            # Withdrawal charges
            if amount <= 500:
                fee = 10
            elif amount <= 2000:
                fee = 20
            else:
                fee = 50

            total_deduction = amount + fee

            if self.accounts[self.current_user]["balance"] >= total_deduction:
                self.accounts[self.current_user]["balance"] -= total_deduction
                save_accounts(self.accounts)
                log_transaction(self.current_user, "Withdraw", amount, self.accounts[self.current_user]["balance"], fee)
                messagebox.showinfo("Success", f"Withdrew {amount} (Fee: {fee}). New Balance: {self.accounts[self.current_user]['balance']}")
            else:
                messagebox.showerror("Error", "Insufficient balance!")

    def transfer(self):
        receiver = simpledialog.askstring("Transfer", "Enter receiver username:")
        if not receiver or receiver not in self.accounts:
            messagebox.showerror("Error", "Receiver not found!")
            return

        amount = simpledialog.askfloat("Transfer", "Enter amount to transfer:")
        if amount and amount > 0:
            fee = 15  # flat transfer fee
            total_deduction = amount + fee

            if self.accounts[self.current_user]["balance"] >= total_deduction:
                # Deduct from sender
                self.accounts[self.current_user]["balance"] -= total_deduction
                # Add to receiver
                self.accounts[receiver]["balance"] += amount

                save_accounts(self.accounts)
                log_transaction(self.current_user, "Transfer Sent", amount, self.accounts[self.current_user]["balance"], fee, receiver)
                log_transaction(receiver, "Transfer Received", amount, self.accounts[receiver]["balance"], 0, self.current_user)

                messagebox.showinfo("Success", f"Transferred {amount} to {receiver} (Fee: {fee}).\nNew Balance: {self.accounts[self.current_user]['balance']}")
            else:
                messagebox.showerror("Error", "Insufficient balance!")

    def check_balance(self):
        balance = self.accounts[self.current_user]["balance"]
        messagebox.showinfo("Balance", f"Your balance: {balance}")

    def view_transactions(self):
        if not os.path.exists(TRANSACTIONS_FILE):
            messagebox.showinfo("Transactions", "No transactions found.")
            return

        history_window = ctk.CTkToplevel(self.root)
        history_window.title("Transaction History")
        history_window.geometry("500x400")

        textbox = ctk.CTkTextbox(history_window, width=480, height=380)
        textbox.pack(padx=10, pady=10)

        with open(TRANSACTIONS_FILE, "r") as f:
            for line in f:
                if line.split(",")[1].strip() == self.current_user:
                    textbox.insert("end", line)
        textbox.configure(state="disabled")


# ---------------- Run App ----------------
if __name__ == "__main__":
    root = ctk.CTk()
    app = BankApp(root)
    root.mainloop()
