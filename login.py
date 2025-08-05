import tkinter as tk
from tkinter import messagebox
from ttkbootstrap import ttk
import sqlite3
from main import launch_app

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Connexion")
        self.root.geometry("300x200")
        self.root.option_add("*Font", ("Segoe UI", 10))

        ttk.Label(self.root, text="Nom d'utilisateur :").pack(pady=5)
        self.username = tk.StringVar()
        ttk.Entry(self.root, textvariable=self.username).pack(pady=5)

        ttk.Label(self.root, text="Mot de passe :").pack(pady=5)
        self.password = tk.StringVar()
        ttk.Entry(self.root, textvariable=self.password, show="*").pack(pady=5)

        ttk.Button(self.root, text="Se connecter", command=self.login, bootstyle="success").pack(pady=10)

    def login(self):
        user = self.username.get()
        pwd = self.password.get()

        conn = sqlite3.connect("store.db")
        cur = conn.cursor()
        cur.execute("SELECT role FROM utilisateurs WHERE username=? AND password=?", (user, pwd))
        result = cur.fetchone()
        conn.close()

        if result:
            role = result[0]
            # Cacher la fenêtre de login au lieu de la détruire
            self.root.withdraw()
            launch_app(role, user)
        else:
            messagebox.showerror("Erreur", "Identifiants incorrects")


if __name__ == "__main__":
    root = tk.Tk()
    app = LoginWindow(root)
    root.mainloop()
