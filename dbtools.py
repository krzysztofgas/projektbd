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


# pozycje to lista par (produkt_id, ilosc). Zwraca False, gdy czegoś brakuje w magazynie.
def buy(uzytkownik_id: int, pozycje: list, z_koszyka: bool = False):
    connection = sqlite3.connect("sklep.db")
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        for produkt_id, ilosc in pozycje:
            # Zmniejsza stan tylko wtedy, gdy towaru jest wystarczająco dużo
            zmiana = connection.execute(
                "UPDATE produkty SET ilosc = ilosc - ? WHERE id = ? AND ilosc >= ?",
                (ilosc, produkt_id, ilosc),
            )
            if zmiana.rowcount == 0:
                connection.rollback()  # cofa całe zakupy, nie tylko tę pozycję
                return False
            connection.execute(
                "INSERT INTO zakupy (uzytkownik_id, produkt_id, ilosc) VALUES (?, ?, ?)",
                (uzytkownik_id, produkt_id, ilosc),
            )
        if z_koszyka:
            connection.execute(
                "DELETE FROM koszyk WHERE uzytkownik_id = ?", (uzytkownik_id,)
            )
        connection.commit()
        return True
    finally:
        connection.close()


def gethistory(uzytkownik_id: int):
    return query(
        """
        SELECT zakupy.data, produkty.nazwa, zakupy.ilosc
        FROM zakupy
        JOIN produkty ON zakupy.produkt_id = produkty.id
        WHERE zakupy.uzytkownik_id = ?
        ORDER BY zakupy.data, zakupy.id
    """,
        (uzytkownik_id,),
    )
