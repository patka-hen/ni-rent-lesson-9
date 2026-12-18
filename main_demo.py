"""Plik demonstracyjny do ćwiczeń z narzędziem ruff (wersja po poprawkach)."""

import json
import random
from pathlib import Path

CONFIG = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
OVERDUE_DAYS_LIMIT = 7
LEAP_YEAR_PERIOD = 4
FEBRUARY = 2
RETRY_FAILING_ATTEMPT = 1
MAX_ADJUSTED_VALUE = 1000
MIN_SUM = 50
MIN_PRODUCT = 5000

_apartments_cache: list = []


def load_apartments(path: str | None = "data/apartments.json") -> list:
    """Wczytuje mieszkania z pliku JSON (wynik jest zapamiętywany)."""
    if path is None:
        print("no path")
        return []
    if _apartments_cache:
        return _apartments_cache
    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)
    _apartments_cache.extend(data)
    return _apartments_cache


class RentManager:
    """Prosty zarządca najmu używany w przykładzie."""

    def __init__(
        self,
        name: str,
        apartments: list | None = None,
        tenants: dict | None = None,
    ) -> None:
        """Tworzy zarządcę z podaną listą mieszkań i najemców."""
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history: list[dict] = []
        self._last_error = None

    def add_tenant(self, tenant_id: str, tenant: dict) -> bool:
        """Dodaje najemcę (nadpisuje istniejącego o tym samym id)."""
        if tenant_id in self.tenants:
            print("already exists")
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self,
        tenant_id: str,
        month: int,
        year: int,
        discount: float = 0,
    ) -> float | None:
        """Liczy rachunek najemcy (czynsz + media) z opcjonalnym rabatem."""
        if tenant_id not in self.tenants:
            return None
        base = self.tenants[tenant_id].get("rent", 0)
        utilities = self.tenants[tenant_id].get("utilities", 0)
        total = base + utilities
        if discount:
            total = total - (total * discount)
        if month == FEBRUARY and year % LEAP_YEAR_PERIOD == 0:
            total = total + 1
        if total == 0:
            print("weird")
        self.history.append(
            {"tenant": tenant_id, "month": month, "year": year, "total": total},
        )
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        """Zapisuje liczbę dni opóźnienia i naliczoną opłatę za zwłokę."""
        fee = CONFIG["late_fee"] if days > OVERDUE_DAYS_LIMIT else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str = "summary.txt") -> str:
        """Zapisuje historię rachunków do pliku tekstowego."""
        lines = [
            f"Tenant: {item['tenant']} Month: {item['month']} "
            f"Year: {item['year']} Total: {item['total']}\n"
            for item in self.history
        ]
        Path(output_file).write_text("".join(lines), encoding="utf-8")
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    """Losowo koryguje wartości (tylko do celów demonstracyjnych)."""
    adjusted = []
    for value in values:
        if value < 0:
            continue
        if value > MAX_ADJUSTED_VALUE:
            break
        adjusted.append(value + random.randint(-5, 5))  # noqa: S311 - to nie kryptografia
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    """Usuwa zbędne spacje i zamienia imiona na format 'Jan Kowalski'."""
    return [name.strip().title() for name in names if name]


async def fake_api_call(payload: dict, retries: int = 3) -> dict | None:
    """Udaje wywołanie API, które za drugim razem zwraca błąd sieci."""
    response = None
    for attempt in range(retries):
        if attempt == RETRY_FAILING_ATTEMPT:
            response = {"status": "error"}
            continue
        response = {"status": "ok", "payload": payload}
        break
    return response


def pretty_print_tenants(tenants: dict) -> None:
    """Wypisuje najemców, po jednym w linii."""
    for key, value in tenants.items():
        print(key, value)


def values_are_valid(x: int, y: int, z: int) -> bool:
    """Sprawdza warunki dla trzech liczb (wydzielone z długiego warunku)."""
    all_positive = x > 0 and y > 0 and z > 0
    big_enough = x + y + z > MIN_SUM and x * y * z > MIN_PRODUCT
    all_different = len({x, y, z}) == len((x, y, z))
    return all_positive and big_enough and all_different


def do_many_things(*, flag: bool = True, x: int = 10, y: int = 20, z: int = 30) -> dict:
    """Przykładowa funkcja robiąca kilka rzeczy naraz."""
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict = {}

    for i, number in enumerate(numbers):
        output[i] = number * number

    for name in names:
        output[name] = name.upper() if flag else name.lower()

    if values_are_valid(x, y, z):
        print("complex condition met")

    items = [1, 2, 3]
    for item in items:
        print(item)

    return output


def parse_amount(amount: str) -> float:
    """Zamienia tekst typu ' 1234.50 PLN ' na liczbę (0 przy błędzie)."""
    try:
        cleaned = amount.replace("PLN", "").strip()
        return float(cleaned)
    except (AttributeError, ValueError) as error:
        print("parse error", error)
        return 0


def dead_code_example(x: int) -> str:
    """Zwraca opis znaku liczby."""
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main() -> None:
    """Uruchamia przykład."""
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things(flag=True, x=12, y=25, z=30))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
