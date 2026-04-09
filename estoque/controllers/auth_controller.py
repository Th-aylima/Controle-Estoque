"""
Controller de Autenticação e Sessão de Usuário.
"""
from models.user import UserModel


class Session:
    """Singleton que mantém o estado da sessão durante a execução."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._user = None
        return cls._instance

    @property
    def user(self):
        return self._user

    @property
    def is_logged_in(self) -> bool:
        return self._user is not None

    @property
    def is_admin(self) -> bool:
        return self._user is not None and self._user.get("perfil") == "admin"

    def login(self, login: str, senha: str) -> tuple[bool, str]:
        """
        Tenta autenticar o usuário.
        Retorna (sucesso, mensagem).
        """
        if not login.strip():
            return False, "Informe o login."
        if not senha.strip():
            return False, "Informe a senha."

        user = UserModel.get_by_login(login.strip())
        if user is None:
            return False, "Usuário não encontrado ou inativo."

        if not UserModel.verify_password(senha, user["senha_hash"]):
            return False, "Senha incorreta."

        self._user = user
        return True, f"Bem-vindo(a), {user['nome']}!"

    def logout(self):
        """Encerra a sessão."""
        self._user = None


# Instância global da sessão
session = Session()
