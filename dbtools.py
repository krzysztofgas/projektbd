import sqlite3


# Jedna funkcja do prostych zapytań: łączy się, wykonuje, zapisuje i zwraca wyniki
def query(sql: str, params: tuple = ()):
    connection = sqlite3.connect("sklep.db")
    connection.execute(
        "PRAGMA foreign_keys = ON"
    )  # bez tego SQLite ignoruje klucze obce
    try:
        result = connection.execute(sql, params).fetchall()
        connection.commit()
        return result
    finally:
        connection.close()


# User-related
def getuser(login: str):
    connection = sqlite3.connect("sklep.db")
    result = connection.execute(
        "SELECT * FROM uzytkownicy WHERE login = ?", (login,)
    ).fetchone()
    connection.close()

    if result is None:
        return None
    return result


def registeruser(login: str, haslo: str):
    connection = sqlite3.connect("sklep.db")
    connection.execute(
        "INSERT INTO uzytkownicy (login, haslo) VALUES (?, ?)",
        (
            login,
            haslo,
        ),
    )
    connection.commit()
    connection.close()
    return True


# Product-related
def getproducts():
    connection = sqlite3.connect("sklep.db")
    # JOIN łączy produkt z jego kategorią (klucz obcy kategoria_id)
    result = connection.execute("""
        SELECT produkty.id || '. ' || produkty.nazwa, produkty.cena, produkty.ilosc, kategorie.nazwa
        FROM produkty
        JOIN kategorie ON produkty.kategoria_id = kategorie.id
        ORDER BY kategorie.nazwa, produkty.nazwa
    """).fetchall()
    connection.close()

    return result


# Cart and purchases
def addtocart(uzytkownik_id: int, produkt_id: int, ilosc: int):
    pozycja = query(
        "SELECT id FROM koszyk WHERE uzytkownik_id = ? AND produkt_id = ?",
        (uzytkownik_id, produkt_id),
    )
    if pozycja:
        query(
            "UPDATE koszyk SET ilosc = ilosc + ? WHERE id = ?", (ilosc, pozycja[0][0])
        )
    else:
        query(
            "INSERT INTO koszyk (uzytkownik_id, produkt_id, ilosc) VALUES (?, ?, ?)",
            (uzytkownik_id, produkt_id, ilosc),
        )


def getcart(uzytkownik_id: int):
    return query(
        """
        SELECT koszyk.id, produkty.id, produkty.nazwa, koszyk.ilosc, produkty.cena
        FROM koszyk
        JOIN produkty ON koszyk.produkt_id = produkty.id
        WHERE koszyk.uzytkownik_id = ?
    """,
        (uzytkownik_id,),
    )


# pozycje to lista par (produkt_id, ilosc).
# Zwraca numer nowego zamówienia albo None, gdy czegoś brakuje w magazynie.
def buy(uzytkownik_id: int, pozycje: list, z_koszyka: bool = False):
    connection = sqlite3.connect("sklep.db")
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        # Jedno zamówienie na całe zakupy
        zamowienie_id = connection.execute(
            "INSERT INTO zamowienia (uzytkownik_id) VALUES (?)", (uzytkownik_id,)
        ).lastrowid
        for produkt_id, ilosc in pozycje:
            # Zmniejsza stan tylko wtedy, gdy towaru jest wystarczająco dużo
            zmiana = connection.execute(
                "UPDATE produkty SET ilosc = ilosc - ? WHERE id = ? AND ilosc >= ?",
                (ilosc, produkt_id, ilosc),
            )
            if zmiana.rowcount == 0:
                connection.rollback()  # cofa całe zamówienie, nie tylko tę pozycję
                return None
            # Cena jest kopiowana, żeby późniejsza zmiana cennika nie zmieniła zamówienia
            connection.execute(
                """
                INSERT INTO pozycje_zamowienia (zamowienie_id, produkt_id, ilosc, cena)
                SELECT ?, id, ?, cena FROM produkty WHERE id = ?
            """,
                (zamowienie_id, ilosc, produkt_id),
            )
        if z_koszyka:
            connection.execute(
                "DELETE FROM koszyk WHERE uzytkownik_id = ?", (uzytkownik_id,)
            )
        connection.commit()
        return zamowienie_id
    finally:
        connection.close()


# Lista zamówień użytkownika razem z ich wartością
def getorders(uzytkownik_id: int):
    return query(
        """
        SELECT zamowienia.id, zamowienia.data,
               SUM(pozycje_zamowienia.ilosc * pozycje_zamowienia.cena)
        FROM zamowienia
        JOIN pozycje_zamowienia ON pozycje_zamowienia.zamowienie_id = zamowienia.id
        WHERE zamowienia.uzytkownik_id = ?
        GROUP BY zamowienia.id
        ORDER BY zamowienia.id
    """,
        (uzytkownik_id,),
    )


# Lista rzeczy z jednego zamówienia
def getorderitems(zamowienie_id: int):
    return query(
        """
        SELECT produkty.nazwa, pozycje_zamowienia.ilosc, pozycje_zamowienia.cena
        FROM pozycje_zamowienia
        JOIN produkty ON pozycje_zamowienia.produkt_id = produkty.id
        WHERE pozycje_zamowienia.zamowienie_id = ?
        ORDER BY pozycje_zamowienia.id
    """,
        (zamowienie_id,),
    )
