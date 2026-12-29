"""Toutes les requêtes SQL sont dans ce fichier."""
import sqlite3

from models.client import Client
from models.compte import Compte
from models.operation import Operation

connexion = None


def connecter(fichier):
    """Ouvre la base de données et crée les tables."""
    global connexion
    connexion = sqlite3.connect(fichier)
    connexion.executescript("""
        CREATE TABLE IF NOT EXISTS client (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT, prenom TEXT, cin TEXT, telephone TEXT);
        CREATE TABLE IF NOT EXISTS compte (
            numero INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT, solde INTEGER, id_client INTEGER);
        CREATE TABLE IF NOT EXISTS operation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT, montant INTEGER, date TEXT, numero_compte INTEGER);
    """)


def executer(requete, valeurs=()):
    """Exécute une requête qui modifie la base."""
    with connexion:
        curseur = connexion.execute(requete, valeurs)
    return curseur.lastrowid


# ----- Clients -----

def ajouter_client(nom, prenom, cin, telephone):
    return executer(
        "INSERT INTO client (nom, prenom, cin, telephone) VALUES (?, ?, ?, ?)",
        (nom, prenom, cin, telephone))


def modifier_client(id, nom, prenom, cin, telephone):
    executer(
        "UPDATE client SET nom=?, prenom=?, cin=?, telephone=? WHERE id=?",
        (nom, prenom, cin, telephone, id))


def supprimer_client(id):
    """Supprime le client, ses comptes et leurs opérations."""
    executer("DELETE FROM operation WHERE numero_compte IN "
             "(SELECT numero FROM compte WHERE id_client=?)", (id,))
    executer("DELETE FROM compte WHERE id_client=?", (id,))
    executer("DELETE FROM client WHERE id=?", (id,))


def lister_clients():
    lignes = connexion.execute("SELECT * FROM client ORDER BY nom")
    return [Client(*ligne) for ligne in lignes]


# ----- Comptes -----

def ajouter_compte(type, solde, id_client):
    return executer(
        "INSERT INTO compte (type, solde, id_client) VALUES (?, ?, ?)",
        (type, solde, id_client))


def lister_comptes():
    lignes = connexion.execute("SELECT * FROM compte")
    return [Compte(*ligne) for ligne in lignes]


def modifier_solde(numero, solde):
    """Pas de commit ici : il est fait par la fonction appelante."""
    connexion.execute("UPDATE compte SET solde=? WHERE numero=?",
                      (solde, numero))


# ----- Opérations -----

def ajouter_operation(type, montant, date, numero_compte):
    """Pas de commit ici : il est fait par la fonction appelante."""
    connexion.execute(
        "INSERT INTO operation (type, montant, date, numero_compte) "
        "VALUES (?, ?, ?, ?)", (type, montant, date, numero_compte))


def lister_operations(numero_compte):
    lignes = connexion.execute(
        "SELECT * FROM operation WHERE numero_compte=?", (numero_compte,))
    return [Operation(*ligne) for ligne in lignes]
