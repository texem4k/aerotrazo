"""Punto de entrada: python -m aerotrazo.

Solo crea App y la ejecuta, bajo `if __name__ == "__main__"`. Sin lógica propia.
Dependencias: app.
"""

from aerotrazo.app import App

if __name__ == "__main__":
    App().run()
