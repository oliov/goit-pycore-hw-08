import sys
from functools import wraps
from collections import UserDict
import re
from datetime import datetime, timedelta
import pickle

INPUT = 0
USERNAME = 0
DATABASE = 1



class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

    def __repr__(self):  # helps while debuging (print values instead memory addresses)
        return str(self.value)


class Name(Field):
    # реалізація класу
    pass


class Phone(Field):
    def __init__(self, value):
        # regex checks input number is exactly 10 digits
        if re.fullmatch(r'\d{10}', value):
            super().__init__(value)
        else:
            raise ValueError("Phone number must be 10 digits")


class Birthday(Field):
    def __init__(self, value):
        try:
            __date = datetime.strptime(value, "%d.%m.%Y").date()
            super().__init__(__date)
            
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
    def __str__(self):
        return str(self.value)

    def __repr__(self):  # helps while debuging (print values instead memory addresses)
        return str(self.value) 


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone: str):
        self.phones.append(Phone(phone))

    def edit_phone(self, old_phone, new_phone):
        for phone in self.phones:
            if str(phone) == old_phone:
                phone.value = new_phone

    def find_phone(self, query):
        for phone in self.phones:
            if str(phone) == query:
                return query
    
    def add_birthday(self, date):
        self.birthday = Birthday(date)

    # реалізація класу

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"

    def __repr__(self):
        return str((self.name, self.phones))


class AddressBook(UserDict):
    def __init__(self):
        super().__init__()

    def add_record(self, record):
        self.data[str(record.name)] = record

    def find(self, query):
        for name, record in self.data.items():
            if str(name) == query:
                return record

    def delete(self, name):
        del self.data[name]
    

    def get_upcoming_birthdays(self) -> list:
        try: 
            upcoming_congratulations = [] # keeps congratulations date
            for value in self.data.values(): 
                today = datetime.today().date() # keeps today date

                # takes date from input, replaces year and saves it 
                upcoming = value.birthday.value.replace(year=today.year)

                saturday = upcoming.weekday() == 5 # does upcoming date is saturday?
                sunday = upcoming.weekday() == 6 #  sunday?

                # checks if date is in 7 days range
                if today <= upcoming <= today + timedelta(days=6): 
                    if saturday:
                        upcoming += timedelta(days=2) # shift congrats date by 2 days 
                    if sunday:
                        upcoming += timedelta(days=1) #shifts on 1 day 

                    #saves date in resulting list
                    upcoming_congratulations.append({'name': str(value.name), 'congratulation_date': upcoming.strftime('%d.%m.%Y')}) 

            return upcoming_congratulations

        except Exception as err_msg: # catches errors
            return []

def input_error(func):
    @wraps(func)
    def inner(*args):
        try:
            # saves current function name to adapt checks
            func_name = func.__name__
            is_add = func_name is add_contact.__name__
            is_change = func_name is change_contact.__name__
            is_parser = func_name is parse_input.__name__
            is_birthdays = func_name is birthdays.__name__
            is_add_birthday = func_name is add_birthday.__name__
            is_show_birthday = func_name is show_birthday.__name__

            if is_add_birthday:
                if len(args[INPUT]) != 2:
                    return "Syntax: add-birthday name DD.MM.YYY"

            if is_parser:
                if len(args[INPUT]) == 0:
                    return 'error'

            if is_change:
                if len(args[INPUT]) != 3:
                    return "Syntax: name oldphone newphone"

            if is_add: 
                if len(args[INPUT]) != 2:
                    return "Syntax: give me name and phone"
                is_user_exists = args[INPUT][USERNAME] in args[DATABASE] 

            return func(*args)
        except ValueError as err_msg:
            return err_msg
        except KeyError:
            return 'Contact not found'
        except IndexError:
            return 'Contact not found'
        except Exception as err_msg:
            return err_msg
    return inner

def modify_database(args):
    name, phone = args[INPUT]
    new_record = Record(name)
    new_record.add_phone(phone)
    args[DATABASE].add_record(new_record)

@input_error
def add_contact(*args):
    name, phone = args[INPUT]
    if args[DATABASE].find(name):
        args[DATABASE][name].add_phone(phone)
        return "Phone added"
    modify_database(args)
    return "Contact added"

@input_error
def change_contact(*args):
    #modify_database(args)
    name, old_phone, new_phone = args[INPUT]
    args[DATABASE][name].edit_phone(old_phone, new_phone)
    return "Contact changed"
    
@input_error
def show_phone(*args):
    return args[DATABASE][args[INPUT][USERNAME]]
        
@input_error
def show_all(*args):
    contacts = []
    for value in args[DATABASE].values():
        contacts.append(f'{value}')

    return '\n'.join(contacts)

def invalid_cmd(*args):
    return "Invalid command"

@input_error
def parse_input(user_input):
    cmd, *args = user_input.split()
    return cmd.casefold(), *args

def hello(*args):
    return 'How can I help you?'

@input_error
def add_birthday(*args):
    name, birthday = args[INPUT] 
    args[DATABASE][name].add_birthday(birthday)
    return 'Birthday added'

@input_error
def show_birthday(*args):
    #name = args[INPUT]
    return args[DATABASE][args[INPUT][USERNAME]].birthday
    # реалізація

@input_error
def birthdays(*args):
    birthdays_list = args[DATABASE].get_upcoming_birthdays()
    if len(birthdays_list) == 0:
        return "No upcoming birthdays"
    congrats = []
    for day in birthdays_list:
        congrats.append(f'{day['name']}: {day['congratulation_date']}')
    return '\n'.join(congrats)
    # реалізація

def load_data(filename="addressbook.pkl"):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()  # Повернення нової адресної книги, якщо файл не знайдено


def save_data(book, filename="addressbook.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def main():
    #contacts = {'test255': 255} #database
    #contacts = AddressBook()
    contacts = load_data()
    
    # bot's functions dict
    run = {'add': add_contact, 'change': change_contact
            ,'phone':show_phone, 'all': show_all
            ,'error': invalid_cmd, 'hello': hello
            , 'add-birthday': add_birthday, "birthdays": birthdays
            , 'show-birthday': show_birthday
    }

    while True:

        # waits for input, parses command and arguments, and runs function
        cmd, *args = parse_input(input("Hello Friend! #: "))

        if cmd == 'close' or cmd == 'exit':
            print("Good bye!")
            save_data(contacts)
            break

        if cmd in run:
            print(run[cmd](args, contacts))

        else:
            print(invalid_cmd())

if __name__ == '__main__':
    main()