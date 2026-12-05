"""Python implementation of the fixed-record COBOL book transaction program."""

from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
INPUT = ROOT / "src" / "INPUT.DAT"


def read_records(path: Path, width: int) -> list[bytes]:
    """Read sequential fixed-width records, padding a short final record."""
    contents = path.read_bytes()
    return [contents[i : i + width].ljust(width, b" ") for i in range(0, len(contents), width)]


def write_records(path: Path, records: list[bytes]) -> None:
    path.write_bytes(b"".join(records))


def main() -> None:
    raw_input = INPUT.read_bytes()
    if not raw_input:
        print("Error: Input file is empty")
        return

    raw_input = raw_input[:22].ljust(22, b" ")
    buyer_id = raw_input[0:4]
    seller_id = raw_input[4:8]
    book_id = raw_input[8:12]
    amount_field = raw_input[12:22].strip()
    amount = int(amount_field or b"0")

    accounts_path = DATA / "ACCOUNTS.DAT"
    books_path = DATA / "BOOKS.DAT"
    transactions_path = DATA / "TRANSACTIONS.DAT"
    accounts = read_records(accounts_path, 34)
    books = read_records(books_path, 28)

    buyer_found = any(record[:4] == buyer_id for record in accounts)
    seller_found = any(record[:4] == seller_id for record in accounts)
    matching_books = [record for record in books if record[:4] == book_id]
    book_found = bool(matching_books)
    valid_owner = any(record[24:28] == seller_id for record in matching_books)

    if not (buyer_found and seller_found and book_found and valid_owner):
        print("Transaction failed due to validation errors")
        return

    for index, record in enumerate(accounts):
        account_id = record[:4]
        balance = int(record[24:34])
        if account_id == buyer_id:
            balance -= amount
        if account_id == seller_id:
            balance += amount
        if account_id == buyer_id or account_id == seller_id:
            accounts[index] = record[:24] + f"{balance:010d}".encode("ascii")
    write_records(accounts_path, accounts)

    for index, record in enumerate(books):
        if record[:4] == book_id:
            books[index] = record[:24] + buyer_id
    write_records(books_path, books)

    transaction = book_id + f"{amount:010d}".encode("ascii") + seller_id + buyer_id
    with transactions_path.open("ab") as stream:
        stream.write(transaction)

    print("Transaction completed successfully")


if __name__ == "__main__":
    main()
