import tkinter as tk
from tkinter import messagebox, filedialog
from ttkbootstrap import ttk
import sqlite3
import csv
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # dossier temporaire utilisé par PyInstaller
    except Exception:
        base_path = os.path.abspath(".")  # mode normal (en développement)
    return os.path.join(base_path, relative_path)



class FournisseursModule(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill="both", expand=True)
        self.option_add("*Font", ("Segoe UI", 10))

        self.db = resource_path("store.db")
        self.rows_per_page = 10
        self.current_page = 1
        self.sort_column = "id"
        self.sort_reverse = False

        self.create_widgets()
        self.load_fournisseurs()

    def create_widgets(self):
        title = tk.Label(self, text="🚚 Gestion des Fournisseurs", font=("Helvetica", 18, "bold"),
                         bg="#1e1e1e", fg="white")
        title.pack(pady=(10, 0), fill="x")

        top = ttk.Frame(self)
        top.pack(fill="x", padx=20, pady=10)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.reset_and_reload())
        ttk.Entry(top, textvariable=self.search_var, width=30).pack(side="left", padx=(0, 10))

        ttk.Button(top, text="➕ Ajouter", command=self.add_fournisseur, bootstyle="success").pack(side="left", padx=5)
        ttk.Button(top, text="✏️ Modifier", command=self.edit_fournisseur, bootstyle="warning").pack(side="left", padx=5)
        ttk.Button(top, text="🗑️ Supprimer", command=self.delete_fournisseur, bootstyle="danger").pack(side="left", padx=5)
        ttk.Button(top, text="📤 Export CSV", command=self.export_csv, bootstyle="info").pack(side="left", padx=5)

        self.tree = ttk.Treeview(self, columns=("ID", "Nom", "Téléphone", "Adresse"),
                                 show="headings", height=15)
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        for col in self.tree["columns"]:
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_by(c))
            self.tree.column(col, anchor="center", width=150)

        self.tree.tag_configure("evenrow", background="#f5f5f5")
        self.tree.tag_configure("oddrow", background="#ffffff")

        nav = ttk.Frame(self)
        nav.pack(pady=5)
        self.prev_btn = ttk.Button(nav, text="⬅️ Précédent", command=self.prev_page)
        self.prev_btn.pack(side="left", padx=10)
        self.page_lbl = ttk.Label(nav, text="Page 1")
        self.page_lbl.pack(side="left")
        self.next_btn = ttk.Button(nav, text="Suivant ➡️", command=self.next_page)
        self.next_btn.pack(side="left", padx=10)

    def connect_db(self):
        return sqlite3.connect(self.db)

    def reset_and_reload(self):
        self.current_page = 1
        self.load_fournisseurs()

    def load_fournisseurs(self):
        self.tree.delete(*self.tree.get_children())
        conn = self.connect_db()
        cur = conn.cursor()
        search = self.search_var.get()

        query = "SELECT * FROM fournisseurs"
        params = []
        if search:
            query += " WHERE nom LIKE ? OR telephone LIKE ?"
            params = [f"%{search}%", f"%{search}%"]

        query += f" ORDER BY {self.sort_column} {'DESC' if self.sort_reverse else 'ASC'}"
        cur.execute(query, params)
        all_rows = cur.fetchall()
        conn.close()

        self.total_pages = max(1, (len(all_rows) + self.rows_per_page - 1) // self.rows_per_page)
        start = (self.current_page - 1) * self.rows_per_page
        end = start + self.rows_per_page
        page_rows = all_rows[start:end]

        for i, row in enumerate(page_rows):
            tag = "evenrow" if i % 2 == 0 else "oddrow"
            self.tree.insert("", "end", values=row, tags=(tag,))

        self.page_lbl.config(text=f"Page {self.current_page}/{self.total_pages}")
        self.prev_btn["state"] = "normal" if self.current_page > 1 else "disabled"
        self.next_btn["state"] = "normal" if self.current_page < self.total_pages else "disabled"

    def sort_by(self, col):
        self.sort_reverse = (self.sort_column == col.lower() and not self.sort_reverse)
        self.sort_column = col.lower()
        self.load_fournisseurs()

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.load_fournisseurs()

    def next_page(self):
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.load_fournisseurs()

    def export_csv(self):
        file = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not file:
            return
        conn = self.connect_db()
        cur = conn.cursor()
        search = self.search_var.get()
        if search:
            cur.execute("SELECT * FROM fournisseurs WHERE nom LIKE ? OR telephone LIKE ?",
                        (f"%{search}%", f"%{search}%"))
        else:
            cur.execute("SELECT * FROM fournisseurs")
        rows = cur.fetchall()
        conn.close()

        with open(file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Nom", "Téléphone", "Adresse"])
            writer.writerows(rows)

        messagebox.showinfo("Export", "Export CSV réussi ✅")

    def add_fournisseur(self):
        def save():
            nom, tel, adr = nom_var.get(), tel_var.get(), adr_var.get()
            if not nom:
                messagebox.showerror("Erreur", "Le nom est requis.")
                return
            conn = self.connect_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO fournisseurs (nom, telephone, adresse) VALUES (?, ?, ?)", (nom, tel, adr))
            conn.commit()
            conn.close()
            win.destroy()
            self.load_fournisseurs()

        win = tk.Toplevel(self)
        win.title("Ajouter Fournisseur")
        nom_var, tel_var, adr_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
        for label, var in [("Nom :", nom_var), ("Téléphone :", tel_var), ("Adresse :", adr_var)]:
            ttk.Label(win, text=label).pack(pady=5)
            ttk.Entry(win, textvariable=var).pack(pady=5)
        ttk.Button(win, text="💾 Enregistrer", command=save, bootstyle="success").pack(pady=10)

    def edit_fournisseur(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Alerte", "Sélectionnez un fournisseur.")
            return

        old = self.tree.item(selected[0], "values")
        fid = old[0]

        def update():
            nom, tel, adr = nom_var.get(), tel_var.get(), adr_var.get()
            if not nom:
                messagebox.showerror("Erreur", "Le nom est requis.")
                return
            conn = self.connect_db()
            cur = conn.cursor()
            cur.execute("UPDATE fournisseurs SET nom=?, telephone=?, adresse=? WHERE id=?",
                        (nom, tel, adr, fid))
            conn.commit()
            conn.close()
            win.destroy()
            self.load_fournisseurs()

        win = tk.Toplevel(self)
        win.title("Modifier Fournisseur")
        nom_var = tk.StringVar(value=old[1])
        tel_var = tk.StringVar(value=old[2])
        adr_var = tk.StringVar(value=old[3])
        for label, var in [("Nom :", nom_var), ("Téléphone :", tel_var), ("Adresse :", adr_var)]:
            ttk.Label(win, text=label).pack(pady=5)
            ttk.Entry(win, textvariable=var).pack(pady=5)
        ttk.Button(win, text="✏️ Modifier", command=update, bootstyle="warning").pack(pady=10)

    def delete_fournisseur(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Alerte", "Sélectionnez un fournisseur.")
            return
        confirm = messagebox.askyesno("Confirmation", "Supprimer ce fournisseur ?")
        if confirm:
            fid = self.tree.item(selected[0], "values")[0]
            conn = self.connect_db()
            cur = conn.cursor()
            cur.execute("DELETE FROM fournisseurs WHERE id=?", (fid,))
            conn.commit()
            conn.close()
            
            self.load_fournisseurs()
