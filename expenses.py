import json
import argparse
from pathlib import Path
from datetime import datetime

DB = Path.home() / ".expenses.json"


def load():
    if DB.exists():
        return json.loads(DB.read_text())
    return []


def save(data):
    DB.write_text(json.dumps(data, indent=2))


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
    print(f"Added: {category} ${amount:.2f}")


def report(month=None):
    data = load()
    if month:
        data = [e for e in data if e["date"].startswith(month)]
    total = sum(e["amount"] for e in data)
    by_cat = {}
    for e in data:
        by_cat.setdefault(e["category"], 0)
        by_cat[e["category"]] += e["amount"]
    print(f"Total: ${total:.2f}")
    for cat, amt in sorted(by_cat.items(), key=lambda x: -x[1]):
        print(f"  {cat}: ${amt:.2f}")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("add")
    a.add_argument("--amount", required=True, type=float)
    a.add_argument("--category", required=True)
    a.add_argument("--note", default="")
    r = sub.add_parser("report")
    r.add_argument("--month")
    args = p.parse_args()
    if args.cmd == "add":
        add_expense(args.amount, args.category, args.note)
    elif args.cmd == "report":
        report(args.month)
    else:
        p.print_help()


if __name__ == "__main__":
    main()
