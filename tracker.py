"""Personal Expense Tracker — petit projet Python, sans bibliothèques externes."""

import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "expenses.csv"
CATEGORIES = {
    "1": ("food", "Nourriture"),
    "2": ("travel", "Transport / voyages"),
    "3": ("clothes", "Vêtements"),
    "4": ("other", "Autres"),
}
LABELS = {code: label for code, label in CATEGORIES.values()}
FIELDS = ("date", "category", "amount", "description")


def parse_amount(text):
    """Return a positive Decimal with max two decimal places, or raise ValueError."""
    try:
        value = Decimal(text.strip().replace(",", "."))
    except (InvalidOperation, AttributeError):
        raise ValueError("Montant invalide.") from None
    if not value.is_finite() or value <= 0 or value.as_tuple().exponent < -2:
        raise ValueError("Saisis un montant positif avec 2 décimales maximum.")
    return value


def parse_date(text):
    """Accept an ISO calendar date or raise ValueError."""
    try:
        return date.fromisoformat(text.strip()).isoformat()
    except (ValueError, AttributeError):
        raise ValueError("Utilise une date au format AAAA-MM-JJ.") from None


def read_expenses(path=DATA_FILE):
    if not path.exists():
        return []
    expenses = []
    with path.open("r", newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            try:
                expenses.append({
                    "date": parse_date(row["date"]),
                    "category": row["category"] if row["category"] in LABELS else "other",
                    "amount": parse_amount(row["amount"]),
                    "description": row.get("description", ""),
                })
            except (ValueError, KeyError):
                print("⚠ Ligne CSV incorrecte ignorée.")
    return expenses


def save_expenses(expenses, path=DATA_FILE):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        for expense in expenses:
            writer.writerow({**expense, "amount": str(expense["amount"])})


def calculate_stats(expenses):
    if not expenses:
        return None
    total = sum((item["amount"] for item in expenses), Decimal("0"))
    per_category = {category: Decimal("0") for category in LABELS}
    for item in expenses:
        per_category[item["category"]] += item["amount"]
    biggest = max(expenses, key=lambda item: item["amount"])
    return {
        "total": total,
        "average": total / len(expenses),
        "biggest": biggest,
        "by_category": per_category,
        "count": len(expenses),
    }


def money(amount):
    return f"{amount:.2f} CHF"


def add_expense(expenses):
    raw_date = input(f"Date [Entrée = {date.today().isoformat()}] : ").strip()
    try:
        expense_date = parse_date(raw_date or date.today().isoformat())
    except ValueError as error:
        print(f"❌ {error}")
        return
    print("Catégories :")
    for number, (_, label) in CATEGORIES.items():
        print(f"  {number}. {label}")
    choice = input("Choix (1–4) : ").strip()
    if choice not in CATEGORIES:
        print("❌ Catégorie invalide.")
        return
    try:
        amount = parse_amount(input("Montant en CHF : "))
    except ValueError as error:
        print(f"❌ {error}")
        return
    description = input("Description (facultative) : ").strip()
    expenses.append({
        "date": expense_date,
        "category": CATEGORIES[choice][0],
        "amount": amount,
        "description": description,
    })
    save_expenses(expenses)
    print("✅ Dépense enregistrée !")


def show_expenses(expenses):
    if not expenses:
        print("Aucune dépense pour le moment.")
        return
    print("\nN°  Date        Catégorie             Montant      Description")
    print("-" * 75)
    for index, expense in enumerate(expenses, start=1):
        print(f"{index:<3} {expense['date']:<10}  {LABELS[expense['category']]:<20} "
              f"{money(expense['amount']):<12} {expense['description']}")


def show_stats(expenses):
    stats = calculate_stats(expenses)
    if stats is None:
        print("Ajoute d'abord une dépense.")
        return
    print(f"\n📊 BILAN — {stats['count']} dépense(s)")
    print(f"Total : {money(stats['total'])}")
    print(f"Moyenne par dépense : {money(stats['average'])}")
    print("Par catégorie :")
    for code, amount in stats["by_category"].items():
        print(f"  {LABELS[code]:<20} {money(amount)}")
    biggest = stats["biggest"]
    print(f"Plus grosse dépense : {money(biggest['amount'])} "
          f"({LABELS[biggest['category']]}, {biggest['date']})")


def delete_expense(expenses):
    show_expenses(expenses)
    if not expenses:
        return
    try:
        number = int(input("Numéro de la dépense à supprimer : "))
        if not 1 <= number <= len(expenses):
            raise ValueError
    except ValueError:
        print("❌ Numéro invalide.")
        return
    removed = expenses.pop(number - 1)
    save_expenses(expenses)
    print(f"✅ Dépense supprimée : {money(removed['amount'])}.")


def main():
    print("\n💰 PERSONAL EXPENSE TRACKER (CHF)")
    expenses = read_expenses()
    while True:
        print("\n1. Ajouter une dépense")
        print("2. Afficher les dépenses")
        print("3. Voir les statistiques")
        print("4. Supprimer une dépense")
        print("0. Quitter")
        choice = input("Ton choix : ").strip()
        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            show_expenses(expenses)
        elif choice == "3":
            show_stats(expenses)
        elif choice == "4":
            delete_expense(expenses)
        elif choice == "0":
            print("À bientôt !")
            return
        else:
            print("Choisis 0, 1, 2, 3 ou 4.")


if __name__ == "__main__":
    main()
