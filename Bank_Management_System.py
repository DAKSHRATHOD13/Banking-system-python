import sys
import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "accounts.json")


class Bank:
    def __init__(self, data_file=DATA_FILE):
        self.data_file = data_file
        self.accounts = {}
        self.load()

    def register(self, account_number, account):
        account_number = str(account_number)
        if account_number in self.accounts:
            print(f"Account {account_number} already exists. Skipping.")
            return False
        self.accounts[account_number] = account
        self.save()
        return True

    def get(self, account_number):
        return self.accounts.get(str(account_number))

    def save(self):
        data = {
            acc_no: {"pin_number": acc.pin_number, "balance": acc.balance}
            for acc_no, acc in self.accounts.items()
        }
        try:
            with open(self.data_file, "w") as f:
                json.dump(data, f, indent=2)
        except OSError as e:
            print(f"Warning: could not save data ({e}).")

    def load(self):
        if not os.path.exists(self.data_file):
            return
        try:
            with open(self.data_file, "r") as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            print(f"Warning: could not read existing data file ({e}). Starting fresh.")
            return

        for acc_no, info in data.items():
            acc = Account(info["pin_number"], balance=info["balance"], skip_validation=True)
            self.accounts[acc_no] = acc
        if self.accounts:
            print(f"Loaded {len(self.accounts)} existing account(s) from {os.path.basename(self.data_file)}.")


class Account:
    def __init__(self, pin_number, balance=1000, skip_validation=False):
        self.pin_number = str(pin_number)
        self.balance = balance

        if not skip_validation:
            if len(self.pin_number) != 4 or not self.pin_number.isdigit():
                print("Invalid pin number. Please enter a 4-digit number.")
                self.pin_number = None

    def is_valid(self):
        return self.pin_number is not None

    def deposit_amount(self, amount, bank=None):
        if amount <= 0:
            print("Invalid deposit amount. Please enter a positive value.")
            return
        self.balance += amount
        print(f"Deposited: {amount}. New balance: {self.balance}")
        if bank:
            bank.save()

    def withdraw(self, amount, bank=None):
        if amount <= 0:
            print("Invalid withdrawal amount. Please enter a positive value.")
            return
        if amount > self.balance:
            print("Insufficient balance")
            return
        self.balance -= amount
        print(f"Withdrew: {amount}. New balance: {self.balance}")
        if bank:
            bank.save()

    def transfer(self, amount, recipient_account, bank=None):
        if amount <= 0:
            print("Invalid transfer amount. Please enter a positive value.")
            return
        if amount > self.balance:
            print("Insufficient balance for transfer.")
            return
        if not isinstance(recipient_account, Account) or not recipient_account.is_valid():
            print("Invalid recipient account.")
            return
        self.balance -= amount
        recipient_account.balance += amount
        print(f"Transferred: {amount} to recipient. New balance: {self.balance}")
        if bank:
            bank.save()

    def display_balance(self):
        print(f"Current balance: {self.balance}")


def read_positive_float(prompt):
    while True:
        raw = input(prompt)
        try:
            value = float(raw)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if value <= 0:
            print("Please enter a positive value.")
            continue
        return value


def main():
    bank = Bank()

    while True:
        try:
            raw_num = input(
                "Enter the number of NEW accounts to register (0 to skip): "
            )
            num_accounts = int(raw_num)
            break
        except ValueError:
            print("Please enter a whole number.")

    for i in range(num_accounts):
        acc_no = input(f"Enter account number for new account {i + 1}: ")
        acc_pin = input(f"Enter 4-digit pin for account {i + 1}: ")
        new_acc = Account(acc_pin)
        if new_acc.is_valid():
            if bank.register(acc_no, new_acc):
                print(f"Account {acc_no} created and saved.")
        else:
            print(f"Account {acc_no} not created - invalid pin.")

    account_number = input("Enter your account number: ")
    account = bank.get(account_number)
    if account is None:
        print("Account not found.")
        return

    pin = input("Enter your 4-digit pin number: ")
    if pin != account.pin_number:
        print("Password or account number is incorrect.")
        sys.exit()

    if input("Do you want to deposit money? (yes/no): ").lower() == "yes":
        deposit_amount = read_positive_float("Enter the amount to deposit: ")
        account.deposit_amount(deposit_amount, bank=bank)

    if input("Do you want to withdraw money? (yes/no): ").lower() == "yes":
        withdraw_amount = read_positive_float("Enter the amount to withdraw: ")
        account.withdraw(withdraw_amount, bank=bank)

    if input("Do you want to transfer money? (yes/no): ").lower() == "yes":
        transfer_amount = read_positive_float("Enter the amount to transfer: ")
        recipient_ac_no = input("Enter the recipient's account number: ")
        recipient_account = bank.get(recipient_ac_no)

        if recipient_account is None:
            print("Recipient account not found.")
        else:
            account.transfer(transfer_amount, recipient_account, bank=bank)
    else:
        print("No transactions performed.")

    account.display_balance()


if __name__ == "__main__":
    main()