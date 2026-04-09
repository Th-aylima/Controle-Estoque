
from models.product import ProductModel


class StockController:

    @staticmethod
    def listar_produtos(search: str = ""):
        return ProductModel.get_all(search)

    @staticmethod
    def buscar_produto(product_id: int):
        return ProductModel.get_by_id(product_id)

    @staticmethod
    def buscar_por_codigo(codigo: str):
        return ProductModel.get_by_codigo(codigo)

    @staticmethod
    def cadastrar_produto(dados: dict) -> tuple[bool, str]:
        return ProductModel.create(
            codigo=dados["codigo"],
            nome=dados["nome"],
            categoria=dados.get("categoria", ""),
            unidade=dados.get("unidade", "un"),
            quantidade=dados.get("quantidade", 0),
            quantidade_min=dados.get("quantidade_min", 0),
            preco_custo=dados.get("preco_custo", 0),
            descricao=dados.get("descricao", ""),
        )

    @staticmethod
    def atualizar_produto(product_id: int, dados: dict) -> tuple[bool, str]:
        return ProductModel.update(
            product_id=product_id,
            codigo=dados["codigo"],
            nome=dados["nome"],
            categoria=dados.get("categoria", ""),
            unidade=dados.get("unidade", "un"),
            quantidade=dados.get("quantidade", 0),
            quantidade_min=dados.get("quantidade_min", 0),
            preco_custo=dados.get("preco_custo", 0),
            descricao=dados.get("descricao", ""),
        )

    @staticmethod
    def excluir_produto(product_id: int) -> tuple[bool, str]:
        return ProductModel.delete(product_id)

    @staticmethod
    def registrar_movimentacao(produto_id: int, tipo: str, quantidade: float, motivo: str, usuario_id: int) -> tuple[bool, str]:
        return ProductModel.registrar_movimentacao(produto_id, tipo, quantidade, motivo, usuario_id)

    @staticmethod
    def listar_movimentacoes(limit: int = 100, produto_id: int = None):
        return ProductModel.get_movimentacoes(limit, produto_id)

    @staticmethod
    def obter_estatisticas():
        return ProductModel.get_dashboard_stats()

    @staticmethod
    def produtos_em_alerta():
        return ProductModel.get_low_stock()
