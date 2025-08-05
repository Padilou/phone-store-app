import tkinter as tk
from tkinter import messagebox
from ttkbootstrap import ttk
import sqlite3
from datetime import datetime, timedelta
from fpdf import FPDF
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # dossier temporaire utilisé par PyInstaller
    except Exception:
        base_path = os.path.abspath(".")  # mode normal (en développement)
    return os.path.join(base_path, relative_path)



class VentesModule(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.db = resource_path("store.db")
        self.pack(fill="both", expand=True)
        self.option_add("*Font", ("Segoe UI", 10))
        self.create_widgets()
        self.load_produits()
        self.load_clients()
        self.update_historique()

    def create_widgets(self):
        ttk.Label(self, text="🧾 Module de Ventes", font=("Helvetica", 16, "bold")).pack(pady=10)

        notebook = ttk.Notebook(self)
        self.scan_tab = ttk.Frame(notebook)
        self.manual_tab = ttk.Frame(notebook)
        notebook.add(self.scan_tab, text="🧪 Vente par scan")
        notebook.add(self.manual_tab, text="📝 Vente manuelle")
        notebook.pack(expand=True, fill="both")

        self.create_scan_ui()
        self.create_manual_ui()

        self.historique_text = tk.Text(self, height=8, font=("Consolas", 10))
        self.historique_text.pack(fill="x", padx=20, pady=(5, 0))

        ttk.Button(self, text="📅 Ventes des 60 derniers jours", command=self.afficher_ventes_60j).pack(pady=5)

    def create_scan_ui(self):
        frame = self.scan_tab
        ttk.Label(frame, text="Scanner un code-barres").pack(pady=5)
        self.scan_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.scan_var, width=40).pack()
        self.scan_var.trace_add("write", lambda *a: self.on_scan())

        self.scan_infos = ttk.Label(frame, text="", foreground="blue")
        self.scan_infos.pack(pady=10)

        self.scan_client = ttk.Combobox(frame, state="readonly")
        self.scan_client.pack()
        self.scan_client.set("Sélectionner un client (facultatif)")

        self.reduction_scan = tk.DoubleVar(value=0)
        ttk.Label(frame, text="Réduction (%)").pack()
        ttk.Combobox(frame, textvariable=self.reduction_scan, values=[0, 5, 10], state="readonly").pack()

        ttk.Button(frame, text="✅ Valider la vente", command=self.valider_vente_scan).pack(pady=10)

    def create_manual_ui(self):
        frame = self.manual_tab
        ttk.Label(frame, text="Produit :").pack()
        self.manual_produit = ttk.Combobox(frame, state="readonly")
        self.manual_produit.pack()

        ttk.Label(frame, text="Quantité :").pack()
        self.manual_qte = tk.IntVar(value=1)
        self.qte_entry = ttk.Entry(frame, textvariable=self.manual_qte)
        self.qte_entry.pack()

        ttk.Label(frame, text="Prix unitaire :").pack()
        self.label_prix = ttk.Label(frame, text="0.00 DA")
        self.label_prix.pack()

        ttk.Label(frame, text="Réduction (%)").pack()
        self.reduction_manual = tk.DoubleVar(value=0)
        ttk.Combobox(frame, textvariable=self.reduction_manual, values=[0,1 ,2 ,3 ,4 ,6 , 5, 10], state="readonly").pack()

        self.manual_client = ttk.Combobox(frame, state="readonly")
        self.manual_client.pack()
        self.manual_client.set("Sélectionner un client (facultatif)")

        ttk.Button(frame, text="✅ Valider la vente", command=self.valider_vente_manuel).pack(pady=10)

        self.manual_produit.bind("<<ComboboxSelected>>", lambda e: self.update_prix_unitaire())
        self.qte_entry.bind("<KeyRelease>", lambda e: self.update_prix_unitaire())

    def connect_db(self):
        return sqlite3.connect(self.db)

    def load_produits(self):
        conn = self.connect_db()
        c = conn.cursor()
        c.execute("SELECT id, nom, prix_vente, stock FROM produits")
        self.produits = c.fetchall()
        self.manual_produit["values"] = [f"{p[1]} (Stock: {p[3]})" for p in self.produits]
        conn.close()

    def load_clients(self):
        conn = self.connect_db()
        c = conn.cursor()
        c.execute("SELECT id, nom FROM clients")
        clients = c.fetchall()
        noms = ["Sélectionner un client (facultatif)"] + [f"{c[1]} (ID {c[0]})" for c in clients]
        self.scan_client["values"] = noms
        self.manual_client["values"] = noms
        conn.close()

    def on_scan(self):
        code = self.scan_var.get()
        if len(code) < 5:
            return
        conn = self.connect_db()
        c = conn.cursor()
        c.execute("""
            SELECT p.nom, p.prix_vente, p.id, p.stock FROM produits p WHERE code_barres = ?
        """, (code,))
        row = c.fetchone()
        conn.close()
        if not row:
            self.scan_infos.config(text="Produit non trouvé", foreground="red")
        elif row[3] <= 0:
            self.scan_infos.config(text="Stock insuffisant ❌", foreground="red")
        else:
            self.scanned_product = {"id": row[2], "nom": row[0], "prix": row[1]}
            self.scan_infos.config(
                text=f"{row[0]} - {row[1]} DA (1 unité)", foreground="green"
            )

    def valider_vente_scan(self):
        if not hasattr(self, "scanned_product"):
            messagebox.showerror("Erreur", "Aucun produit scanné.")
            return
        prod = self.scanned_product
        client_id = self.get_selected_client(self.scan_client)
        qte = 1
        red = self.reduction_scan.get()
        prix_unitaire = prod["prix"]
        total = prix_unitaire * qte * (1 - red / 100)

        if not self.verifier_stock(prod["id"], qte):
            return

        self.enregistrer_vente(prod["id"], client_id, qte, total)
        self.maj_stock(prod["id"], qte)
        self.scan_infos.config(text="")
        self.scan_var.set("")
        self.generate_ticket(prod["nom"], qte, prix_unitaire, red, total)
        self.update_historique()
        self.load_produits()

    def valider_vente_manuel(self):
        idx = self.manual_produit.current()
        if idx == -1:
            messagebox.showerror("Erreur", "Choisissez un produit.")
            return
        prod = self.produits[idx]
        qte = self.manual_qte.get()
        if qte <= 0:
            messagebox.showerror("Erreur", "Quantité invalide.")
            return
        prix_unit = prod[2]
        red = self.reduction_manual.get()
        total = prix_unit * qte * (1 - red / 100)

        if not self.verifier_stock(prod[0], qte):
            return

        client_id = self.get_selected_client(self.manual_client)
        self.enregistrer_vente(prod[0], client_id, qte, total)
        self.maj_stock(prod[0], qte)
        self.generate_ticket(prod[1], qte, prix_unit, red, total)
        self.update_historique()
        self.load_produits()
        self.manual_qte.set(1)
        self.update_prix_unitaire()

    def get_selected_client(self, combobox):
        val = combobox.get()
        if "ID" in val:
            return int(val.split("ID")[-1].strip(") "))
        return None

    def verifier_stock(self, produit_id, qte):
        conn = self.connect_db()
        c = conn.cursor()
        c.execute("SELECT stock FROM produits WHERE id = ?", (produit_id,))
        stock = c.fetchone()[0]
        conn.close()
        if qte > stock:
            messagebox.showerror("Erreur", "Stock insuffisant.")
            return False
        return True

    def maj_stock(self, produit_id, qte):
        conn = self.connect_db()
        c = conn.cursor()
        c.execute("UPDATE produits SET stock = stock - ? WHERE id = ?", (qte, produit_id))
        conn.commit()
        conn.close()

    def enregistrer_vente(self, produit_id, client_id, qte, total):
        conn = self.connect_db()
        c = conn.cursor()
        c.execute("""
            INSERT INTO ventes (produit_id, client_id, quantite, total, date)
            VALUES (?, ?, ?, ?, ?)
        """, (produit_id, client_id, qte, total, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()

    def update_historique(self):
        conn = self.connect_db()
        c = conn.cursor()
        c.execute("""
            SELECT v.date, p.nom, v.quantite, v.total FROM ventes v
            JOIN produits p ON v.produit_id = p.id
            ORDER BY v.date DESC LIMIT 5
        """)
        rows = c.fetchall()
        conn.close()
        self.historique_text.delete("1.0", tk.END)
        self.historique_text.insert("end", "🧾 Historique des 5 dernières ventes :\n\n")
        for r in rows:
            self.historique_text.insert("end", f"{r[0]} - {r[1]} x{r[2]} = {r[3]:,.2f} DA\n")

    def afficher_ventes_60j(self):
        conn = self.connect_db()
        c = conn.cursor()
        date_limite = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")
        c.execute("""
            SELECT v.date, p.nom, v.quantite, v.total FROM ventes v
            JOIN produits p ON v.produit_id = p.id
            WHERE date >= ? ORDER BY v.date DESC
        """, (date_limite,))
        rows = c.fetchall()
        conn.close()
        self.historique_text.delete("1.0", tk.END)
        self.historique_text.insert("end", f"📅 Ventes des 60 derniers jours :\n\n")
        for r in rows:
            self.historique_text.insert("end", f"{r[0]} - {r[1]} x{r[2]} = {r[3]:,.2f} DA\n")

    def generate_ticket(self, nom, qte, prix, red, total):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, "Ticket de Vente", ln=1, align="C")
        pdf.cell(200, 10, f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=1, align="C")
        pdf.ln(10)
        pdf.cell(200, 10, f"Produit : {nom}", ln=1)
        pdf.cell(200, 10, f"Quantité : {qte}", ln=1)
        pdf.cell(200, 10, f"Prix unitaire : {prix} DA", ln=1)
        pdf.cell(200, 10, f"Réduction : {red}%", ln=1)
        pdf.cell(200, 10, f"Total : {total:,.2f} DA", ln=1)
        path = f"ticket_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf.output(path)
        messagebox.showinfo("Ticket", f"Vente enregistrée.\nTicket généré : {path}")

    def update_prix_unitaire(self):
        idx = self.manual_produit.current()
        if idx == -1:
            self.label_prix.config(text="0.00 DA")
            return
        prix = self.produits[idx][2]
        qte = self.manual_qte.get()
        self.label_prix.config(text=f"{prix} DA x {qte} = {prix*qte:,.2f} DA")
