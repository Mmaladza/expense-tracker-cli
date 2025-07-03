import json
import argparse
from pathlib import Path
from datetime import datetime

DB = Path.home() / ".expenses.json"
BUDGETS_FILE = Path.home() / ".expense_budgets.json"


def load():
    if DB.exists():
        return json.loads(DB.read_text())
    return []


def save(data):
    DB.write_text(json.dumps(data, indent=2))


def load_budgets():
    if BUDGETS_FILE.exists():
        return json.loads(BUDGETS_FILE.read_text())
    return {}


def save_budgets(b):
    BUDGETS_FILE.write_text(json.dumps(b, indent=2))


def add_expense(amount, category, note=""):
    data = load()
    data.append({
        "id": len(data) + 1,
        "amount": float(amount),
        "category": category,
        "note": note,
        "date": datetime.now().strftime("%Y-%m-%d"),
    })
    save(data)
    budgets = load_budgets()
    if category in budgets:
        month = datetime.now().strftime("%Y-%m")
        spent = sum(e["amount"] for e in data
                    if e["category"] == category and e["date"].startswith(month))
        if spent > budgets[category]:
            print(f"WARNING: {category} budget exceeded! Spent ${spent:.2f} / ${budgets[category]:.2f}")
    print(f"Added: {category} ${amount:.2f}")


def set_budget(category, limit):
    b = load_budgets()
    b[category] = float(limit)
    save_budgets(b)
    print(f"Budget set: {category} = ${limit:.2f}/month")


def report(month=None):
    data = load()
    if month:
        data = [e for e in data if e["date"].startswith(month)]
    total = sum(e["amount"] for e in data)
    by_cat = {}
    for e in data:
        by_cat.setdefault(e["category"], 0)
        by_cat[e["category"]] += e["amount"]
    budgets = load_budgets()
    print(f"Total: ${total:.2f}\n")
    for cat, amt in sorted(by_cat.items(), key=lambda x: -x[1]):
        bstr = f" / ${budgets[cat]:.2f} budget" if cat in budgets else ""
        print(f"  {cat}: ${amt:.2f}{bstr}")


def main():
    p = argparse.ArgumentParser(description="Expense Tracker CLI")
    sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("add", help="Add expense")
    a.add_argument("--amount", required=True, type=float)
    a.add_argument("--category", required=True)
    a.add_argument("--note", default="")
    r = sub.add_parser("report", help="Show report")
    r.add_argument("--month", help="YYYY-MM")
    b = sub.add_parser("budget", help="Set monthly budget")
    b.add_argument("--category", required=True)
    b.add_argument("--limit", required=True, type=float)
    args = p.parse_args()
    if args.cmd == "add":
        add_expense(args.amount, args.category, args.note)
    elif args.cmd == "report":
        report(args.month)
    elif args.cmd == "budget":
        set_budget(args.category, args.limit)
    else:
        p.print_help()


if __name__ == "__main__":
    main()
