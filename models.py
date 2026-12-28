class Account:
    def __init__(self, owner, balance, currency):
        self._owner = owner
        self._balance = balance
        self._currency = currency

    def __str__(self):
        return f"{self._owner}: {self._balance} {self._currency}"

    def deposit(self, amount):
        """Add a positive amount to the balance."""
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._balance += amount
