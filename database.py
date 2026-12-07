

"""
LOCAR-X — Banco de dados SQLite.
"""

import sqlite3

NOME_BANCO = "database.db"


def obter_conexao():
    return sqlite3.connect(NOME_BANCO)


def criar_tabela():
    conexao = obter_conexao()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS veiculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            marca TEXT NOT NULL,
            modelo TEXT NOT NULL,
            ano INTEGER NOT NULL,
            placa TEXT NOT NULL UNIQUE,
            categoria TEXT NOT NULL,
            valor_diaria REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Disponível'
        )
    """)

    cursor.execute("""
        UPDATE veiculos
        SET status = 'Locado'
        WHERE status = 'Alugado'
    """)

    conexao.commit()
    conexao.close()


def placa_existe(placa, ignorar_id=None):
    conexao = obter_conexao()
    cursor = conexao.cursor()

    if ignorar_id is None:
        cursor.execute(
            "SELECT id FROM veiculos WHERE placa = ?",
            (placa,)
        )
    else:
        cursor.execute(
            "SELECT id FROM veiculos WHERE placa = ? AND id != ?",
            (placa, ignorar_id)
        )

    resultado = cursor.fetchone()
    conexao.close()

    return resultado is not None


def inserir_veiculo(
    marca, modelo, ano, placa, categoria, valor_diaria, status
):
    conexao = obter_conexao()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO veiculos
        (marca, modelo, ano, placa, categoria, valor_diaria, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        marca,
        modelo,
        ano,
        placa,
        categoria,
        valor_diaria,
        status
    ))

    conexao.commit()
    conexao.close()


def listar_veiculos(
    placa=None,
    modelo=None,
    marca=None,
    status=None
):
    conexao = obter_conexao()
    cursor = conexao.cursor()

    query = """
        SELECT id, marca, modelo, ano, placa,
               categoria, valor_diaria, status
        FROM veiculos
        WHERE 1=1
    """

    parametros = []

    if placa:
        query += " AND placa LIKE ?"
        parametros.append(f"%{placa}%")

    if modelo:
        query += " AND modelo LIKE ?"
        parametros.append(f"%{modelo}%")

    if marca:
        query += " AND marca LIKE ?"
        parametros.append(f"%{marca}%")

    if status and status != "Todos":
        query += " AND status = ?"
        parametros.append(status)

    query += " ORDER BY id DESC"

    cursor.execute(query, parametros)
    resultados = cursor.fetchall()

    conexao.close()

    return resultados


def obter_veiculo(id_veiculo):
    """Busca os dados de um veículo pelo ID."""
    conexao = obter_conexao()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT id, marca, modelo, ano, placa,
               categoria, valor_diaria, status
        FROM veiculos
        WHERE id = ?
    """, (id_veiculo,))

    resultado = cursor.fetchone()
    conexao.close()

    return resultado


def atualizar_veiculo(
    id_veiculo,
    marca,
    modelo,
    ano,
    placa,
    categoria,
    valor_diaria,
    status
):
    """Atualiza os dados de um veículo existente."""
    conexao = obter_conexao()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE veiculos
        SET marca = ?,
            modelo = ?,
            ano = ?,
            placa = ?,
            categoria = ?,
            valor_diaria = ?,
            status = ?
        WHERE id = ?
    """, (
        marca,
        modelo,
        ano,
        placa,
        categoria,
        valor_diaria,
        status,
        id_veiculo
    ))

    conexao.commit()
    conexao.close()


def excluir_veiculo(id_veiculo):
    """Exclui um veículo pelo ID."""
    conexao = obter_conexao()
    cursor = conexao.cursor()

    cursor.execute(
        "DELETE FROM veiculos WHERE id = ?",
        (id_veiculo,)
    )

    conexao.commit()
    conexao.close()
