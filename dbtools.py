import sqlite3

# User-related
def getuser(login: str):
    connection = sqlite3.connect("sklep.db")
    result = connection.execute("SELECT * FROM uzytkownicy WHERE login = ?", (login,)).fetchone()
    connection.close()

    if result is None:
        return None
    return result

def registeruser(login: str, haslo: str):
    connection = sqlite3.connect("sklep.db")
    connection.execute("INSERT INTO uzytkownicy (login, haslo) VALUES (?, ?)", (login, haslo,))
    connection.commit()
    connection.close()
    return True

# Product-related
def getproducts():
    connection = sqlite3.connect("sklep.db")
    # JOIN łączy produkt z jego kategorią (klucz obcy kategoria_id)
    result = connection.execute("""
        SELECT produkty.nazwa, produkty.cena, produkty.ilosc, kategorie.nazwa
        FROM produkty
        JOIN kategorie ON produkty.kategoria_id = kategorie.id
        ORDER BY kategorie.nazwa, produkty.nazwa
    """).fetchall()
    connection.close()

    return result