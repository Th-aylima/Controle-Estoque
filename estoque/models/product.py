"""
Model de Produto — operações de banco relacionadas a produtos e movimentações.
"""
from database.connection import get_connection


class ProductModel:

    @staticmethod
    def get_all(search: str = ""):
        """Retorna todos os produtos, opcionalmente filtrando por nome ou código."""
        conn = get_connection()
        if search:
            like = f"%{search}%"
            rows = conn.execute(
                "SELECT * FROM produtos WHERE nome LIKE ? OR codigo LIKE ? ORDER BY nome",
                (like, like),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM produtos ORDER BY nome").fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(product_id: int):
        """Retorna um produto pelo ID ou None."""
        conn = get_connection()
        row = conn.execute("SELECT * FROM produtos WHERE id=?", (product_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def get_by_codigo(codigo: str):
        """Retorna um produto pelo código ou None."""
        conn = get_connection()
        row = conn.execute("SELECT * FROM produtos WHERE codigo=?", (codigo,)).fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def get_low_stock():
        """Retorna produtos com quantidade abaixo ou igual ao mínimo."""
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM produtos WHERE quantidade <= quantidade_min ORDER BY quantidade ASC"
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def create(codigo, nome, categoria, unidade, quantidade, quantidade_min, preco_custo, descricao="") -> tuple[bool, str]:
        """Cria um novo produto. Retorna (sucesso, mensagem)."""
        try:
            conn = get_connection()
            conn.execute("""
                INSERT INTO produtos (codigo, nome, categoria, unidade, quantidade, quantidade_min, preco_custo, descricao)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (codigo, nome, categoria, unidade, float(quantidade), float(quantidade_min), float(preco_custo), descricao))
            conn.commit()
            conn.close()
            return True, "Produto cadastrado com sucesso!"
        except Exception as e:
            if "UNIQUE" in str(e):
                return False, "Código de produto já existe!"
            return False, f"Erro: {e}"

    @staticmethod
    def update(product_id, codigo, nome, categoria, unidade, quantidade, quantidade_min, preco_custo, descricao="") -> tuple[bool, str]:
        """Atualiza um produto existente. Retorna (sucesso, mensagem)."""
        try:
            conn = get_connection()
            conn.execute("""
                UPDATE produtos SET
                    codigo=?, nome=?, categoria=?, unidade=?,
                    quantidade=?, quantidade_min=?, preco_custo=?, descricao=?,
                    atualizado_em=datetime('now','localtime')
                WHERE id=?
            """, (codigo, nome, categoria, unidade, float(quantidade), float(quantidade_min), float(preco_custo), descricao, product_id))
            conn.commit()
            conn.close()
            return True, "Produto atualizado com sucesso!"
        except Exception as e:
            if "UNIQUE" in str(e):
                return False, "Código de produto já existe!"
            return False, f"Erro: {e}"

    @staticmethod
    def delete(product_id: int) -> tuple[bool, str]:
        """Exclui um produto. Retorna (sucesso, mensagem)."""
        try:
            conn = get_connection()
            conn.execute("DELETE FROM produtos WHERE id=?", (product_id,))
            conn.commit()
            conn.close()
            return True, "Produto excluído com sucesso!"
        except Exception as e:
            return False, f"Erro ao excluir: {e}"

    @staticmethod
    def codigo_exists(codigo: str, exclude_id: int = None) -> bool:
        """Verifica se um código de produto já existe."""
        conn = get_connection()
        if exclude_id:
            row = conn.execute(
                "SELECT id FROM produtos WHERE codigo=? AND id!=?", (codigo, exclude_id)
            ).fetchone()
        else:
            row = conn.execute("SELECT id FROM produtos WHERE codigo=?", (codigo,)).fetchone()
        conn.close()
        return row is not None

    # ── Movimentações ────────────────────────────────────────────────────────

    @staticmethod
    def registrar_movimentacao(produto_id: int, tipo: str, quantidade: float, motivo: str, usuario_id: int) -> tuple[bool, str]:
        """Registra entrada ou saída e atualiza saldo."""
        conn = get_connection()
        try:
            produto = conn.execute("SELECT quantidade FROM produtos WHERE id=?", (produto_id,)).fetchone()
            if not produto:
                return False, "Produto não encontrado."

            saldo_atual = produto["quantidade"]

            if tipo == "saida" and quantidade > saldo_atual:
                return False, f"Estoque insuficiente! Disponível: {saldo_atual:.2f}"

            novo_saldo = (saldo_atual + quantidade) if tipo == "entrada" else (saldo_atual - quantidade)

            conn.execute("""
                INSERT INTO movimentacoes (produto_id, tipo, quantidade, motivo, usuario_id)
                VALUES (?, ?, ?, ?, ?)
            """, (produto_id, tipo, quantidade, motivo, usuario_id))

            conn.execute("""
                UPDATE produtos SET quantidade=?, atualizado_em=datetime('now','localtime') WHERE id=?
            """, (novo_saldo, produto_id))

            conn.commit()
            return True, f"Movimentação registrada! Novo saldo: {novo_saldo:.2f}"
        except Exception as e:
            conn.rollback()
            return False, f"Erro: {e}"
        finally:
            conn.close()

    @staticmethod
    def get_movimentacoes(limit: int = 100, produto_id: int = None):
        """Retorna o histórico de movimentações."""
        conn = get_connection()
        if produto_id:
            rows = conn.execute("""
                SELECT m.*, p.nome as produto_nome, p.codigo as produto_codigo,
                       u.nome as usuario_nome
                FROM movimentacoes m
                JOIN produtos p ON p.id = m.produto_id
                JOIN usuarios u ON u.id = m.usuario_id
                WHERE m.produto_id = ?
                ORDER BY m.data_hora DESC LIMIT ?
            """, (produto_id, limit)).fetchall()
        else:
            rows = conn.execute("""
                SELECT m.*, p.nome as produto_nome, p.codigo as produto_codigo,
                       u.nome as usuario_nome
                FROM movimentacoes m
                JOIN produtos p ON p.id = m.produto_id
                JOIN usuarios u ON u.id = m.usuario_id
                ORDER BY m.data_hora DESC LIMIT ?
            """, (limit,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_dashboard_stats():
        """Retorna estatísticas para o dashboard."""
        conn = get_connection()
        total_produtos = conn.execute("SELECT COUNT(*) as c FROM produtos").fetchone()["c"]
        em_alerta = conn.execute(
            "SELECT COUNT(*) as c FROM produtos WHERE quantidade <= quantidade_min"
        ).fetchone()["c"]
        entradas_hoje = conn.execute("""
            SELECT COALESCE(SUM(quantidade),0) as s FROM movimentacoes
            WHERE tipo='entrada' AND date(data_hora)=date('now','localtime')
        """).fetchone()["s"]
        saidas_hoje = conn.execute("""
            SELECT COALESCE(SUM(quantidade),0) as s FROM movimentacoes
            WHERE tipo='saida' AND date(data_hora)=date('now','localtime')
        """).fetchone()["s"]
        conn.close()
        return {
            "total_produtos": total_produtos,
            "em_alerta": em_alerta,
            "entradas_hoje": entradas_hoje,
            "saidas_hoje": saidas_hoje,
        }
