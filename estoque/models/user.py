"""
Model de Usuário — operações de banco relacionadas a usuários.
"""
import bcrypt
from database.connection import get_connection


class UserModel:

    @staticmethod
    def get_by_login(login: str):
        """Retorna o usuário pelo login ou None."""
        conn = get_connection()
        row = conn.execute(
            "SELECT * FROM usuarios WHERE login = ? AND ativo = 1", (login,)
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def verify_password(plain: str, hashed: str) -> bool:
        """Verifica a senha em texto plano contra o hash bcrypt."""
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))

    @staticmethod
    def get_all():
        """Retorna todos os usuários."""
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM usuarios ORDER BY nome"
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def create(nome: str, login: str, senha: str, perfil: str) -> bool:
        """Cria um novo usuário. Retorna True se bem-sucedido."""
        try:
            senha_hash = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            conn = get_connection()
            conn.execute(
                "INSERT INTO usuarios (nome, login, senha_hash, perfil) VALUES (?, ?, ?, ?)",
                (nome, login, senha_hash, perfil),
            )
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False

    @staticmethod
    def update(user_id: int, nome: str, perfil: str, ativo: int, senha: str = None):
        """Atualiza dados do usuário. Se senha for informada, recriptografa."""
        conn = get_connection()
        if senha:
            senha_hash = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            conn.execute(
                "UPDATE usuarios SET nome=?, perfil=?, ativo=?, senha_hash=? WHERE id=?",
                (nome, perfil, ativo, senha_hash, user_id),
            )
        else:
            conn.execute(
                "UPDATE usuarios SET nome=?, perfil=?, ativo=? WHERE id=?",
                (nome, perfil, ativo, user_id),
            )
        conn.commit()
        conn.close()

    @staticmethod
    def delete(user_id: int):
        """Inativa (soft delete) um usuário."""
        conn = get_connection()
        conn.execute("UPDATE usuarios SET ativo=0 WHERE id=?", (user_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def login_exists(login: str, exclude_id: int = None) -> bool:
        """Verifica se um login já existe."""
        conn = get_connection()
        if exclude_id:
            row = conn.execute(
                "SELECT id FROM usuarios WHERE login=? AND id!=?", (login, exclude_id)
            ).fetchone()
        else:
            row = conn.execute(
                "SELECT id FROM usuarios WHERE login=?", (login,)
            ).fetchone()
        conn.close()
        return row is not None
