
import sqlite3
import os
from datetime import datetime

# ==========================================
# SISTEMA DE GESTAO DE EMPRESA QUIMICA
# Python + SQLite
# ==========================================

BANCO = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "empresa.db")


# ==========================================
# CONEXAO COM BANCO DE DADOS
# ==========================================

def conectar():
    conn = sqlite3.connect(BANCO)
    conn.row_factory = sqlite3.Row
    return conn


def criar_banco():
    with conectar() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS funcionarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cpf TEXT,
            telefone TEXT,
            endereco TEXT,
            cargo TEXT,
            salario REAL NOT NULL DEFAULT 0,
            data_admissao TEXT
        );

        CREATE TABLE IF NOT EXISTS financeiro (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            categoria TEXT,
            valor REAL NOT NULL,
            data TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            codigo TEXT,
            lote TEXT,
            quantidade REAL DEFAULT 0,
            unidade TEXT,
            estoque_minimo REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS maquinas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            maquina TEXT NOT NULL,
            funcionario TEXT,
            data_acesso TEXT,
            autorizado TEXT
        );

        CREATE TABLE IF NOT EXISTS turnos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_turno TEXT NOT NULL,
            horario TEXT,
            responsavel TEXT,
            data TEXT
        );

        CREATE TABLE IF NOT EXISTS campanhas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto TEXT NOT NULL,
            campanha TEXT,
            responsavel TEXT,
            data_inicio TEXT,
            prazo TEXT,
            status TEXT
        );
        """)


# ==========================================
# CONFIGURACAO DOS CADASTROS
# ==========================================

TABELAS = {
    "funcionarios": {
        "titulo": "DEPARTAMENTO PESSOAL",
        "campos": [
            ("nome", "Nome", "texto"),
            ("cpf", "CPF", "texto"),
            ("telefone", "Telefone", "texto"),
            ("endereco", "Endereco", "texto"),
            ("cargo", "Cargo", "texto"),
            ("salario", "Salario", "numero"),
            ("data_admissao", "Data de admissao", "data")
        ]
    },

    "financeiro": {
        "titulo": "FINANCEIRO",
        "campos": [
            ("tipo", "Tipo (receita/despesa)", "tipo"),
            ("descricao", "Descricao", "texto"),
            ("categoria", "Categoria", "texto"),
            ("valor", "Valor", "numero"),
            ("data", "Data", "data")
        ]
    },

    "produtos": {
        "titulo": "PRODUCAO - PRODUTOS E ESTOQUE",
        "campos": [
            ("nome", "Nome do produto", "texto"),
            ("codigo", "Codigo do produto", "texto"),
            ("lote", "Numero do lote", "texto"),
            ("quantidade", "Quantidade em estoque", "numero"),
            ("unidade", "Unidade (kg, L, unidade)", "texto"),
            ("estoque_minimo", "Estoque minimo", "numero")
        ]
    },

    "maquinas": {
        "titulo": "CONTROLE DE MAQUINAS",
        "campos": [
            ("maquina", "Nome da maquina", "texto"),
            ("funcionario", "Funcionario responsavel", "texto"),
            ("data_acesso", "Data do acesso", "data"),
            ("autorizado", "Autorizado? (sim/nao)", "texto")
        ]
    },

    "turnos": {
        "titulo": "TURNOS DE PRODUCAO",
        "campos": [
            ("nome_turno", "Nome do turno", "texto"),
            ("horario", "Horario", "texto"),
            ("responsavel", "Responsavel", "texto"),
            ("data", "Data", "data")
        ]
    },

    "campanhas": {
        "titulo": "MARKETING",
        "campos": [
            ("produto", "Produto", "texto"),
            ("campanha", "Nome da campanha", "texto"),
            ("responsavel", "Responsavel", "texto"),
            ("data_inicio", "Data de inicio", "data"),
            ("prazo", "Prazo final", "data"),
            ("status", "Status", "texto")
        ]
    }
}


# ==========================================
# VALIDACAO DE DADOS
# ==========================================

def ler_campo(descricao, tipo):
    while True:
        valor = input(f"{descricao}: ").strip()

        if not valor:
            print("Campo obrigatorio. Tente novamente.")
            continue

        if tipo == "numero":
            try:
                numero = float(valor.replace(",", "."))
                if numero < 0:
                    print("O valor nao pode ser negativo.")
                    continue
                return numero
            except ValueError:
                print("Digite um numero valido.")
                continue

        if tipo == "data":
            try:
                datetime.strptime(valor, "%d/%m/%Y")
                return valor
            except ValueError:
                print("Use o formato DD/MM/AAAA.")
                continue

        if tipo == "tipo":
            valor = valor.lower()
            if valor not in ("receita", "despesa"):
                print("Digite receita ou despesa.")
                continue
            return valor

        return valor


# ==========================================
# CADASTRAR
# ==========================================

def cadastrar(tabela):
    config = TABELAS[tabela]

    print("\n" + "=" * 45)
    print("NOVO CADASTRO -", config["titulo"])
    print("=" * 45)

    campos = []
    valores = []

    for campo, descricao, tipo in config["campos"]:
        valor = ler_campo(descricao, tipo)
        campos.append(campo)
        valores.append(valor)

    marcadores = ", ".join(["?"] * len(campos))

    with conectar() as conn:
        conn.execute(
            f"INSERT INTO {tabela} ({', '.join(campos)}) "
            f"VALUES ({marcadores})",
            valores
        )

    print("\nCadastro realizado com sucesso!")


# ==========================================
# CONSULTAR
# ==========================================

def consultar(tabela):
    config = TABELAS[tabela]

    with conectar() as conn:
        registros = conn.execute(
            f"SELECT * FROM {tabela} ORDER BY id"
        ).fetchall()

    print("\n" + "=" * 45)
    print(config["titulo"])
    print("=" * 45)

    if not registros:
        print("Nenhum registro cadastrado.")
        return

    for registro in registros:
        print("\n" + "-" * 40)
        for campo in registro.keys():
            print(f"{campo.upper()}: {registro[campo]}")

    print("\nTotal de registros:", len(registros))


# ==========================================
# EDITAR
# ==========================================

def editar(tabela):
    consultar(tabela)

    try:
        identificador = int(input("\nDigite o ID para editar: "))
    except ValueError:
        print("ID invalido.")
        return

    with conectar() as conn:
        registro = conn.execute(
            f"SELECT * FROM {tabela} WHERE id = ?",
            (identificador,)
        ).fetchone()

    if registro is None:
        print("Registro nao encontrado.")
        return

    campos = []
    valores = []

    print("\nPressione ENTER para manter o valor atual.")

    for campo, descricao, tipo in TABELAS[tabela]["campos"]:
        while True:
            atual = registro[campo]
            novo = input(f"{descricao} [{atual}]: ").strip()

            if novo == "":
                break

            if tipo == "numero":
                try:
                    novo = float(novo.replace(",", "."))
                    if novo < 0:
                        print("O valor nao pode ser negativo.")
                        continue
                except ValueError:
                    print("Digite um numero valido.")
                    continue

            if tipo == "data":
                try:
                    datetime.strptime(novo, "%d/%m/%Y")
                except ValueError:
                    print("Use DD/MM/AAAA.")
                    continue

            if tipo == "tipo":
                novo = novo.lower()
                if novo not in ("receita", "despesa"):
                    print("Digite receita ou despesa.")
                    continue

            campos.append(f"{campo} = ?")
            valores.append(novo)
            break

    if not campos:
        print("Nenhuma alteracao realizada.")
        return

    valores.append(identificador)

    with conectar() as conn:
        conn.execute(
            f"UPDATE {tabela} SET {', '.join(campos)} WHERE id = ?",
            valores
        )

    print("Registro atualizado com sucesso!")


# ==========================================
# EXCLUIR
# ==========================================

def excluir(tabela):
    consultar(tabela)

    try:
        identificador = int(input("\nDigite o ID para excluir: "))
    except ValueError:
        print("ID invalido.")
        return

    confirmacao = input(
        "Confirma a exclusao? (s/n): "
    ).strip().lower()

    if confirmacao != "s":
        print("Exclusao cancelada.")
        return

    with conectar() as conn:
        resultado = conn.execute(
            f"DELETE FROM {tabela} WHERE id = ?",
            (identificador,)
        )

    if resultado.rowcount:
        print("Registro excluido com sucesso!")
    else:
        print("Registro nao encontrado.")


# ==========================================
# MENU DOS DEPARTAMENTOS
# ==========================================

def menu_departamento(tabela):
    while True:
        print("\n" + "=" * 45)
        print(TABELAS[tabela]["titulo"])
        print("=" * 45)

        print("[1] Cadastrar")
        print("[2] Consultar")
        print("[3] Editar")
        print("[4] Excluir")
        print("[0] Voltar")

        opcao = input("\nEscolha: ").strip()

        if opcao == "1":
            cadastrar(tabela)
        elif opcao == "2":
            consultar(tabela)
        elif opcao == "3":
            editar(tabela)
        elif opcao == "4":
            excluir(tabela)
        elif opcao == "0":
            break
        else:
            print("Opcao invalida.")


# ==========================================
# RELATORIOS
# ==========================================

def relatorios():
    with conectar() as conn:
        funcionarios = conn.execute(
            "SELECT COUNT(*) FROM funcionarios"
        ).fetchone()[0]

        produtos = conn.execute(
            "SELECT COUNT(*) FROM produtos"
        ).fetchone()[0]

        receitas = conn.execute("""
            SELECT COALESCE(SUM(valor), 0)
            FROM financeiro
            WHERE tipo = 'receita'
        """).fetchone()[0]

        despesas = conn.execute("""
            SELECT COALESCE(SUM(valor), 0)
            FROM financeiro
            WHERE tipo = 'despesa'
        """).fetchone()[0]

        estoque_baixo = conn.execute("""
            SELECT nome, quantidade, unidade, estoque_minimo
            FROM produtos
            WHERE quantidade <= estoque_minimo
        """).fetchall()

    print("\n" + "=" * 45)
    print("RELATORIO GERAL DA EMPRESA")
    print("=" * 45)

    print(f"Funcionarios cadastrados: {funcionarios}")
    print(f"Produtos cadastrados: {produtos}")
    print(f"Receitas: R$ {receitas:.2f}")
    print(f"Despesas: R$ {despesas:.2f}")
    print(f"Saldo: R$ {receitas - despesas:.2f}")

    print("\n--- ALERTA DE ESTOQUE ---")

    if estoque_baixo:
        for produto in estoque_baixo:
            print(
                f"{produto['nome']} - "
                f"{produto['quantidade']} {produto['unidade']} "
                f"(Minimo: {produto['estoque_minimo']})"
            )
    else:
        print("Nenhum estoque abaixo do minimo.")


# ==========================================
# MENU DE PRODUCAO
# ==========================================

def menu_producao():
    while True:
        print("\n========== PRODUCAO ==========")
        print("[1] Produtos e estoque")
        print("[2] Controle de maquinas")
        print("[3] Turnos")
        print("[0] Voltar")

        opcao = input("Escolha: ").strip()

        if opcao == "1":
            menu_departamento("produtos")
        elif opcao == "2":
            menu_departamento("maquinas")
        elif opcao == "3":
            menu_departamento("turnos")
        elif opcao == "0":
            break
        else:
            print("Opcao invalida.")


# ==========================================
# MENU PRINCIPAL
# ==========================================

def menu_principal():
    criar_banco()

    print("\nBanco de dados conectado com sucesso!")
    print("Arquivo:", BANCO)

    while True:
        print("\n")
        print("=" * 45)
        print("       SISTEMA DE GESTAO QUIMICA")
        print("=" * 45)

        print("[1] Departamento Pessoal")
        print("[2] Financeiro")
        print("[3] Producao")
        print("[4] Marketing")
        print("[5] Relatorios Gerais")
        print("[0] Sair")

        opcao = input("\nEscolha uma opcao: ").strip()

        if opcao == "1":
            menu_departamento("funcionarios")

        elif opcao == "2":
            menu_departamento("financeiro")

        elif opcao == "3":
            menu_producao()

        elif opcao == "4":
            menu_departamento("campanhas")

        elif opcao == "5":
            relatorios()

        elif opcao == "0":
            print("\nSistema encerrado.")
            break

        else:
            print("Opcao invalida. Tente novamente.")


# ==========================================
# INICIALIZACAO DO PROGRAMA
# ==========================================

if __name__ == "__main__":
    try:
        menu_principal()
    except KeyboardInterrupt:
        print("\n\nSistema encerrado pelo usuario.")
