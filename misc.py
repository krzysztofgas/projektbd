from os import system, name
from time import sleep


def wyczysc():
    system("cls" if name == "nt" else "clear")


def notify(wiadomosc: str, czas: int):
    wyczysc()
    print(wiadomosc)
    sleep(czas)
    wyczysc()


# Kody ANSI - zmieniają kolor i styl tekstu w konsoli
RESET = "\033[0m"
POGRUBIENIE = "\033[1m"
CZERWONY = "\033[31m"
ZOLTY = "\033[33m"
CYJAN = "\033[36m"


# 1399.0 -> "1 399,00 zł"
def formatuj_cene(cena: float):
    return f"{cena:,.2f}".replace(",", " ").replace(".", ",") + " zł"


def wyswietl_produkty(produkty: list):
    if not produkty:
        print("Brak produktów w sklepie.")
        return

    # Kolumna z nazwą ma szerokość najdłuższej nazwy
    szer = max(len("NAZWA"), max(len(p[0]) for p in produkty))
    linia_nazwa = "─" * (szer + 2)
    linia_cena = "─" * 15
    linia_ilosc = "─" * 9
    # Szerokość wnętrza całej tabeli (3 kolumny + 2 pionowe kreski)
    calosc = len(linia_nazwa) + len(linia_cena) + len(linia_ilosc) + 2

    # :<10 wyrównuje do lewej, :>10 do prawej, :^10 do środka
    print(f"┌{linia_nazwa}┬{linia_cena}┬{linia_ilosc}┐")
    print(
        f"│ {POGRUBIENIE}{'NAZWA':<{szer}}{RESET} │ {POGRUBIENIE}{'CENA':>13}{RESET} │ {POGRUBIENIE}{'ILOŚĆ':>7}{RESET} │"
    )

    poprzednia = None
    for nazwa, cena, ilosc, kategoria in produkty:
        # Nagłówek kategorii pojawia się, gdy zaczyna się nowa grupa
        if kategoria != poprzednia:
            # Pierwsza linia zamyka kolumny (┴), kolejna otwiera je na nowo (┬)
            print(f"├{linia_nazwa}┴{linia_cena}┴{linia_ilosc}┤")
            print(f"│{POGRUBIENIE}{CYJAN}{kategoria.upper():^{calosc}}{RESET}│")
            print(f"├{linia_nazwa}┬{linia_cena}┬{linia_ilosc}┤")
            poprzednia = kategoria

        cena_tekst = formatuj_cene(cena)

        # Czerwony - brak towaru, żółty - końcówka
        if ilosc == 0:
            kolor = CZERWONY
        elif ilosc <= 5:
            kolor = ZOLTY
        else:
            kolor = ""

        print(f"│ {nazwa:<{szer}} │ {cena_tekst:>13} │ {kolor}{ilosc:>7}{RESET} │")

    print(f"└{linia_nazwa}┴{linia_cena}┴{linia_ilosc}┘")


# Pyta aż do skutku o liczbę całkowitą nie mniejszą niż minimum
def podaj_liczbe(pytanie: str, minimum: int = 1):
    while True:
        try:
            liczba = int(input(pytanie))
            if liczba >= minimum:
                return liczba
        except ValueError:
            pass
        print(f"Podaj liczbę całkowitą, minimum {minimum}.")


def podaj_cene(pytanie: str):
    while True:
        try:
            cena = float(input(pytanie).replace(",", "."))
            if cena >= 0:
                return cena
        except ValueError:
            pass
        print("Podaj poprawną cenę, np. 99,99.")


def wyswietl_zamowienie(numer: int, data: str, pozycje: list, suma: float):
    print(f"\n{POGRUBIENIE}Zamówienie nr {numer}{RESET}  ({data})")
    for nazwa, ilosc, cena in pozycje:
        print(
            f"  {nazwa} x{ilosc} po {formatuj_cene(cena)} = {formatuj_cene(ilosc * cena)}"
        )
    print(f"  Razem: {formatuj_cene(suma)}")


def pauza():
    input("\nNaciśnij Enter, aby kontynuować...")
    wyczysc()
