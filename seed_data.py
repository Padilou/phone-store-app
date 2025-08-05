import sqlite3

conn = sqlite3.connect("store.db")
cur = conn.cursor()

# Ajouter un fournisseur de test
cur.execute("INSERT INTO fournisseurs (nom, telephone, adresse) VALUES (?, ?, ?)", ("Samsung", "0555123456", "Alger"))
fournisseur_id = cur.lastrowid

# Ajouter des produits
produits = [
    ("Samsung Galaxy A15", 15000, 22000, "Smartphone", 10, "A150001", fournisseur_id),
    ("Xiaomi Redmi Note 13", 17000, 25000, "Smartphone", 15, "RN13X001", fournisseur_id),
    ("iPhone 12", 70000, 95000, "Smartphone", 5, "IP12X123", fournisseur_id),
]
cur.executemany("""
    INSERT INTO produits (nom, prix_achat, prix_vente, categorie, stock, code_barres, fournisseur_id)
    VALUES (?, ?, ?, ?, ?, ?, ?)
""", produits)

# Ajouter un client
cur.execute("INSERT INTO clients (nom, telephone, adresse) VALUES (?, ?, ?)", ("Ali Benz", "0777888999", "Blida"))

conn.commit()
conn.close()

print("📦 Données insérées avec succès !")
