"""
Módulo de conexão e inicialização do banco de dados SQLite.
"""
import sqlite3
import os
import bcrypt

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "estoque.db")


def get_connection() -> sqlite3.Connection:
    """Retorna uma conexão ao banco de dados SQLite com row_factory configurado."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Cria as tabelas e insere o usuário administrador padrão se não existir."""
    conn = get_connection()
    cursor = conn.cursor()

    # Tabela de usuários
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nome        TEXT    NOT NULL,
            login       TEXT    NOT NULL UNIQUE,
            senha_hash  TEXT    NOT NULL,
            perfil      TEXT    NOT NULL DEFAULT 'comum',
            ativo       INTEGER NOT NULL DEFAULT 1,
            criado_em   TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # Tabela de produtos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo          TEXT    NOT NULL UNIQUE,
            nome            TEXT    NOT NULL,
            categoria       TEXT    NOT NULL DEFAULT '',
            unidade         TEXT    NOT NULL DEFAULT 'un',
            quantidade      REAL    NOT NULL DEFAULT 0,
            quantidade_min  REAL    NOT NULL DEFAULT 0,
            preco_custo     REAL    NOT NULL DEFAULT 0,
            descricao       TEXT    NOT NULL DEFAULT '',
            criado_em       TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
            atualizado_em   TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # Tabela de movimentações
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movimentacoes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id  INTEGER NOT NULL REFERENCES produtos(id),
            tipo        TEXT    NOT NULL,
            quantidade  REAL    NOT NULL,
            motivo      TEXT    NOT NULL DEFAULT '',
            usuario_id  INTEGER NOT NULL REFERENCES usuarios(id),
            data_hora   TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # Seed: usuário admin padrão
    cursor.execute("SELECT id FROM usuarios WHERE login = 'admin'")
    if not cursor.fetchone():
        senha_hash = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode("utf-8")
        cursor.execute("""
            INSERT INTO usuarios (nome, login, senha_hash, perfil)
            VALUES (?, ?, ?, ?)
        """, ("Administrador", "admin", senha_hash, "admin"))

    # Seed: produtos de exemplo
    cursor.execute("SELECT COUNT(*) as cnt FROM produtos")
    if cursor.fetchone()["cnt"] == 0:
        produtos_seed = [
            ("PROD-001", "Papel A4 (resma)", "Escritório", "un", 50, 20, 18.90),
            ("PROD-002", "Caneta Esferográfica", "Escritório", "cx", 8, 10, 12.50),
            ("PROD-003", "Toner HP LaserJet", "Informática", "un", 3, 5, 189.00),
            ("PROD-004", "Álcool Gel 500ml", "Higiene", "un", 25, 15, 6.80),
            ("PROD-005", "Água Mineral 500ml cx", "Alimentação", "cx", 2, 10, 22.00),
        ]
        cursor.executemany("""
            INSERT INTO produtos (codigo, nome, categoria, unidade, quantidade, quantidade_min, preco_custo)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, produtos_seed)

    conn.commit()
    conn.close()
