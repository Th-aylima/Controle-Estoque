# 📦 StockPro — Sistema de Controle de Estoque

Sistema desktop de controle de estoque desenvolvido em **Python + Tkinter + SQLite**.

## ✅ Requisitos Atendidos

| Requisito | Status |
|-----------|--------|
| Interface gráfica (Tkinter) | ✅ |
| Banco de dados SQLite | ✅ |
| Autenticação com login e senha | ✅ |
| Criptografia de senha (bcrypt) | ✅ |
| Sessão de usuário em memória | ✅ |
| Perfis: Administrador e Comum | ✅ |
| Cadastro de produtos (campos obrigatórios) | ✅ |
| Entrada e saída de estoque | ✅ |
| Alertas de estoque mínimo (destaque visual) | ✅ |
| Somente admin cadastra usuários | ✅ |
| Validação numérica nos campos | ✅ |
| Dashboard com KPIs | ✅ |

---

## 🚀 Como Executar

### 1. Instalar dependências

```bash
pip install bcrypt==4.2.1
```

### 2. Executar a aplicação

```bash
python main.py
```

### 3. Credenciais padrão

| Campo | Valor |
|-------|-------|
| Login | `admin` |
| Senha | `admin123` |

---

## 📁 Estrutura do Projeto

```
estoque/
├── main.py                     # Ponto de entrada
├── requirements.txt            # Dependências
├── estoque.db                  # Banco SQLite (gerado automaticamente)
├── database/
│   ├── connection.py           # Conexão e inicialização do banco
├── models/
│   ├── user.py                 # Operações de usuário
│   └── product.py              # Operações de produto e movimentações
├── controllers/
│   ├── auth_controller.py      # Autenticação e sessão
│   └── stock_controller.py     # Lógica de negócio
└── views/
    ├── login_view.py           # Tela de login
    ├── main_view.py            # Janela principal + sidebar
    ├── dashboard_view.py       # Dashboard com KPIs e alertas
    ├── products_view.py        # CRUD de produtos
    ├── movements_view.py       # Entrada/saída de estoque
    └── users_view.py           # Gestão de usuários (admin)
```

---

## 🗂️ Modelagem de Dados

### Tabela `usuarios`
- id, nome, login (único), senha_hash (bcrypt), perfil, ativo, criado_em

### Tabela `produtos`
- id, codigo (único), nome, categoria, unidade, quantidade, quantidade_min, preco_custo, descricao, criado_em, atualizado_em

### Tabela `movimentacoes`
- id, produto_id, tipo (entrada/saída), quantidade, motivo, usuario_id, data_hora

---

## 🎨 Funcionalidades por Tela

### 🔐 Login
- Validação de credenciais com bcrypt
- Mensagem de erro amigável

### 📊 Dashboard
- KPIs: Total de Produtos, Em Alerta, Entradas Hoje, Saídas Hoje
- Tabela de produtos com estoque crítico (destacados em vermelho/laranja)
- Histórico das últimas movimentações

### 📦 Produtos
- Listagem com busca em tempo real
- Destaque visual: 🟡 alerta (abaixo do mínimo), 🔴 crítico (zerado)
- Cadastrar, editar e excluir produtos
- Ordenação por coluna

### 🔄 Movimentações
- Registrar entrada ou saída com busca de produto
- Validação de estoque insuficiente para saída
- Histórico completo com filtro de cores

### 👥 Usuários (somente Admin)
- Criar, editar e inativar usuários
- Senha criptografada com bcrypt
- Proteção: admin não pode se inativar

---

## 🔐 Segurança

- Senhas armazenadas com hash bcrypt (salt automático)
- Menus e ações adaptados ao perfil do usuário
- Sessão encerrada ao fazer logout
- Usuário comum não vê a aba de Usuários

---

## 🛠️ Tecnologias

| Componente | Tecnologia |
|------------|------------|
| Linguagem | Python 3.10+ |
| Interface | Tkinter + ttk |
| Banco de Dados | SQLite3 (nativo) |
| Criptografia | bcrypt 4.2 |
| Arquitetura | MVC (Model-View-Controller) |
