import tkinter as tk
from ttkbootstrap import ttk
import sqlite3

class StatistiquesModule(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill="both", expand=True)
        self.option_add("*Font", ("Segoe UI", 10))

        self.create_widgets()
        self.load_stats()

    def connect_db(self):
        return sqlite3.connect("store.db")

    def create_widgets(self):
        title = tk.Label(self, text="📈 Statistiques", font=("Helvetica", 20, "bold"), bg="#1e1e1e", fg="white")
        title.pack(pady=10, fill="x")

        stats_frame = ttk.Frame(self)
        stats_frame.pack(pady=10)

        self.total_ventes_var = tk.StringVar()
        self.total_revenue_var = tk.StringVar()
        self.top_produit_var = tk.StringVar()

        ttk.Label(stats_frame, text="🧾 Total Ventes :").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        ttk.Label(stats_frame, textvariable=self.total_ventes_var).grid(row=0, column=1, sticky="w")

        ttk.Label(stats_frame, text="💰 Chiffre d'Affaires :").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        ttk.Label(stats_frame, textvariable=self.total_revenue_var).grid(row=1, column=1, sticky="w")

        ttk.Label(stats_frame, text="🔥 Produit le + vendu :").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        ttk.Label(stats_frame, textvariable=self.top_produit_var).grid(row=2, column=1, sticky="w")

        # 🕓 Historique des 5 dernières ventes
        ttk.Label(self, text="🕓 5 Dernières Ventes :", font=("Segoe UI", 12, "bold")).pack(pady=(20, 5))
        self.recent_tree = ttk.Treeview(self, columns=("Produit", "Client", "Quantité", "Total", "Date"), show="headings", height=5)
        self.recent_tree.pack(padx=20, pady=5, fill="x")

        for col in self.recent_tree["columns"]:
            self.recent_tree.heading(col, text=col)
            self.recent_tree.column(col, anchor="center")

    def load_stats(self):
        conn = self.connect_db()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM ventes")
        total_ventes = cur.fetchone()[0] or 0
        self.total_ventes_var.set(str(total_ventes))

        cur.execute("SELECT SUM(total) FROM ventes")
        revenue = cur.fetchone()[0] or 0.0
        self.total_revenue_var.set(f"{revenue:.2f} DA")

        cur.execute("""
            SELECT p.nom, SUM(v.quantite) as total_vendu
            FROM ventes v
            JOIN produits p ON v.produit_id = p.id
            GROUP BY v.produit_id
            ORDER BY total_vendu DESC
            LIMIT 1
        """)
        result = cur.fetchone()
        self.top_produit_var.set(result[0] if result else "Aucun")

        self.recent_tree.delete(*self.recent_tree.get_children())
        cur.execute("""
            SELECT p.nom, c.nom, v.quantite, v.total, v.date
            FROM ventes v
            LEFT JOIN produits p ON v.produit_id = p.id
            LEFT JOIN clients c ON v.client_id = c.id
            ORDER BY v.date DESC
            LIMIT 5
        """)
        for row in cur.fetchall():
            self.recent_tree.insert("", "end", values=row)

        conn.close()
