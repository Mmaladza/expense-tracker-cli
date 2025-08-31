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
    entry = {
        "id": (max(e["id"] for e in data) + 1) if data else 1,
        "amount": float(amount),
        "category": category,
        "note": note,
        "date": datetime.now().strftime("%Y-%m-%d"),
    }
    data.append(entry)
    save(data)
    budgets = load_budgets()
    if category in budgets:
        month = datetime.now().strftime("%Y-%m")
        spent = sum(e["amount"] for e in data
                    if e["category"] == category and e["date"].startswith(month))
        if spent > budgets[category]:
            print(f"WARNING: {category} budget exceeded! ${spent:.2f} / ${budgets[category]:.2f}")
    print(f"[{entry['id']}] Added {category} ${amount:.2f}")


def list_expenses(limit=20):
    data = load()
    for e in data[-limit:]:
        print(f"  [{e['id']}] {e['date']}  {e['category']:12s}  ${e['amount']:8.2f}  {e['note']}")


def delete_expense(eid):
    data = load()
    before = len(data)
    data = [e for e in data if e["id"] != eid]
    if len(data) < before:
        save(data)
        print(f"Deleted expense #{eid}")
    else:
        print(f"Expense #{eid} not found")


def set_budget(category, limit):
    b = load_budgets()
    b[category] = float(limit)
    save_budgets(b)
    print(f"Budget: {category} = ${limit:.2f}/month")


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
        bstr = f" / ${budgets[cat]:.2f}" if cat in budgets else ""
        bar = "#" * int(amt / total * 20) if total else ""
        print(f"  {cat:12s}  ${amt:8.2f}{bstr:14s}  {bar}")


def main():
    p = argparse.ArgumentParser(description="Expense Tracker")
    sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("add")
    a.add_argument("--amount", required=True, type=float)
    a.add_argument("--category", required=True)
    a.add_argument("--note", default="")
    sub.add_parser("list")
    d = sub.add_parser("delete")
    d.add_argument("id", type=int)
    r = sub.add_parser("report")
    r.add_argument("--month")
    b = sub.add_parser("budget")
    b.add_argument("--category", required=True)
    b.add_argument("--limit", required=True, type=float)
    args = p.parse_args()
    if args.cmd == "add":
        add_expense(args.amount, args.category, args.note)
    elif args.cmd == "list":
        list_expenses()
    elif args.cmd == "delete":
        delete_expense(args.id)
    elif args.cmd == "report":
        report(args.month)
    elif args.cmd == "budget":
        set_budget(args.category, args.limit)
    else:
        p.print_help()


if __name__ == "__main__":
    main()
