# Python Budget Tracker

A robust, Object-Oriented command-line application to track personal finances. It features transaction logging, categorization, and automated budget reporting with persistent JSON storage.

## Features

- **Persistent Storage:** Automatically saves your data to `budget_data.json` so you never lose your records.
- **Transaction Management:** Add, view, and delete income/expense transactions.
- **Categories:** Define custom expense and income categories with optional budget limits.
- **Reporting:** Generate instant textual summaries of monthly totals and category breakdowns.
- **Data Export:** Export detailed reports to JSON for analysis in other tools.
- **Validation:** Ensures all dates, amounts, and types are correct before saving.

## Requirements

- Python 3.7+
- No external libraries required (Standard Library only).

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/budget-tracker.git
   ```
2. Navigate to the folder:
   ```bash
   cd budget-tracker
   ```
3. Run the application:
   ```bash
   python budget_tracker.py
   ```

## Usage

Run the script and use the number menu to navigate.

1. **Add Transaction:** Enter income or expenses with a date and category.
2. **View Transactions:** See a history of all logged entries.
3. **Add Category:** Create new buckets for your money (e.g., "Rent", "Groceries").
4. **Generate Report:** See a text-based summary of your financial health.

## Data Safety

Your data is stored locally in `budget_data.json`. You can back up this file to save your progress. The file is automatically updated whenever you make changes.

## Project Structure

- `Transaction`: Class representing a single financial entry.
- `Category`: Class representing a budget group.
- `BudgetReport`: Class responsible for calculating statistics and generating summaries.

