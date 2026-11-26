import re
from time import sleep

class Client:
    def __init__(self, password, name, id, balance = 0):
        self.balance = balance
        self.id = id
        self.name = name
        self.password = password

    def popolnenie(self, amount):
        code = input("Введите пин-код: ")
        while code != self.password:
            print("Неверный пинкод. Попробуйте снова")
            code = input("Введите пин-код: ")
        if amount > 100000:
            print("Максимальная сумма пополнения - 100000\n")
        elif amount > 1000:
            self.balance += amount
            print(f"Счет успешно пополнен. Текущая сумма: {self.balance}")
        else:
            print("Сумма пополнения должна быть больше 0.")

    def withdraw(self, amount):
        code = input("Введите пин-код: ")
        while code != self.password:
            print("Неверный пинкод. Попробуйте снова")
            code = input("Введите пин-код: ")
        if amount > self.balance:
            print(f"Недостаточно средств. Баланс: {self.balance} ")
        else:
            self.balance -= amount
            print(f"Снято {amount}. Текущий баланс: {self.balance}")


    def balancee(self):
        print(f"Текущий баланс: {self.balance}")
    

    def change_name(self, new_name):
        self.name = new_name
        print("Имя успешно изменено")


    def change_id(self, new_id):
        self.id = new_id
        print("ID успешно изменено")   


    def change_password(self, new_password):
        self.password = new_password
        print("Пин-код успешно изменен")




class ATM:
    def __init__(self):
        self.clients = {}

    def add_client(self, client):
        self.clients[client.id] = client
        print(f"Клиент {client.name} добавлен.")
    
    def get_client(self, id):
        return self.clients.get(id, None)
    
    def vyhod(self):
        choice_exit = input("Вы уверены что хотите выйти из программы?(да/нет)")
        while choice_exit != "да" and choice_exit != "нет":
            print("Такой команды несуществует")
            choice_exit = input("Вы уверены что хотите выйти из программы?(да/нет)")
        if choice_exit == "да":
            exit()
        else:
            print("\nВозвращение в меню...\n")
            sleep(1)
            interface()

def interface():
    atm = ATM()

    while True:
        print("="*30)
        print(
        "1. Добавить клиента\n" \
        "2. Пополнить счет\n" \
        "3. Снять деньги\n" \
        "4. Показать баланс\n" \
        "5. Изменить данные\n" \
        "0. Выход")
        print("="*30)
        choice = input("Выберите раздел(0-5): ")
        if choice == "1":
            id = input("Введите ID клиента: ")
            name = input("Введите имя клиента: ")
            balance = float(input("Введите начальный баланс: "))

            password = input("Введите пин-код клиента(пин-код должен состоять из цифр, также длинна пин-кода должна быть не менее 4 цифр): ")
            code_len = len(password)
            while code_len < 4:
                print("Длинна пин-кода меньше чем 4 цифры")
                password = input("Введите пин-код клиента(пин-код должен состоять из цифр, также длинна пин-кода должна быть не менее 4 цифр): ")
                code_len = len(password)
            client = Client(password, name, id, balance)
            atm.add_client(client)
        elif choice == "2":
            id = (input("Введите ID клиента: "))
            amount = float(input("Введите сумму пополнения (не более 100000): "))
            client = atm.get_client(id)
            if client:
                client.popolnenie(amount)
            else:
                print("Клиент не найден")
        elif choice == "3":
            id = (input("Введите ID клиента: "))
            amount = float(input("Введите сумму снятия: "))
            client = atm.get_client(id)
            if client:
                client.withdraw(amount)
            else:
                print("Клиент не найден.")
        elif choice == "4":
            id = (input("Введите ID клиента: "))
            client = atm.get_client(id)
            if client:
                client.balancee()
            else:
                print("Клиент не найден")
        elif choice == "5":
            id = (input("Введите ID клиента: "))
            client = atm.get_client(id)
            if client:
                while True:
                    choice_change = input("Что вы хотите изменить(0-3)?:\n1.Имя\n 2.ID\n 3.Пин-код\n 0.Выход")
                    if choice_change == "1":
                        new_name = input("Введите новое имя: ")
                        client.change_name(new_name)
                    elif choice_change == "2":
                        new_id = input("Введите новый ID")
                        client.change_id(new_id)
                    elif choice_change == "3":
                        new_password = input("Введите новый пин-код")
                        client.change_password(new_password)
                    elif choice_change == "0":
                        break
                    else:
                        print("Такого раздела нет")
            else:
                print("Клиент не найден")
        elif choice == "0":
            atm.vyhod()
        else:
            print("Такого раздела нет")

if __name__ == "__main__":
    interface()