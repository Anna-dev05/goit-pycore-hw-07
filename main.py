from __future__ import annotations
from collections import UserDict
from typing import Optional, List, Tuple, Callable
from datetime import datetime, date, timedelta


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self) -> str:
        return str(self.value)


class Name(Field):
    def __init__(self, value: str):
        value = (value or "").strip()
        if not value:
            raise ValueError("Ім'я не може бути порожнім")
        super().__init__(value)


class Phone(Field):
    """Телефон: тільки цифри, рівно 10 символів."""
    def __init__(self, value: str):
        digits = (value or "").strip()
        if not digits.isdigit():
            raise ValueError("Телефон має містити тільки цифри")
        if len(digits) != 10:
            raise ValueError("Телефон має містити рівно 10 цифр")
        super().__init__(digits)


class Birthday(Field):
    """День народження у форматі DD.MM.YYYY. Усередині зберігаємо date."""
    def __init__(self, value: str):
        try:
            dt = datetime.strptime(value.strip(), "%d.%m.%Y").date()
            super().__init__(dt)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

    def __str__(self) -> str:
        return self.value.strftime("%d.%m.%Y")


class Record:
    """Один контакт: name + список телефонів + (опц.) birthday."""
    def __init__(self, name: str):
        self.name: Name = Name(name)
        self.phones: List[Phone] = []
        self.birthday: Optional[Birthday] = None

    def add_phone(self, phone: str) -> None:
        p = Phone(phone)
        if any(x.value == p.value for x in self.phones):
            return
        self.phones.append(p)

    def remove_phone(self, phone: str) -> bool:
        for i, p in enumerate(self.phones):
            if p.value == phone:
                del self.phones[i]
                return True
        return False

    def edit_phone(self, old_phone: str, new_phone: str) -> bool:
        for i, p in enumerate(self.phones):
            if p.value == old_phone:
                self.phones[i] = Phone(new_phone)  
                return True
        return False

    def find_phone(self, phone: str) -> Optional[str]:
        for p in self.phones:
            if p.value == phone:
                return p.value
        return None

    def add_birthday(self, bday_str: str) -> None:
        """Додає/оновлює день народження."""
        self.birthday = Birthday(bday_str)

    def __str__(self) -> str:
        phones = "; ".join(p.value for p in self.phones) if self.phones else "—"
        bday = str(self.birthday) if self.birthday else "—"
        return f"Contact name: {self.name.value}, phones: {phones}, birthday: {bday}"


class AddressBook(UserDict):
    """Колекція записів: ім'я → Record."""
    def add_record(self, record: Record) -> None:
        self.data[record.name.value] = record

    def find(self, name: str) -> Optional[Record]:
        return self.data.get(name)

    def delete(self, name: str) -> bool:
        if name in self.data:
            del self.data[name]
            return True
        return False

    def get_upcoming_birthdays(self, days: int = 7) -> List[dict]:

        today = date.today()
        end_date = today + timedelta(days=days)
        res: List[dict] = []

        for record in self.data.values():
            if not record.birthday:
                continue

            bday_this_year = record.birthday.value.replace(year=today.year)
            if bday_this_year < today:
                bday_next = bday_this_year.replace(year=today.year + 1)
            else:
                bday_next = bday_this_year

            if today <= bday_next <= end_date:
                congrats_date = bday_next
                if congrats_date.weekday() in (5, 6):
                    shift = 7 - congrats_date.weekday()
                    congrats_date = congrats_date + timedelta(days=shift)
                res.append({
                    "name": record.name.value,
                    "congratulation_date": congrats_date.strftime("%Y.%m.%d")
                })
        res.sort(key=lambda d: d["congratulation_date"])
        return res



def input_error(func: Callable):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError as e:
            return str(e) or "Contact not found."
        except ValueError as e:
            return str(e) or "Give me correct data, please."
        except IndexError as e:
            return str(e) or "Enter the argument for the command"
    return inner



def parse_input(user_input: str) -> Tuple[str, list[str]]:
    parts = user_input.strip().split()
    if not parts:
        return "", []
    return parts[0].lower(), parts[1:]


def help_text() -> str:
    return (
        "Commands:\n"
        "  hello                                  → How can I help you?\n"
        "  add <name> <phone>                      → create contact or add first phone\n"
        "  change <name> <old_phone> <new_phone>   → replace phone\n"
        "  phone <name>                            → show all phones of contact\n"
        "  all                                     → list all contacts\n"
        "  delete <name>                           → delete contact\n"
        "  add-birthday <name> <DD.MM.YYYY>        → add/replace birthday\n"
        "  show-birthday <name>                    → show birthday\n"
        "  birthdays                                → greetings for next 7 days\n"
        "  help | ?                                → show this help\n"
        "  close | exit                            → quit"
    )



@input_error
def add_contact(args: list[str], book: AddressBook) -> str:
    if len(args) < 2:
        raise ValueError("Give me name and phone please.")
    name, phone = args[0], args[1]
    record = book.find(name)
    if record is None:
        record = Record(name)
        book.add_record(record)
        msg = "Contact added."
    else:
        msg = "Contact updated."
    record.add_phone(phone)
    return msg

@input_error
def change_phone(args: list[str], book: AddressBook) -> str:
    if len(args) < 3:
        raise ValueError("Usage: change <name> <old_phone> <new_phone>")
    name, old_p, new_p = args[0], args[1], args[2]
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")
    if record.edit_phone(old_p, new_p):
        return f"Updated: {name} {old_p} → {new_p}"
    raise KeyError("Phone not found.")

@input_error
def show_phones(args: list[str], book: AddressBook) -> str:
    if len(args) < 1:
        raise IndexError("Enter user name")
    name = args[0]
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")
    if not record.phones:
        return f"{name} has no phones yet."
    return "; ".join(p.value for p in record.phones)

@input_error
def show_all(args: list[str], book: AddressBook) -> str:
    if not book.data:
        return "No contacts yet."
    return "\n".join(str(rec) for _, rec in sorted(book.data.items()))

@input_error
def delete_contact(args: list[str], book: AddressBook) -> str:
    if len(args) < 1:
        raise IndexError("Enter user name")
    name = args[0]
    if book.delete(name):
        return "Deleted."
    raise KeyError("Contact not found.")

@input_error
def add_birthday(args: list[str], book: AddressBook) -> str:
    if len(args) < 2:
        raise ValueError("Usage: add-birthday <name> <DD.MM.YYYY>")
    name, bday = args[0], args[1]
    record = book.find(name)
    if record is None:
        record = Record(name)
        book.add_record(record)
    record.add_birthday(bday) 
    return f"Birthday set for {name}: {record.birthday}"

@input_error
def show_birthday(args: list[str], book: AddressBook) -> str:
    if len(args) < 1:
        raise IndexError("Enter user name")
    name = args[0]
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")
    if not record.birthday:
        return f"{name} has no birthday set."
    return str(record.birthday)

@input_error
def birthdays(args: list[str], book: AddressBook) -> str:
    items = book.get_upcoming_birthdays(days=7)
    if not items:
        return "No upcoming birthdays next week."
    by_date: dict[str, list[str]] = {}
    for el in items:
        by_date.setdefault(el["congratulation_date"], []).append(el["name"])
    lines = []
    for d in sorted(by_date.keys()):
        lines.append(f"{d}: {', '.join(sorted(by_date[d]))}")
    return "\n".join(lines)



def main() -> None:
    book = AddressBook()   
    print("Welcome to the assistant bot! Type 'help' to see commands.")
    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if command in ("close", "exit"):
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "help" or command == "?":
            print(help_text())
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_phone(args, book))
        elif command == "phone":
            print(show_phones(args, book))
        elif command == "all":
            print(show_all(args, book))
        elif command == "delete":
            print(delete_contact(args, book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(args, book))
        elif command == "":
            print("Enter the argument for the command")
        else:
            print("Invalid command. Type 'help' to see available commands.")


if __name__ == "__main__":
    main()
