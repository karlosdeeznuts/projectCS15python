import os
from datetime import datetime

ACCOUNTS_FILE = "accounts.txt"
TRANSACTIONS_FILE = "transactions.txt"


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


def create_account(accounts, username, password):
    if username in accounts:
        return False, "Account already exists!"
    accounts[username] = {"password": password, "balance": 0.0}
    save_accounts(accounts)
    return True, f"Account created for {username}"


def authenticate(accounts, username, password):
    return username in accounts and accounts[username]["password"] == password


def deposit(accounts, username, amount):
    accounts[username]["balance"] += amount
    save_accounts(accounts)
    log_transaction(username, "Deposit", amount, accounts[username]["balance"])
    return accounts[username]["balance"]


def withdraw(accounts, username, amount):
    if amount <= 0:
        return False, "Invalid amount"

    if amount <= 500:
        fee = 10
    elif amount <= 2000:
        fee = 20
    else:
        fee = 50

    total = amount + fee
    if accounts[username]["balance"] >= total:
        accounts[username]["balance"] -= total
        save_accounts(accounts)
        log_transaction(username, "Withdraw", amount, accounts[username]["balance"], fee)
        return True, f"Withdrew {amount} (Fee: {fee}). New balance: {accounts[username]['balance']}"
    return False, "Insufficient balance!"


def transfer(accounts, sender, receiver, amount):
    if receiver not in accounts:
        return False, "Receiver not found!"
    if amount <= 0:
        return False, "Invalid amount"

    fee = 15
    total = amount + fee
    if accounts[sender]["balance"] >= total:
        accounts[sender]["balance"] -= total
        accounts[receiver]["balance"] += amount
        save_accounts(accounts)
        log_transaction(sender, "Transfer Sent", amount, accounts[sender]["balance"], fee, receiver)
        log_transaction(receiver, "Transfer Received", amount, accounts[receiver]["balance"], 0, sender)
        return True, f"Transferred {amount} to {receiver} (Fee: {fee}). New balance: {accounts[sender]['balance']}"
    return False, "Insufficient balance!"


def get_balance(accounts, username):
    return accounts[username]["balance"]


def get_transactions(username):
    if not os.path.exists(TRANSACTIONS_FILE):
        return []
    results = []
    with open(TRANSACTIONS_FILE, "r") as f:
        for line in f:
            if line.split(",")[1].strip() == username:
                results.append(line)
    return results
