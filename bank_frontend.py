import customtkinter as ctk
from tkinter import simpledialog
import bank_backend as backend

class BankApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🏦 Modern Banking System")
        self.geometry("520x480")
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.theme = "light"
        self.accounts = backend.load_accounts()
        self.current_user = None
        self.show_login_screen()

    def toggle_theme(self):
        if self.theme == "dark":
            self.theme = "light"
            ctk.set_appearance_mode("light")
            self.theme_button.configure(
                text="🌙",
                fg_color="#f0f0f0",
                text_color="#333333",
                hover_color="#d0d0d0"
            )
        else:
            self.theme = "dark"
            ctk.set_appearance_mode("dark")
            self.theme_button.configure(
                text="🔆",
                fg_color="#333333",
                text_color="#f5f5f5",
                hover_color="#555555"
            )

    def clear_screen(self):
        for widget in self.winfo_children():
            widget.destroy()

    def create_header(self, parent):
        header = ctk.CTkFrame(parent, height=60, fg_color="transparent")
        header.pack(fill="x", pady=(10, 0), padx=15)
        title = ctk.CTkLabel(header, text="💳 Modern Banking System", font=("Segoe UI", 20, "bold"))
        title.pack(side="left", padx=10)
        self.theme_button = ctk.CTkButton(
            header,
            text="🌙" if self.theme == "light" else "🔆",
            width=40,
            height=40,
            corner_radius=20,
            fg_color="#f0f0f0" if self.theme == "light" else "#333333",
            text_color="#333333" if self.theme == "light" else "#f5f5f5",
            hover_color="#d0d0d0" if self.theme == "light" else "#555555",
            font=("Segoe UI", 16),
            command=self.toggle_theme
        )
        self.theme_button.pack(side="right", padx=10)

    def show_message(self, title, message, kind="info"):
        window = ctk.CTkToplevel(self)
        window.title(title)
        window.geometry("300x150")
        window.grab_set()
        window.resizable(False, False)
        fg_color = "#f0f0f0" if self.theme == "light" else "#333333"
        text_color = "#333333" if self.theme == "light" else "#f5f5f5"
        frame = ctk.CTkFrame(window, corner_radius=15, fg_color=fg_color)
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        ctk.CTkLabel(frame, text=message, font=("Segoe UI", 14), text_color=text_color, wraplength=260).pack(pady=10)
        btn_color = "#1f538d" if kind == "info" else "#d9534f"
        ctk.CTkButton(frame, text="OK", width=80, fg_color=btn_color, command=window.destroy).pack(pady=10)

    def ask_input(self, title, prompt, is_float=False, hide_input=False):
        window = ctk.CTkToplevel(self)
        window.title(title)
        window.geometry("320x160")
        window.grab_set()
        window.resizable(False, False)
        fg_color = "#f0f0f0" if self.theme == "light" else "#333333"
        text_color = "#333333" if self.theme == "light" else "#f5f5f5"
        frame = ctk.CTkFrame(window, corner_radius=15, fg_color=fg_color)
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        ctk.CTkLabel(frame, text=prompt, font=("Segoe UI", 14), text_color=text_color).pack(pady=(0,10))
        entry = ctk.CTkEntry(frame, show="*" if hide_input else "")
        entry.pack(pady=5)
        result = {"value": None}
        def submit():
            val = entry.get().strip()
            if is_float:
                try:
                    val = float(val)
                except ValueError:
                    self.show_message("Error", "Please enter a valid number", kind="error")
                    return
            if val != "":
                result["value"] = val
            window.destroy()
        ctk.CTkButton(frame, text="Submit", width=80, command=submit).pack(pady=10)
        window.wait_window()
        return result["value"]

    def show_login_screen(self):
        self.clear_screen()
        self.create_header(self)
        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.pack(pady=40, padx=40, fill="both", expand=True)
        ctk.CTkLabel(frame, text="🔐 Login / Sign Up", font=("Segoe UI", 20, "bold")).pack(pady=(25, 15))
        self.username_entry = ctk.CTkEntry(frame, placeholder_text="Username", width=220)
        self.username_entry.pack(pady=8)
        self.password_entry = ctk.CTkEntry(frame, placeholder_text="Password", show="*", width=220)
        self.password_entry.pack(pady=8)
        ctk.CTkButton(frame, text="Login", command=self.login, width=220, height=35).pack(pady=10)
        ctk.CTkButton(frame, text="Create Account", command=self.create_account, width=220, height=35, fg_color="#1f538d").pack(pady=5)

    def show_dashboard(self):
        self.clear_screen()
        self.create_header(self)
        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.pack(pady=20, padx=20, fill="both", expand=True)
        banner_color = "#1f538d" if self.theme == "light" else "#2c6cb0"
        banner = ctk.CTkFrame(frame, height=80, corner_radius=15, fg_color=banner_color)
        banner.grid(row=0, column=0, columnspan=3, sticky="nsew", pady=(0,20))
        ctk.CTkLabel(banner, text=f"👋 Welcome, {self.current_user}", font=("Segoe UI", 18, "bold"), text_color="white").pack(expand=True)
        buttons = [
            ("💰 Deposit", self.deposit),
            ("🏧 Withdraw", self.withdraw),
            ("🔁 Transfer", self.transfer),
            ("📊 Check Balance", self.check_balance),
            ("📜 View Transactions", self.view_transactions),
            ("🚪 Logout", self.logout),
        ]
        rows = 2
        cols = 3
        for idx, (text, command) in enumerate(buttons):
            r = idx // cols + 1
            c = idx % cols
            card_color = "#f0f0f0" if self.theme == "light" else "#333333"
            hover_color = "#e0e0e0" if self.theme == "light" else "#444444"
            text_color = "#333333" if self.theme == "light" else "#f5f5f5"
            card = ctk.CTkFrame(frame, corner_radius=15, fg_color=card_color)
            card.grid(row=r, column=c, padx=10, pady=10, sticky="nsew")
            btn = ctk.CTkButton(card, text=text, command=command, corner_radius=15, font=("Segoe UI", 14, "bold"), fg_color=card_color, hover_color=hover_color, text_color=text_color)
            btn.pack(expand=True, fill="both", padx=5, pady=5)
        for i in range(rows + 1):
            frame.grid_rowconfigure(i, weight=1)
        for i in range(cols):
            frame.grid_columnconfigure(i, weight=1)

    def create_account(self):
        username = self.ask_input("Create Account", "Enter username:")
        if not username:
            return
        password = self.ask_input("Create Account", "Set password:", hide_input=True)
        if not password:
            return
        success, msg = backend.create_account(self.accounts, username, password)
        if success:
            self.accounts = backend.load_accounts()
            self.show_message("Success", msg, kind="info")
        else:
            self.show_message("Error", msg, kind="error")

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if backend.authenticate(self.accounts, username, password):
            self.current_user = username
            self.show_dashboard()
        else:
            self.show_message("Error", "Invalid username or password", kind="error")

    def logout(self):
        self.current_user = None
        self.show_login_screen()

    def deposit(self):
        amount = self.ask_input("Deposit", "Enter amount to deposit:", is_float=True)
        if amount and amount > 0:
            new_balance = backend.deposit(self.accounts, self.current_user, amount)
            self.show_message("Success", f"Deposited {amount:.2f}\nNew Balance: {new_balance:.2f}", kind="info")

    def withdraw(self):
        amount = self.ask_input("Withdraw", "Enter amount to withdraw:", is_float=True)
        if amount and amount > 0:
            success, msg = backend.withdraw(self.accounts, self.current_user, amount)
            self.show_message("Success" if success else "Error", msg, kind="info" if success else "error")

    def transfer(self):
        receiver = self.ask_input("Transfer", "Enter receiver username:")
        if not receiver:
            return
        amount = self.ask_input("Transfer", "Enter amount to transfer:", is_float=True)
        if amount and amount > 0:
            success, msg = backend.transfer(self.accounts, self.current_user, receiver, amount)
            self.show_message("Success" if success else "Error", msg, kind="info" if success else "error")

    def check_balance(self):
        balance = backend.get_balance(self.accounts, self.current_user)
        self.show_message("Balance", f"Your balance: {balance:.2f}", kind="info")

    def view_transactions(self):
        transactions = backend.get_transactions(self.current_user)
        if not transactions:
            self.show_message("Transactions", "No transactions found.", kind="info")
            return
        window = ctk.CTkToplevel(self)
        window.title("Transaction History")
        window.geometry("500x400")
        textbox = ctk.CTkTextbox(window, width=480, height=380)
        textbox.pack(padx=10, pady=10)
        for line in transactions:
            textbox.insert("end", line)
        textbox.configure(state="disabled")

if __name__ == "__main__":
    app = BankApp()
    app.mainloop()
