import random
from datetime import datetime
from functools import wraps

class InsufficientFundsError(Exception):
    pass  # недостаточно средств

class NegativeAmountError(Exception):
    pass  # отрицательная сумма

class ZeroAmountError(Exception):
    pass  # сумма равна нулю

def logger(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        instance = args[0]
        name = func.__name__
        accnum = instance.name
        time = datetime.now().strftime("%H:%M:%S %Y-%B-%d") # через now()                                      # Есть варик в будущем записывать иначе, когда придеться вписывать amount=50 (хз когда)
        amount = args[1] if len(args) > 1 else "нет суммы"                                          # Безопасно достаем сумму, даже если она передана как kwargs (amount=50)
        #                                                                                      # amount = kwargs.get('amount')
        result = func(*args, **kwargs)                                                         # if amount is None and args:
        #                                                                                      #    amount = args[0]        # Так как self мы вынесли в параметры wrapper, amount теперь args[0]
        balance = instance.balance
        with open('loglist.txt', 'a', encoding='utf-8') as file:
            file.write(f"{time} | {accnum } | {name} | Сумма: {amount} | Баланс: {balance}\n")
        return result
    return wrapper

class BankAccount:
    
    def __init__(self, name, balance):
        self.name = name
        self.balance = balance
    
    
    @logger  
    def withdraw(self, amount):
        if amount == 0:
            raise ZeroAmountError('Сумма равна нулю!')
        if amount < 0:
            raise NegativeAmountError('Сумма не может быть отрицательной!')
        if self.balance < amount:
            raise InsufficientFundsError("На вашем счету недостаточно средств!")
        self.balance -= amount
        print(f'Вы сняли с вашего счёта {amount}. Ваш текущий счёт: {self.balance}')
    
    @logger
    def deposit(self, amount):
        if amount < 0:
            raise NegativeAmountError('Сумма не может быть отрицательной!')
        if amount == 0:
            raise ZeroAmountError('Сумма равна нулю!')  
        self.balance += amount
        print(f'Вы внесли на ваш счёт {amount} средств. Ваш текущий счёт: {self.balance}')
        
    
    @logger
    def transfer(self, amount, other_account):
        if amount < 0:
            raise NegativeAmountError('Сумма не может быть отрицательной!')
        if amount == 0:
            raise ZeroAmountError('Сумма равна нулю!')
        if self.balance < amount:
            raise InsufficientFundsError("На вашем счету недостаточно средств!")
        self.balance -= amount 
        other_account.balance += amount
        print(f'Вы перевели {amount} на счёт {other_account.name}. Ваш текущий баланс: {self.balance}\n')
    
    def get_balance(self):
        print(f'Владелец: {self.name} | Баланс: {self.balance}')

    def show_history(self):
        try:
            with open ('loglist.txt', 'r', encoding='utf-8') as file:
                # Убрали file.readlines(), сразу читаем в цикле    
                for line in file:
                    # Обязательно указываем разделитель!
                    parts = line.strip().split(' | ')
                    # Защита от пустых или кривых строк
                    if len(parts) >= 5:
                        data, accname, func, summa, balance = parts
                        if self.name == accname:
                            print(f'{data} | {func} | {summa} | {balance}')
        except FileNotFoundError:
            print('Транзакций ещё не производилось!\n')

# До этой точки можно сказать, что я минимально использовал нейронку, так как я не знаю, как ещё работать хорошо с словарями 
class AccountNotFoundError(Exception):
    pass # аккаунт не найден

class Bank:
    
    def __init__(self):
        # Наша "база данных" аккаунтов. Изначально пустая.
        self.accounts = {}
    
    def create_account(self, name, initial_balance=0):
        # 1. Генерируем уникальный номер счета (например, 5-значный)
        while True:
            account_number = str(random.randint(10000, 99999))
            # Защита от совпадений: проверяем, нет ли уже такого номера
            if account_number not in self.accounts:
                break
        
        # 2. Создаем сам объект аккаунта (используя класс BankAccount)
        new_account = BankAccount(name, initial_balance)
        
        # 3. КЛАДЕМ В СЛОВАРЬ!
        self.accounts[account_number] = new_account
        
        # 4. (попытка) Сохранить аккаунт в файл
        
        with open ('BankAccount_list.txt', 'a', encoding='UTF-8') as file:
            file.write(f'{account_number} | {name} | {initial_balance}\n')
        
        print(f"Счет успешно открыт! Ваш номер: {account_number}")
        return account_number
    
    def get_account(self, account_number):
    
        # Используем безопасный метод .get(), который вернет None, если ключа нет
        account = self.accounts.get(account_number)
        
        if account is None:
            raise AccountNotFoundError(f"Счет {account_number} не найден в системе!")
            
        return account
    
    def load_accounts(self):
        try:
            with open ('BankAccount_list.txt', 'r', encoding='UTF-8') as file:
                for line in file:
                    parts = line.strip().split(' | ')
                    
                    if len(parts) == 3:
                        account_number = parts[0]
                        name = parts[1]
                        balance = float(parts[2])
                            # ВОССТАНАВЛИВАЕМ ОБЪЕКТ КЛАССА
                        loaded_account = BankAccount(name, balance)
                            
                            # КЛАДЕМ В СЛОВАРЬ (без append)
                        self.accounts[account_number] = loaded_account
            print(f"База данных успешно загружена. Аккаунтов: {len(self.accounts)}")
        except FileNotFoundError:
            print('Файл не найден.')
    
    def show_accounts(self):
        for acc_num, acc_obj in self.accounts.items():
            print(f'Счёт: {acc_num} | Имя: {acc_obj.name} | Баланс: {acc_obj.balance}')
            
    
    def join_account(self):
        acc = input('Выбери аккаунт по номеру!')
        if acc not in self.accounts:
            print('Неверный номер!')
            return None
        
        print(f'Произведён вход в аккаунт {self.accounts[acc].name}')
        # Возвращаем сам объект BankAccount, чтобы с ним можно было работать (снимать/класть деньги)
        return self.accounts[acc] 
    
    def save_accounts(self):
        with open ('BankAccount_list.txt', 'w', encoding='utf-8') as file:
            for acc_num, acc_obj in self.accounts.items():
                file.write(f'{acc_num} | {acc_obj.name} | {acc_obj.balance}\n')


bank = Bank()
bank.load_accounts()
# Главное меню банка
while True:
    bankdata = input("""
        Главное меню банка
    1. Создать аккаунт
    2. Посмотреть аккаунты
    3. Войти в аккаунт
    4. Выход    
    """)
    match bankdata:
        case '1':
            name = input('Введите имя аккаунта:')
            bank.create_account(name)
        case '2':
            bank.show_accounts()
        case '3':
        # Получаем ОРИГИНАЛ объекта из словаря
            acc = bank.join_account()
            # Проверяем, нашел ли банк этот аккаунт (если нет, метод вернул None)
            if acc is None:
                # Ошибку уже напечатал сам метод join_account, поэтому просто возвращаемся в меню
                continue
            while True:
                print(f'Меню клиента {acc.name}')
                usdata = input("""
                1. Депозит
                2. Вывод
                3. Перевод
                4. Посмотреть баланс
                5. Посмотреть транзакции
                6. Выход из аккаунта
                """)
                match usdata:
                    case '1':
                        try:
                            cash = int(input('Введите сумму депозита: '))
                            acc.deposit(cash)
                        except Exception as e:
                            print(f'Ошибка депозита: {e}')
                    case '2':
                        try:
                            cash = int(input(f'Ваш текущий баланс: {acc.balance}. Введите вашу сумму вывода: '))
                            acc.withdraw(cash)
                        except Exception as e:
                            print(f'Ошибка вывода: {e}')
                    case '3':
                        for acc_num, acc_obj in bank.accounts.items():
                            print(f'{acc_num}: Имя {acc_obj.name}, Баланс {acc_obj.balance}')
                        while True:
                        # 1. Оставляем строкой (убрали int)
                            target_num = input('\nВведи номер аккаунта, кому ты хочешь перевести: ')
                            try:
                                # 2. Получаем ОБЪЕКТ получателя из банка
                                receiver = bank.get_account(target_num)
                                
                                amount = int(input("\nВведи сумму перевода: "))
                                
                                # 3. Вызываем перевод от имени ТЕКУЩЕГО аккаунта (acc) в пользу receiver
                                acc.transfer(amount, receiver)
                                break
                            except Exception as e:
                                print(f"Ошибка перевода: {e}")   
                    case '4':
                        acc.get_balance()
                    case '5':
                        acc.show_history()
                    case '6':
                        break
                    case _:
                        print('Неверный ввод')
        case '4':
            bank.save_accounts()
            break
