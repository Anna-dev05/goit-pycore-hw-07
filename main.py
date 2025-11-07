
from __future__ import annotations
from collections import UserDict
from typing import Optional, List, Tuple, Callable


class Field:
    def __init__(self, value: str) -> None:
        self.value = value
    def __str__(self) -> str:
        return str(self.value)

class Name(Field):
    def __init__(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValueError("Ім'я не може бути порожнім")
        super().__init__(value)

class Phone(Field):
    def __init__(self, value: str) -> None:
        digits = value.strip()
        if not digits.isdigit():
            raise ValueError("Телефон має містити тільки цифри")
        if len(digits) != 10:
            raise ValueError("Телефон має містити рівно 10 цифр")
        super().__init__(digits)

class Record:
    def __init__(self, name: str) -> None:
        self.name: Name = Name(name)
        self.phones: List[Phone] = []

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
                self.phones[i] = Phone(new_phone)  # валідація тут
                return True
        return False

    def find_phone(self, phone: str) -> Optional[str]:
        for p in self.phones:
            if p.value == phone:
                return p.value
        return None

    def __str__(self) -> str:
        phones = "; ".join(p.value for p in self.phones) if self.phones else "—"
        return f"Contact name: {self.name.value}, phones: {phones}"

class AddressBook(UserDict):
    def add_record(self, record: Record) -> None:
        self.data[record.name.value] = record
    def find(self, name: str) -> Optional[Record]:
        return self.data.get(name)
    def delete(self, name: str) -> bool:
        if name in self.data:
            del self.data[name]
            return True
        return False


def input_error(func: Callable):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError as e:
            return str(e) or "Contact not found."
        except ValueError as e:
            return str(e) or "Give me name and phone please."
        except IndexError as e:
            return str(e) or "Enter the argument for the command"
    return inner


BOOK = AddressBook()  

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
        "  add-phone <name> <phone>                → add extra phone to contact\n"
        "  change <name> <old_phone> <new_phone>   → replace phone\n"
        "  remove-phone <name> <phone>             → delete phone from contact\n"
        "  find-phone <name> <phone>               → search phone in contact\n"
        "  phone <name>                            → show all phones of contact\n"
        "  delete <name>                           → delete contact\n"
        "  all                                     → list all contacts\n"
        "  help | ?                                → show this help\n"
        "  close | exit                            → quit"
    )


def hello() -> str:
    return "How can I help you?"

@input_error
def add_contact(args: list[str], book: AddressBook) -> str:
    if len(args) < 2:
        raise ValueError("Give me name and phone please.")
    name, phone = args[0], args[1]
    record = book.find(name)
    if record is None:
        record = Record(name)
        record.add_phone(phone)
        book.add_record(record)
        return f"Added contact: {name} → {phone}"
    record.add_phone(phone)
    return f"Appended phone to {name}: {phone}"

@input_error
def add_phone(args: list[str], book: AddressBook) -> str:
    if len(args) < 2:
        raise ValueError("Give me name and phone please.")
    name, phone = args[0], args[1]
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")
    record.add_phone(phone)
    return f"Added phone to {name}: {phone}"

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
def remove_phone(args: list[str], book: AddressBook) -> str:
    if len(args) < 2:
        raise ValueError("Usage: remove-phone <name> <phone>")
    name, phone = args[0], args[1]
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")
    if record.remove_phone(phone):
        return f"Removed phone from {name}: {phone}"
    raise KeyError("Phone not found.")

@input_error
def find_phone(args: list[str], book: AddressBook) -> str:
    if len(args) < 2:
        raise ValueError("Usage: find-phone <name> <phone>")
    name, phone = args[0], args[1]
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")
    found = record.find_phone(phone)
    if not found:
        raise KeyError("Phone not found.")
    return found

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
    lines = [str(rec) for _, rec in sorted(book.data.items())]
    return "\n".join(lines)

@input_error
def delete_contact(args: list[str], book: AddressBook) -> str:
    if len(args) < 1:
        raise IndexError("Enter user name")
    name = args[0]
    if book.delete(name):
        return "Deleted."
    raise KeyError("Contact not found.")


def main() -> None:
    print("Assistant CLI ready. Type 'help' to see commands.")
    while True:
        user_input = input("> ")
        cmd, args = parse_input(user_input)

        if cmd in ("close", "exit"):
            print("Good bye!")
            break
        elif cmd == "hello":
            print(hello())
        elif cmd == "add":
            print(add_contact(args, BOOK))
        elif cmd == "add-phone":
            print(add_phone(args, BOOK))
        elif cmd == "change":
            print(change_phone(args, BOOK))
        elif cmd == "remove-phone":
            print(remove_phone(args, BOOK))
        elif cmd == "find-phone":
            print(find_phone(args, BOOK))
        elif cmd == "phone":
            print(show_phones(args, BOOK))
        elif cmd == "delete":
            print(delete_contact(args, BOOK))
        elif cmd == "all":
            print(show_all(args, BOOK))
        elif cmd in ("help", "?"):
            print(help_text())
        elif cmd == "":
            print("Enter the argument for the command")
        else:
            print("Invalid command. Type 'help' to see available commands.")

if __name__ == "__main__":
    main()
