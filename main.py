import sqlite3
from time import sleep

from misc import wyczysc, notify, wyswietl_produkty
from dbtools import getuser, registeruser, getproducts

# jakiś tam config żeby foreign keys działały
conn = sqlite3.connect("sklep.db")
conn.execute("PRAGMA foreign_keys = ON")
conn.commit()

def shop():
    ...

while True:
    print("Witamy w sklepie internetowym MediaExpert!")
    print("Co chciałbyś dzisiaj zrobić?")
    print("1. Zaloguj się")
    print("2. Zarejestruj się")
    print("3. Przeglądaj nasze produkty")
    print("4. Wyjdź")
    wybor = str(input("Twój wybór: "))
    match wybor:
        case "1":
            wyczysc()
            login = str(input("Nazwa użytkownika: "))
            haslo = input("Hasło: ")
            uzytkownik = getuser(login)
            if uzytkownik is None:
                notify("Użytkownik nie istnieje.", 1)
            # Użytkownik zalogowany - funckja shopowania
        case "2":
            wyczysc()
            login = str(input("Nazwa użytkownika: "))
            haslo = input("Hasło: ")

            istniejacy_uzytkownik = getuser(login)
            if istniejacy_uzytkownik is not None:
                notify("Użytkownik o podanym loginie już istnieje.", 1)
            registeruser(login, haslo)
            notify("Poprawnie zarejestrowano!", 1)
            # Użytkownik również automatycznie zalogowany - funckja shopowania
        case "3":
            wyczysc()
            print("Nasze produkty:")
            wyswietl_produkty(getproducts())
            input("\nNaciśnij Enter, aby wrócić do menu...")
            wyczysc()
        case "4":
            break
        case _:
            notify("Nieprawidłowe wejście.", 1)