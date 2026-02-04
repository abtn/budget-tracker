import json
import os
from datetime import datetime
from collections import defaultdict
from typing import List, Dict, Optional, Tuple

# ==========================================
# CONFIGURATION
# ==========================================
DATA_FILE = "budget_data.json"

# ==========================================
# DATA CLASSES
# ==========================================

class Transaction:
    """Represents a financial transaction (income or expense)"""
    
    def __init__(self, id: str, date: str, amount: float, transaction_type: str, 
                 category: str, description: str = ""):
        self.id = id
        self.date = date
        self.amount = amount
        self.type = transaction_type
        self.category = category
        self.description = description
        self._validate()
    
    def _validate(self):
        if not self.id: raise ValueError("Transaction ID is required")
        try: datetime.strptime(self.date, "%Y-%m-%d")
        except ValueError: raise ValueError("Date must be in YYYY-MM-DD format")
        if self.amount <= 0: raise ValueError("Amount must be positive")
        if self.type not in ['income', 'expense']: raise ValueError("Type must be 'income' or 'expense'")
        if not self.category: raise ValueError("Category is required")
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id, "date": self.date, "amount": self.amount,
            "type": self.type, "category": self.category, "description": self.description
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        return cls(
            id=data["id"], date=data["date"], amount=data["amount"],
            transaction_type=data["type"], category=data["category"],
            description=data.get("description", "")
        )
    
    def __str__(self):
        return f"{self.type.capitalize()}: ${self.amount:.2f} ({self.category}) - {self.description}"


class Category:
    """Represents a financial category"""
    
    def __init__(self, name: str, category_type: str, budget_limit: Optional[float] = None):
        self.name = name
        self.type = category_type
        self.budget_limit = budget_limit
        self._validate()
    
    def _validate(self):
        if not self.name: raise ValueError("Category name is required")
        if self.type not in ['income', 'expense']: raise ValueError("Category type must be 'income' or 'expense'")
    
    def to_dict(self) -> Dict:
        return {"name": self.name, "type": self.type, "budget_limit": self.budget_limit}
    
    @classmethod
    def from_dict(cls, data: Dict):
        return cls(name=data["name"], category_type=data["type"], budget_limit=data.get("budget_limit"))
    
    def __str__(self):
        limit_str = f" (Budget: ${self.budget_limit:.2f})" if self.budget_limit else ""
        return f"{self.type.capitalize()}: {self.name}{limit_str}"

# ==========================================
# REPORTING
# ==========================================

class BudgetReport:
    """Generates budget reports based on transactions"""
    
    def __init__(self, transactions: List[Transaction]):
        self.transactions = transactions
        self.monthly_totals = defaultdict(float)
        self.category_breakdowns = defaultdict(lambda: defaultdict(float))
        self.summary_stats = {"total_income": 0.0, "total_expense": 0.0, "net_balance": 0.0}
        self._calculate_report_data()
    
    def _calculate_report_data(self):
        for transaction in self.transactions:
            month = transaction.date[:7]
            if transaction.type == 'income':
                self.summary_stats["total_income"] += transaction.amount
                self.monthly_totals[month] += transaction.amount
            else:
                self.summary_stats["total_expense"] += transaction.amount
                self.monthly_totals[month] -= transaction.amount
            self.category_breakdowns[transaction.category][transaction.type] += transaction.amount
    
    def generate_report(self) -> str:
        report = "=== BUDGET REPORT ===\n\n"
        stats = self.get_summary_stats()
        report += f"Total Income: ${stats['total_income']:.2f}\n"
        report += f"Total Expenses: ${stats['total_expense']:.2f}\n"
        report += f"Net Balance: ${stats['net_balance']:.2f}\n\n"
        
        report += "Monthly Totals:\n"
        for month, total in sorted(self.monthly_totals.items()):
            report += f"  {month}: ${total:.2f}\n"
        report += "\nCategory Breakdown:\n"
        
        for category, amounts in self.get_category_summary().items():
            income = amounts.get('income', 0)
            expense = amounts.get('expense', 0)
            report += f"  {category}: Inc ${income:.2f}, Exp ${expense:.2f}\n"
        return report

    def get_summary_stats(self) -> Dict[str, float]:
        self.summary_stats["net_balance"] = self.summary_stats["total_income"] - self.summary_stats["total_expense"]
        return self.summary_stats

    def get_category_summary(self) -> Dict[str, Dict[str, float]]:
        return dict(self.category_breakdowns)

    def save_to_json(self, filename: str):
        report_data = {
            "generated_at": datetime.now().isoformat(),
            "monthly_totals": dict(self.monthly_totals),
            "category_breakdowns": {k: dict(v) for k, v in self.category_breakdowns.items()},
            "summary_stats": self.summary_stats
        }
        with open(filename, 'w') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

# ==========================================
# STORAGE MANAGEMENT
# ==========================================

def load_data() -> Tuple[List[Transaction], List[Category]]:
    """Load transactions and categories from JSON file."""
    if not os.path.exists(DATA_FILE):
        return [], []
    
    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
            
        transactions = [Transaction.from_dict(t) for t in data.get("transactions", [])]
        categories = [Category.from_dict(c) for c in data.get("categories", [])]
        return transactions, categories
    except Exception as e:
        print(f"Error loading data: {e}")
        return [], []

def save_data(transactions: List[Transaction], categories: List[Category]):
    """Save transactions and categories to JSON file."""
    try:
        data = {
            "transactions": [t.to_dict() for t in transactions],
            "categories": [c.to_dict() for c in categories]
        }
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Error saving data: {e}")

# ==========================================
# INTERFACE HELPERS
# ==========================================

def get_float_input(prompt_message):
    while True:
        try: return float(input(prompt_message))
        except ValueError: print("Invalid input. Please enter a number.")

def get_date_input(prompt_message):
    while True:
        date_str = input(prompt_message)
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError: print("Invalid date format. Please use YYYY-MM-DD.")

def display_menu():
    print("\n" + "="*30)
    print("   BUDGET TRACKER INTERFACE")
    print("="*30)
    print("1. Add Transaction")
    print("2. View All Transactions")
    print("3. Add Category")
    print("4. View Categories")
    print("5. Generate Budget Report")
    print("6. Save Report to JSON")
    print("7. Delete Transaction") # Added this feature as it's essential
    print("8. Exit")
    print("="*30)

# ==========================================
# MAIN APPLICATION
# ==========================================

def main():
    # 1. Load existing data
    transactions, categories = load_data()
    
    # 2. If empty, welcome user
    if not transactions:
        print("Welcome to Budget Tracker! No data found. Starting fresh.")
    else:
        print(f"Welcome back! Loaded {len(transactions)} transactions and {len(categories)} categories.")

    running = True
    while running:
        display_menu()
        choice = input("Enter your choice (1-8): ")

        if choice == '1':
            # Add Transaction
            print("\n--- Add New Transaction ---")
            # Simple ID generation: max ID + 1 or 1 if empty
            max_id = 0
            if transactions:
                try:
                    max_id = max(int(t.id) for t in transactions)
                except ValueError:
                    pass # Handle non-integer IDs if they exist
            t_id = str(max_id + 1)
            
            t_date = get_date_input("Enter Date (YYYY-MM-DD): ")
            t_amount = get_float_input("Enter Amount: ")
            
            while True:
                t_type = input("Enter Type (income/expense): ").lower()
                if t_type in ['income', 'expense']: break
                print("Invalid type.")
            
            t_category = input("Enter Category: ")
            t_desc = input("Enter Description (optional): ")
            
            try:
                new_trans = Transaction(t_id, t_date, t_amount, t_type, t_category, t_desc)
                transactions.append(new_trans)
                save_data(transactions, categories) # Auto-save
                print("Transaction added successfully!")
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == '2':
            print("\n--- All Transactions ---")
            if not transactions: print("No transactions found.")
            else:
                for t in transactions:
                    print(f"[{t.date}] {t.type.upper()}: ${t.amount:.2f} | {t.category} | {t.description}")

        elif choice == '3':
            print("\n--- Add New Category ---")
            c_name = input("Enter Category Name: ")
            while True:
                c_type = input("Enter Type (income/expense): ").lower()
                if c_type in ['income', 'expense']: break
            limit_input = input("Enter Budget Limit (optional): ")
            c_limit = float(limit_input) if limit_input else None
            
            try:
                new_cat = Category(c_name, c_type, c_limit)
                categories.append(new_cat)
                save_data(transactions, categories) # Auto-save
                print("Category added!")
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == '4':
            print("\n--- Categories ---")
            if not categories: print("No categories found.")
            else:
                for c in categories: print(c)

        elif choice == '5':
            print("\n--- Budget Report ---")
            if not transactions: print("No data available.")
            else:
                report = BudgetReport(transactions)
                print(report.generate_report())

        elif choice == '6':
            print("\n--- Save Report ---")
            if not transactions: print("No data to save.")
            else:
                filename = input("Enter filename (e.g., report.json): ") or "budget_report.json"
                report = BudgetReport(transactions)
                try:
                    report.save_to_json(filename)
                    print(f"Report saved to {filename}")
                except Exception as e: print(f"Error saving file: {e}")

        elif choice == '7':
            # Delete Transaction
            print("\n--- Delete Transaction ---")
            t_id = input("Enter Transaction ID to delete: ")
            # Find and remove
            original_len = len(transactions)
            transactions = [t for t in transactions if t.id != t_id]
            if len(transactions) < original_len:
                save_data(transactions, categories)
                print(f"Transaction ID {t_id} deleted.")
            else:
                print("Transaction ID not found.")

        elif choice == '8':
            print("Exiting. Saving data...")
            save_data(transactions, categories)
            running = False

        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()