"""
Ponto de entrada da aplicação StockPro v2.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import tkinter as tk
from database.connection import init_db


def start_app():
    """Inicializa o banco e abre a tela de login."""
    init_db()

    root = tk.Tk()
    root.withdraw()  # Oculta janela raiz

    def on_login_success():
        from views.main_view import MainView
        app = MainView()
        app.show_default()
        # Garante foco na janela principal
        app.lift()
        app.focus_force()
        app.mainloop()

    from views.login_view import LoginView
    LoginView(root, on_success=on_login_success)
    root.mainloop()


if __name__ == "__main__":
    start_app()
