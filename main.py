import tkinter as tk
import ttkbootstrap as tb
from ttkbootstrap import ttk
import subprocess
import sys

from modules.produits import ProduitsModule
from modules.dashboard import DashboardModule
from modules.fournisseurs import FournisseursModule
from modules.clients import ClientsModule
from modules.ventes import VentesModule
from modules.reparations import ReparationsModule
from modules.retours import RetoursModule
from modules.statistiques import StatistiquesModule

class App:
    def __init__(self, parent, role, username):
        self.root = tk.Toplevel(parent)
        self.root.title(f"📱 Gestion Magasin - Connecté : {username} ({role})")
        self.root.geometry("1000x600")
        self.style = tb.Style("flatly")

        self.role = role

        self.sidebar = tb.Frame(self.root, width=200, bootstyle="dark")
        self.sidebar.pack(side="left", fill="y")

        self.main_content = tb.Frame(self.root)
        self.main_content.pack(side="right", fill="both", expand=True)

        self.modules = {}

        if role == "admin":
            self.modules = {
                "🏠 Dashboard": self.show_dashboard,
                "📦 Produits": self.show_produits,
                "🚚 Fournisseurs": self.show_fournisseurs,
                "🧾 Ventes": self.show_ventes,
                "↩️ Retours": self.show_retours,
                "🔧 Réparations": self.show_reparations,
                "👥 Clients": self.show_clients,
                "📉 Statistiques": self.show_stats,
                "👤 Utilisateurs": self.show_users
            }
        elif role == "vendeur":
            self.modules = {
                "🏠 Dashboard": self.show_dashboard,
                "🧾 Ventes": self.show_ventes,
                "👥 Clients": self.show_clients
            }

        for name, command in self.modules.items():
            btn = tb.Button(self.sidebar, text=name, width=20, command=command, bootstyle="secondary-outline")
            btn.pack(pady=5, padx=10)

        ttk.Separator(self.sidebar).pack(fill="x", pady=10)
        logout_btn = tb.Button(self.sidebar, text="🔓 Déconnexion", width=20, bootstyle="danger", command=self.logout)
        logout_btn.pack(pady=10, padx=10, side="bottom")

        self.show_dashboard()

    def clear_main(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()
    
    def show_produits(self):
        self.clear_main()
        ProduitsModule(self.main_content)


    def show_dashboard(self):
        self.clear_main()
        DashboardModule(self.main_content, switch_module_callback=self.handle_switch)


    def show_fournisseurs(self):
        self.clear_main()
        FournisseursModule(self.main_content)

    def show_ventes(self):
        self.clear_main()
        VentesModule(self.main_content)

    def show_retours(self):
        self.clear_main()
        RetoursModule(self.main_content)
    
    def show_reparations(self):
        self.clear_main()
        ReparationsModule(self.main_content)

    def show_clients(self):
        self.clear_main()
        ClientsModule(self.main_content)

    def show_stats(self):
        self.clear_main()
        StatistiquesModule(self.main_content)

    def show_users(self):
        self.clear_main()
        ttk.Label(self.main_content, text="Gestion Utilisateurs 👤", font=("Helvetica", 18)).pack(pady=20)
    
    def handle_switch(self, name):
        mapping = {
            "Produits": self.show_produits,
            "Clients": self.show_clients,
            "Ventes": self.show_ventes,
            "Fournisseurs": self.show_fournisseurs,
            "Réparations": self.show_reparations
        }
        if name in mapping:
            mapping[name]()


    def logout(self):
        self.root.destroy()
        python = sys.executable
        subprocess.Popen([python, "login.py"])


# Fonction appelée depuis login.py
def launch_app(role, username):
    App(tk._default_root, role, username)
