import tkinter as tk
from tkinter import messagebox, filedialog
from ttkbootstrap import ttk
import sqlite3
import cv2
from pyzbar.pyzbar import decode
from datetime import datetime
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # dossier temporaire utilisé par PyInstaller
    except Exception:
        base_path = os.path.abspath(".")  # mode normal (en développement)
    return os.path.join(base_path, relative_path)



class RetoursModule(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill="both", expand=True)
        self.db = resource_path("store.db")
        self.create_widgets()

    def create_widgets(self):
        title = tk.Label(self, text="↩️ Gestion des Retours", font=("Helvetica", 18, "bold"),
                         bg="#1e1e1e", fg="white")
        title.pack(fill="x", pady=(10, 5))

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=20, pady=10)

        self.qr_tab = ttk.Frame(tabs)
        self.manual_tab = ttk.Frame(tabs)
        tabs.add(self.qr_tab, text="📷 Retour via QR Code")
        tabs.add(self.manual_tab, text="✍️ Retour manuel")

        self.build_qr_tab()
        self.build_manual_tab()

    def connect_db(self):
        return sqlite3.connect(self.db)

    # ----------- MÉTHODE 1 : PAR QR CODE -----------
    def build_qr_tab(self):
        ttk.Label(self.qr_tab, text="Scanner ou ouvrir une image contenant le QR Code").pack(pady=10)

        ttk.Button(self.qr_tab, text="📂 Ouvrir une image QR", command=self.scan_qr_from_file).pack()

        self.qr_result = tk.Text(self.qr_tab, height=6, state="disabled")
        self.qr_result.pack(fill="x", padx=20, pady=10)

        ttk.Button(self.qr_tab, text="✅ Valider le retour", bootstyle="success", command=self.valider_retour_qr).pack(pady=10)

        self.qr_data = None  # Stock temporaire

    def scan_qr_from_file(self):
        path = filedialog.askopenfilename(filetypes=[("Image", "*.png;*.jpg;*.jpeg")])
        if not path:
            return
        img = cv2.imread(path)
        codes = decode(img)
        if codes:
            qr_content = codes[0].data.decode("utf-8")
            self.qr_data = qr_content
            self.qr_result.configure(state="normal")
            self.qr_result.delete("1.0", tk.END)
            self.qr_result.insert(tk.END, f"QR détecté : {qr_content}")
            self.qr_result.configure(state="disabled")
        else:
            messagebox.showerror("Erreur", "Aucun QR code détecté.")

    def valider_retour_qr(self):
        if not self.qr_data:
            messagebox.showerror("Erreur", "Aucun QR code scanné.")
            return

        vente_id = self.qr_data
        conn = self.connect_db()
        cur = conn.cursor()

        cur.execute("SELECT produit_id, quantite FROM ventes WHERE id=?", (vente_id,))
        vente = cur.fetchone()
        if not vente:
            messagebox.showerror("Erreur", "Vente non trouvée.")
            return

        produit_id, quantite = vente
        cur.execute("INSERT INTO retours (vente_id, produit_id, quantite, note, date) VALUES (?, ?, ?, ?, ?)",
                    (vente_id, produit_id, quantite, "Retour via QR", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

        cur.execute("UPDATE produits SET stock = stock + ? WHERE id = ?", (quantite, produit_id))

        conn.commit()
        conn.close()

        messagebox.showinfo("Succès", "Retour validé avec succès ✅")
        self.qr_result.configure(state="normal")
        self.qr_result.delete("1.0", tk.END)
        self.qr_result.configure(state="disabled")
        self.qr_data = None

    # ----------- MÉTHODE 2 : MANUELLE -----------
    def build_manual_tab(self):
        frm = ttk.Frame(self.manual_tab)
        frm.pack(pady=10, padx=20)

        ttk.Label(frm, text="Produit ID :").grid(row=0, column=0, sticky="e")
        ttk.Label(frm, text="Quantité :").grid(row=1, column=0, sticky="e")
        ttk.Label(frm, text="Note (facultatif) :").grid(row=2, column=0, sticky="e")

        self.produit_id_var = tk.IntVar()
        self.quantite_var = tk.IntVar()
        self.note_var = tk.StringVar()

        ttk.Entry(frm, textvariable=self.produit_id_var).grid(row=0, column=1, padx=5, pady=5)
        ttk.Entry(frm, textvariable=self.quantite_var).grid(row=1, column=1, padx=5, pady=5)
        ttk.Entry(frm, textvariable=self.note_var).grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(frm, text="✅ Valider Retour Manuel", bootstyle="success", command=self.valider_retour_manuel)\
            .grid(row=3, column=0, columnspan=2, pady=10)

    def valider_retour_manuel(self):
        pid = self.produit_id_var.get()
        qte = self.quantite_var.get()
        note = self.note_var.get()

        if not pid or not qte:
            messagebox.showerror("Erreur", "Produit ID et quantité sont obligatoires.")
            return

        conn = self.connect_db()
        cur = conn.cursor()

        cur.execute("INSERT INTO retours (vente_id, produit_id, quantite, note, date) VALUES (?, ?, ?, ?, ?)",
                    (None, pid, qte, note, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        cur.execute("UPDATE produit s SET stock = stock + ? WHERE id = ?", (qte, pid))

        conn.commit()
        conn.close()

        messagebox.showinfo("Succès", "Retour manuel enregistré avec succès ✅")
        self.produit_id_var.set(0)
        self.quantite_var.set(0)
        self.note_var.set("")

