import tkinter as tk
from datetime import date, datetime
from tkinter import ttk

from config import DAILY_LIMIT
from models import Account


class BankAccount(Account):
    """Account from models.py plus withdrawal with a daily limit."""

    def __init__(self, owner, balance, currency):
        super().__init__(owner, balance, currency)
        self._withdrawn = 0
        self._day = date.today()

    @property
    def owner(self):
        return self._owner

    @property
    def balance(self):
        return self._balance

    @property
    def currency(self):
        return self._currency

    def remaining_limit(self):
        if date.today() != self._day:
            self._day = date.today()
            self._withdrawn = 0
        return DAILY_LIMIT - self._withdrawn

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Сома нөлден үлкен болуы керек")
        super().deposit(amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Сома нөлден үлкен болуы керек")
        if amount > self._balance:
            raise ValueError("Шотта қаражат жеткіліксіз")
        if amount > self.remaining_limit():
            raise ValueError("Күндік лимиттен асып кетті")
        self._balance -= amount
        self._withdrawn += amount

DARK = "#1f2937"
GREEN = "#16a34a"
RED = "#dc2626"
BG = "#f3f4f6"
FONT = "Segoe UI"


def money(value):
    return f"{value:,}".replace(",", " ")


class BankApp:
    def __init__(self, root):
        self.account = BankAccount("Мадина Аманбаева", 250000, "KZT")
        root.title("Банк шоты")
        root.geometry("720x620")
        root.configure(bg=BG)

        card = tk.Frame(root, bg=DARK, padx=24, pady=18)
        card.pack(fill="x", padx=16, pady=16)
        tk.Label(card, text=self.account.owner, bg=DARK, fg="#d1d5db",
                 font=(FONT, 13)).pack(anchor="w")
        self.balance_label = tk.Label(card, bg=DARK, fg="white",
                                      font=(FONT, 30, "bold"))
        self.balance_label.pack(anchor="w")
        self.limit_label = tk.Label(card, bg=DARK, fg="#d1d5db", font=(FONT, 11))
        self.limit_label.pack(anchor="w")
        self.limit_bar = ttk.Progressbar(card, maximum=DAILY_LIMIT)
        self.limit_bar.pack(fill="x", pady=(6, 0))

        form = tk.Frame(root, bg=BG)
        form.pack(fill="x", padx=16)
        tk.Label(form, text="Сома:", bg=BG, font=(FONT, 12)).pack(side="left")
        self.entry = tk.Entry(form, font=(FONT, 16), width=14)
        self.entry.pack(side="left", padx=10, ipady=4)
        self.entry.focus()
        self.button(form, "Толықтыру", GREEN, self.deposit)
        self.button(form, "Ақша алу", RED, self.withdraw)

        self.message = tk.Label(root, bg=BG, font=(FONT, 12, "bold"))
        self.message.pack(pady=10)

        tk.Label(root, text="Операциялар тарихы", bg=BG,
                 font=(FONT, 13, "bold")).pack(anchor="w", padx=16)
        columns = ("time", "type", "amount", "balance")
        titles = ("Уақыты", "Операция", "Сомасы", "Қалдық")
        self.table = ttk.Treeview(root, columns=columns, show="headings")
        for column, title in zip(columns, titles):
            self.table.heading(column, text=title)
            self.table.column(column, width=150, anchor="center")
        self.table.tag_configure("plus", foreground=GREEN)
        self.table.tag_configure("minus", foreground=RED)
        self.table.pack(fill="both", expand=True, padx=16, pady=(6, 16))
        self.refresh()

    def button(self, parent, text, color, command):
        tk.Button(parent, text=text, bg=color, fg="white", relief="flat",
                  font=(FONT, 12, "bold"), padx=16, pady=4,
                  command=command).pack(side="left", padx=4)

    def refresh(self):
        currency = self.account.currency
        remaining = self.account.remaining_limit()
        self.balance_label.config(text=f"{money(self.account.balance)} {currency}")
        self.limit_label.config(
            text=f"Бүгін алуға болады: {money(remaining)} / {money(DAILY_LIMIT)} {currency}")
        self.limit_bar["value"] = DAILY_LIMIT - remaining

    def operation(self, action, name, sign, tag):
        text = self.entry.get().replace(" ", "")
        try:
            amount = int(text)
        except ValueError:
            self.message.config(text="Бүтін сан енгізіңіз", fg=RED)
            return
        try:
            action(amount)
        except ValueError as error:
            self.message.config(text=str(error), fg=RED)
            return
        self.table.insert("", 0, tags=(tag,), values=(
            datetime.now().strftime("%H:%M:%S"), name,
            f"{sign}{money(amount)}", money(self.account.balance)))
        self.message.config(text=f"{name}: {money(amount)} {self.account.currency}", fg=GREEN)
        self.entry.delete(0, "end")
        self.refresh()

    def deposit(self):
        self.operation(self.account.deposit, "Толықтыру", "+", "plus")

    def withdraw(self):
        self.operation(self.account.withdraw, "Ақша алу", "-", "minus")


if __name__ == "__main__":
    root = tk.Tk()
    BankApp(root)
    root.mainloop()
