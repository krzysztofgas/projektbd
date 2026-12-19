import sqlite3

from misc import (
    wyczysc,
    notify,
    wyswietl_produkty,
    wyswietl_zamowienie,
    formatuj_cene,
    podaj_liczbe,
    podaj_cene,
    pauza,
)
from dbtools import (
    query,
    getuser,
    registeruser,
    getproducts,
    addtocart,
    getcart,
    buy,
    getorders,
    getorderitems,
)


# Pyta o produkt i ilość. Zwraca (produkt_id, ilosc) albo None.
def wybierz_produkt():
    wyswietl_produkty(getproducts())
    produkt_id = podaj_liczbe("\nNumer produktu (0 - anuluj): ", 0)
    if produkt_id == 0:
        return None
    if not query("SELECT id FROM produkty WHERE id = ?", (produkt_id,)):
        notify("Nie ma takiego produktu.", 1)
        return None
    return produkt_id, podaj_liczbe("Ilość: ")


def koszyk(uzytkownik_id: int):
    while True:
        wyczysc()
        pozycje = getcart(uzytkownik_id)
        if not pozycje:
            notify("Koszyk jest pusty.", 1)
            return
        print("Twój koszyk:")
        suma = 0
        for pozycja_id, produkt_id, nazwa, ilosc, cena in pozycje:
            print(f"{pozycja_id}. {nazwa} x{ilosc} = {formatuj_cene(cena * ilosc)}")
            suma += cena * ilosc
        print(f"Razem: {formatuj_cene(suma)}")
        print("\n1. Kup wszystko")
        print("2. Usuń pozycję")
        print("3. Wróć")
        match input("Twój wybór: "):
            case "1":
                zakupy = [(p[1], p[3]) for p in pozycje]
                numer = buy(uzytkownik_id, zakupy, z_koszyka=True)
                if numer:
                    notify(f"Dziękujemy za zakupy! Numer zamówienia: {numer}", 2)
                    return
                notify("Za mało towaru w magazynie.", 2)
            case "2":
                pozycja_id = podaj_liczbe("Numer pozycji: ")
                # Warunek na uzytkownik_id - nie można usunąć czegoś z cudzego koszyka
                query(
                    "DELETE FROM koszyk WHERE id = ? AND uzytkownik_id = ?",
                    (pozycja_id, uzytkownik_id),
                )
            case "3":
                wyczysc()
                return


def historia(uzytkownik_id: int):
    wyczysc()
    print("Twoje zamówienia:")
    zamowienia = getorders(uzytkownik_id)
    if not zamowienia:
        print("Nie masz jeszcze żadnych zamówień.")
    for numer, data, suma in zamowienia:
        wyswietl_zamowienie(numer, data, getorderitems(numer), suma)
    pauza()


# Panel administratora - dodawanie, zmienianie i usuwanie elementów w tabelach
def panel_admina():
    while True:
        wyczysc()
        print("Panel administratora")
        wyswietl_produkty(getproducts())
        print("\nKategorie:")
        for kategoria_id, nazwa in query("SELECT * FROM kategorie"):
            print(f"{kategoria_id}. {nazwa}")
        print("\n1. Dodaj produkt")
        print("2. Edytuj produkt")
        print("3. Usuń produkt")
        print("4. Dodaj kategorię")
        print("5. Zmień nazwę kategorii")
        print("6. Usuń kategorię")
        print("7. Wróć")
        # try łapie błędy z bazy, np. złamanie klucza obcego
        try:
            match input("Twój wybór: "):
                case "1":
                    nazwa = input("Nazwa: ")
                    cena = podaj_cene("Cena: ")
                    ilosc = podaj_liczbe("Ilość: ", 0)
                    kategoria_id = podaj_liczbe("Numer kategorii: ")
                    query(
                        "INSERT INTO produkty (nazwa, cena, ilosc, kategoria_id) VALUES (?, ?, ?, ?)",
                        (nazwa, cena, ilosc, kategoria_id),
                    )
                    notify("Dodano produkt.", 1)
                case "2":
                    produkt_id = podaj_liczbe("Numer produktu: ")
                    nazwa = input("Nowa nazwa: ")
                    cena = podaj_cene("Nowa cena: ")
                    ilosc = podaj_liczbe("Nowa ilość: ", 0)
                    kategoria_id = podaj_liczbe("Nowy numer kategorii: ")
                    query(
                        "UPDATE produkty SET nazwa = ?, cena = ?, ilosc = ?, kategoria_id = ? WHERE id = ?",
                        (nazwa, cena, ilosc, kategoria_id, produkt_id),
                    )
                    notify("Zapisano zmiany.", 1)
                case "3":
                    query(
                        "DELETE FROM produkty WHERE id = ?",
                        (podaj_liczbe("Numer produktu: "),),
                    )
                    notify("Gotowe.", 1)
                case "4":
                    query(
                        "INSERT INTO kategorie (nazwa) VALUES (?)", (input("Nazwa: "),)
                    )
                    notify("Dodano kategorię.", 1)
                case "5":
                    kategoria_id = podaj_liczbe("Numer kategorii: ")
                    query(
                        "UPDATE kategorie SET nazwa = ? WHERE id = ?",
                        (input("Nowa nazwa: "), kategoria_id),
                    )
                    notify("Zapisano zmiany.", 1)
                case "6":
                    query(
                        "DELETE FROM kategorie WHERE id = ?",
                        (podaj_liczbe("Numer kategorii: "),),
                    )
                    notify("Gotowe.", 1)
                case "7":
                    wyczysc()
                    return
        except sqlite3.IntegrityError:
            notify(
                "Błąd klucza obcego: kategoria nie istnieje albo element jest używany w innej tabeli.",
                3,
            )


# Menu zalogowanego użytkownika
def shop(uzytkownik):
    uzytkownik_id, login = uzytkownik[0], uzytkownik[1]
    while True:
        wyczysc()
        print(f"Zalogowano jako: {login}")
        print("1. Kup teraz")
        print("2. Dodaj do koszyka")
        print("3. Mój koszyk")
        print("4. Moje zamówienia")
        print("5. Wyloguj się")
        if login == "admin":
            print("6. Panel administratora")
        match input("Twój wybór: "):
            case "1":
                wyczysc()
                wybrane = wybierz_produkt()
                if wybrane:
                    numer = buy(uzytkownik_id, [wybrane])
                    if numer:
                        notify(f"Dziękujemy za zakup! Numer zamówienia: {numer}", 2)
                    else:
                        notify("Za mało towaru w magazynie.", 2)
            case "2":
                wyczysc()
                wybrane = wybierz_produkt()
                if wybrane:
                    addtocart(uzytkownik_id, *wybrane)
                    notify("Dodano do koszyka.", 1)
            case "3":
                koszyk(uzytkownik_id)
            case "4":
                historia(uzytkownik_id)
            case "5":
                wyczysc()
                return
            case "6" if login == "admin":
                panel_admina()
            case _:
                notify("Nieprawidłowe wejście.", 1)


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
            elif uzytkownik[2] != haslo:
                notify("Błędne hasło.", 1)
            else:
                shop(uzytkownik)
        case "2":
            wyczysc()
            login = str(input("Nazwa użytkownika: "))
            haslo = input("Hasło: ")

            istniejacy_uzytkownik = getuser(login)
            if istniejacy_uzytkownik is not None:
                notify("Użytkownik o podanym loginie już istnieje.", 1)
            elif not login or not haslo:
                notify("Login i hasło nie mogą być puste.", 1)
            else:
                registeruser(login, haslo)
                notify("Poprawnie zarejestrowano!", 1)
                shop(getuser(login))  # automatyczne logowanie po rejestracji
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
