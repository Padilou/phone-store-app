import sqlite3

# Connexion à la base de données
conn = sqlite3.connect("store.db")
cur = conn.cursor()

# ✅ Création des tables
cur.execute("""
CREATE TABLE IF NOT EXISTS utilisateurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin', 'vendeur'))
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS fournisseurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    telephone TEXT,
    adresse TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    telephone TEXT,
    adresse TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS produits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    prix_achat REAL,
    prix_vente REAL,
    categorie TEXT,
    stock INTEGER,
    code_barres TEXT,
    fournisseur_id INTEGER,
    FOREIGN KEY(fournisseur_id) REFERENCES fournisseurs(id)
)
""")
cur.execute("""
CREATE TABLE IF NOT EXISTS codes_barres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produit_id INTEGER,
    code TEXT UNIQUE,
    FOREIGN KEY (produit_id) REFERENCES produits(id)
);
""")
cur.execute("PRAGMA table_info(ventes)")
columns = [col[1] for col in cur.fetchall()]
if "qr_code" not in columns:
    cur.execute("ALTER TABLE ventes ADD COLUMN qr_code TEXT")
    print("✅ Colonne qr_code ajoutée à la table ventes.")
else:
    print("ℹ️ La colonne qr_code existe déjà.")


# Ajouter la colonne description si elle n'existe pas déjà
try:
    cur.execute("ALTER TABLE produits ADD COLUMN description TEXT")
    print("✅ Colonne 'description' ajoutée à la table 'produits'.")
except sqlite3.OperationalError:
    print("ℹ️ La colonne 'description' existe déjà.")


cur.execute("""
CREATE TABLE IF NOT EXISTS ventes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id qr_code TEXT,
    produit_id INTEGER,
    client_id INTEGER,
    quantite INTEGER,
    total REAL,
    date TEXT,
    paiement TEXT DEFAULT 'Espèces',
    FOREIGN KEY(produit_id) REFERENCES produits(id),
    FOREIGN KEY(client_id) REFERENCES clients(id)
)
""")


cur.execute("""
    CREATE TABLE IF NOT EXISTS reparations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nom_client TEXT NOT NULL,
        telephone TEXT,
        appareil TEXT,
        probleme TEXT NOT NULL,
        statut TEXT DEFAULT 'En attente',
        prix_total REAL,
        montant_paye REAL DEFAULT 0,
        reste REAL,
        paiement_statut TEXT DEFAULT 'Non payé',
        date TEXT NOT NULL,
        qr_code TEXT
    )
""")
# ✅ Table des retours (avoirs)
cur.execute("""
CREATE TABLE IF NOT EXISTS retours (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vente_id INTEGER,
    produit_id INTEGER,
    quantite INTEGER,
    note TEXT,
    date TEXT,
    FOREIGN KEY(vente_id) REFERENCES ventes(id),
    FOREIGN KEY(produit_id) REFERENCES produits(id)
)
""")



# ✅ Données initiales (avec INSERT OR IGNORE pour éviter les doublons)
# Utilisateurs
cur.execute("INSERT OR IGNORE INTO utilisateurs (username, password, role) VALUES (?, ?, ?)", ("admin", "admin123", "admin"))
cur.execute("INSERT OR IGNORE INTO utilisateurs (username, password, role) VALUES (?, ?, ?)", ("vendeur1", "vendeur123", "vendeur"))

# Fournisseurs
fournisseurs = [
    ("Samsung Algérie", "0550 123 456", "Alger"),
    ("TechMobile", "0770 222 333", "Oran"),
    ("SmartTech", "0661 987 654", "Constantine")
]
cur.executemany("INSERT OR IGNORE INTO fournisseurs (nom, telephone, adresse) VALUES (?, ?, ?)", fournisseurs)

# Clients
clients = [
    ("Ali B.", "0550 555 555", "Alger Centre"),
    ("Fatima Z.", "0771 444 333", "Bab Ezzouar"),
    ("Yacine M.", "0666 777 888", "Blida")
]
cur.executemany("INSERT OR IGNORE INTO clients (nom, telephone, adresse) VALUES (?, ?, ?)", clients)

# Produits
produits = [
    ("Samsung A14", 22000, 27900, "Smartphone", 20, "A14-001", 1),
    ("iPhone 11", 68000, 79900, "Smartphone", 10, "IP11-128", 2),
    ("Chargeur USB-C", 400, 900, "Accessoire", 100, "CHG-01", 3),
    ("Écouteurs Bluetooth", 1800, 2500, "Accessoire", 50, "BT-001", 1)
]
cur.executemany("""
    INSERT OR IGNORE INTO produits (nom, prix_achat, prix_vente, categorie, stock, code_barres, fournisseur_id)
    VALUES (?, ?, ?, ?, ?, ?, ?)
""", produits)

# ✅ Terminer
conn.commit()
conn.close()

print("✅ Base de données initialisée avec succès.")
