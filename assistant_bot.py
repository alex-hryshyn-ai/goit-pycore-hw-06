from collections import UserDict

# ---------------- Decorator ----------------

def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            # If there is a specific validation message, show it
            if str(e):
                return str(e)
            # Otherwise, fall back to the generic message
            return "Give me name and phone please."
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Enter user name."
    return inner

# ---------------- Fields ----------------

class Field:
    def __init__(self, value):
        self.value = value
    def __str__(self):
        return str(self.value)

class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value: str):
        value = self._validate(value)
        super().__init__(value)

    def _validate(self, phone: str) -> str:
        phone = phone.strip()
        if not phone.isdigit():
            raise ValueError("Phone must contain only numbers.")
        if len(phone) != 10:
            raise ValueError("Phone must be exactly 10 digits.")
        return phone

# ---------------- Record ----------------

class Record:
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones: list[Phone] = []

    def add_phone(self, phone: str):
        self.phones.append(Phone(phone))
        return "Phone added."

    def find_phone(self, phone: str):
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def remove_phone(self, phone: str):
        p = self.find_phone(phone)
        if not p:
            raise ValueError("Phone not found.")
        self.phones.remove(p)
        return "Phone removed."

    def edit_phone(self, old_phone: str, new_phone: str):
        p = self.find_phone(old_phone)
        if not p:
            raise ValueError("Old phone not found.")
        p.value = Phone(new_phone).value
        return "Phone changed."

    def __str__(self):
        phones = "; ".join(p.value for p in self.phones) or "—"
        return f"Contact name: {self.name.value}, phones: {phones}"

# ---------------- AddressBook ----------------

class AddressBook(UserDict):
    def add_record(self, record: Record):
        self.data[record.name.value] = record
        return "Contact added."

    def find(self, name: str) -> Record | None:
        return self.data.get(name)

    def delete(self, name: str):
        if name not in self.data:
            raise KeyError("Contact not found.")
        del self.data[name]
        return "Contact deleted."

# ---------------- Handlers (decorated) ----------------
# Аргументи приймаємо як у попередньому дз: (args, book)

@input_error
def handle_add(args, book: AddressBook):
    # add <name> <phone>
    if len(args) < 2:
        raise ValueError
    name, phone = args[0], args[1]
    rec = book.find(name)
    if rec is None:
        rec = Record(name)
        rec.add_phone(phone)  # може згенерувати ValueError -> перехопить декоратор
        return book.add_record(rec)
    else:
        return rec.add_phone(phone)

@input_error
def handle_edit(args, book: AddressBook):
    # edit <name> <old_phone> <new_phone>
    if len(args) < 3:
        raise ValueError  # декоратор поверне "Give me name and phone please."
    name, old_p, new_p = args[0], args[1], args[2]
    rec = book.find(name)
    if rec is None:
        raise KeyError  # "Contact not found."
    return rec.edit_phone(old_p, new_p)

@input_error
def handle_phone(args, book: AddressBook):
    # phone <name>
    if len(args) < 1:
        raise IndexError  # "Enter user name."
    name = args[0]
    rec = book.find(name)
    if rec is None:
        raise KeyError
    return "; ".join(p.value for p in rec.phones) or "—"

@input_error
def handle_find(args, book: AddressBook):
    # find <name>
    if len(args) < 1:
        raise IndexError
    name = args[0]
    rec = book.find(name)
    if rec is None:
        raise KeyError
    return str(rec)

@input_error
def handle_delete(args, book: AddressBook):
    # delete <name>
    if len(args) < 1:
        raise IndexError
    name = args[0]
    return book.delete(name)

# ---------------- CLI ----------------

def parse_input(user_input: str):
    parts = user_input.split()
    if not parts:
        return "", []
    return parts[0].lower(), parts[1:]

def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:
        command, args = parse_input(input("Enter a command: "))

        if command in ("close", "exit"):
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(handle_add(args, book))

        elif command == "edit":
            print(handle_edit(args, book))

        elif command == "phone":
            print(handle_phone(args, book))

        elif command == "find":
            print(handle_find(args, book))

        elif command == "delete":
            print(handle_delete(args, book))

        elif command == "all":
            if not book.data:
                print("No contacts found.")
            else:
                for rec in book.data.values():
                    print(rec)

        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()
