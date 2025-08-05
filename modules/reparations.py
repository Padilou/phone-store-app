import tkinter as tk
from tkinter import messagebox, filedialog
from ttkbootstrap import ttk
import sqlite3
import csv
from datetime import datetime
import qrcode
import base64
import io
from PIL import Image, ImageTk
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # dossier temporaire utilisé par PyInstaller
    except Exception:
        base_path = os.path.abspath(".")  # mode normal (en développement)
    return os.path.join(base_path, relative_path)


class ReparationsModule(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill="both", expand=True)
        self.option_add("*Font", ("Segoe UI", 10))

        self.create_widgets()
        self.load_data()

    def connect_db(self):
        return sqlite3.connect("store.db")

    def create_widgets(self):
        tk.Label(self, text="🛠️ Gestion des Réparations", font=("Helvetica", 18, "bold"), bg="#1e1e1e", fg="white").pack(pady=(10, 0))

        top = ttk.Frame(self)
        top.pack(fill="x", padx=20, pady=10)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.load_data())
        ttk.Entry(top, textvariable=self.search_var, width=30).pack(side="left", padx=(0, 10))

        ttk.Button(top, text="➕ Ajouter", command=self.add_reparation, bootstyle="success").pack(side="left", padx=5)
        ttk.Button(top, text="🖨️ Imprimer Ticket", command=self.print_ticket, bootstyle="info").pack(side="left", padx=5)
        ttk.Button(top, text="🗑️ Supprimer", command=self.delete_reparation, bootstyle="danger").pack(side="left", padx=5)

        columns = ("ID", "Client", "Appareil", "Problème", "Prix Total", "Payé", "Reste", "Paiement", "Statut", "Date")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=120)

    def load_data(self):
        self.tree.delete(*self.tree.get_children())
        conn = self.connect_db()
        cur = conn.cursor()
        keyword = self.search_var.get()
        query = """
            SELECT id, client, appareil, probleme, prix_total, montant_paye, reste, paiement_statut, statut, date
            FROM reparations
            WHERE client LIKE ? OR appareil LIKE ? OR statut LIKE ? OR date LIKE ?
            ORDER BY date DESC
        """
        like = f"%{keyword}%"
        cur.execute(query, (like, like, like, like))
        for row in cur.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def add_reparation(self):
        win = tk.Toplevel(self)
        win.title("Nouvelle Réparation")
        win.geometry("400x600")

        client = tk.StringVar()
        appareil = tk.StringVar()
        probleme = tk.StringVar()
        prix_total = tk.DoubleVar()
        montant_paye = tk.DoubleVar()
        reste = tk.DoubleVar(value=0.0)
        paiement_statut = tk.StringVar(value="Non payé")
        statut = tk.StringVar(value="En attente")

        def update_reste(*args):
            reste.set(prix_total.get() - montant_paye.get())

        prix_total.trace_add("write", update_reste)
        montant_paye.trace_add("write", update_reste)

        champs = [
            ("Nom du client :", client),
            ("Appareil :", appareil),
            ("Problème :", probleme),
            ("Prix total (DA) :", prix_total),
            ("Montant payé (DA) :", montant_paye),
        ]

        for label, var in champs:
            ttk.Label(win, text=label).pack(pady=5)
            ttk.Entry(win, textvariable=var).pack(pady=5)

        ttk.Label(win, text="Reste à payer :").pack(pady=5)
        ttk.Entry(win, textvariable=reste, state="readonly").pack(pady=5)

        ttk.Label(win, text="Statut paiement :").pack(pady=5)
        ttk.Combobox(win, textvariable=paiement_statut, values=["Payé", "Non payé"], state="readonly").pack(pady=5)

        ttk.Label(win, text="Statut réparation :").pack(pady=5)
        ttk.Combobox(win, textvariable=statut, values=["En attente", "En cours", "Terminé"], state="readonly").pack(pady=5)

        def save():
            if not client.get() or not appareil.get() or not probleme.get():
                messagebox.showerror("Erreur", "Tous les champs sont requis.")
                return

            date_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            data = f"{client.get()}|{appareil.get()}|{probleme.get()}|{prix_total.get()}|{montant_paye.get()}|{reste.get()}|{paiement_statut.get()}|{statut.get()}|{date_now}"
            qr = qrcode.make(data)
            buffer = io.BytesIO()
            qr.save(buffer, format="PNG")
            qr_code_b64 = base64.b64encode(buffer.getvalue()).decode()

            conn = self.connect_db()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO reparations (client, appareil, probleme, prix_total, montant_paye, reste, paiement_statut, statut, date, qr_code)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                client.get(), appareil.get(), probleme.get(),
                prix_total.get(), montant_paye.get(), reste.get(),
                paiement_statut.get(), statut.get(), date_now, qr_code_b64
            ))
            conn.commit()
            conn.close()
            win.destroy()
            self.load_data()

        ttk.Button(win, text="💾 Enregistrer", command=save, bootstyle="success").pack(pady=20)

    def print_ticket(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Alerte", "Sélectionnez une réparation.")
            return
        rep_id = self.tree.item(selected[0])["values"][0]

        conn = self.connect_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM reparations WHERE id=?", (rep_id,))
        rep = cur.fetchone()
        conn.close()

        if not rep:
            return

        qr_code_b64 = rep[-1]
        img_data = base64.b64decode(qr_code_b64)
        img = Image.open(io.BytesIO(img_data))
        img_path = f"ticket_reparation_{rep_id}.png"
        img.save(img_path)

        with open(f"ticket_reparation_{rep_id}.txt", "w", encoding="utf-8") as f:
            f.write("🛠️ Ticket de Réparation\n")
            f.write(f"Client : {rep[1]}\nAppareil : {rep[2]}\nProblème : {rep[3]}\n")
            f.write(f"Prix total : {rep[4]} DA\nPayé : {rep[5]} DA\nReste : {rep[6]} DA\n")
            f.write(f"Paiement : {rep[7]}\nStatut : {rep[8]}\nDate : {rep[9]}\n")

        messagebox.showinfo("Ticket", f"Ticket généré : ticket_reparation_{rep_id}.txt\nQR code image : {img_path}")

    def delete_reparation(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Alerte", "Sélectionnez une réparation.")
            return
        confirm = messagebox.askyesno("Confirmer", "Supprimer cette réparation ?")
        if confirm:
            rid = self.tree.item(selected[0], "values")[0]
            conn = self.connect_db()
            cur = conn.cursor()
            cur.execute("DELETE FROM reparations WHERE id=?", (rid,))
            conn.commit()
            conn.close()
            self.load_data()

