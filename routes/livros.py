# Desenvolvido por Felipe Evangelista e Silva
from flask import Blueprint, jsonify, request

from database import get_db
from routes.auth import token_required

livros_bp = Blueprint("livros", __name__, url_prefix="/livros")


def livro_json(row):
    return {
        "id": row["id"],
        "titulo": row["titulo"],
        "ano": row["ano"],
        "autor_id": row["autor_id"],
        "autor": {
            "id": row["autor_id"],
            "nome": row["autor_nome"],
            "nacionalidade": row["autor_nacionalidade"],
        },
    }


SELECT_LIVRO = """
    SELECT l.*, a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
    FROM livros l
    JOIN autores a ON a.id = l.autor_id
"""


@livros_bp.get("")
def listar_livros():
    db = get_db()
    livros = db.execute(SELECT_LIVRO + " ORDER BY l.id").fetchall()
    db.close()
    return jsonify([livro_json(l) for l in livros]), 200


@livros_bp.get("/<int:id>")
def consultar_livro(id):
    db = get_db()
    livro = db.execute(SELECT_LIVRO + " WHERE l.id = ?", (id,)).fetchone()
    db.close()
    if not livro:
        return jsonify({"erro": "Livro não encontrado"}), 404
    return jsonify(livro_json(livro)), 200


def validar_dados(dados):
    if not isinstance(dados, dict):
        return None, "Corpo da requisição deve ser JSON"
    titulo = dados.get("titulo", "").strip() if isinstance(dados.get("titulo"), str) else ""
    autor_id = dados.get("autor_id")
    ano = dados.get("ano")
    if not titulo:
        return None, "titulo é obrigatório"
    if not isinstance(autor_id, int):
        return None, "autor_id é obrigatório e deve ser inteiro"
    if ano is not None and not isinstance(ano, int):
        return None, "ano deve ser inteiro"
    return {"titulo": titulo, "autor_id": autor_id, "ano": ano}, None


@livros_bp.post("")
@token_required(admin_required=True)
def cadastrar_livro(payload):
    dados, erro = validar_dados(request.get_json(silent=True))
    if erro:
        return jsonify({"erro": erro}), 400

    db = get_db()
    autor = db.execute("SELECT id FROM autores WHERE id = ?", (dados["autor_id"],)).fetchone()
    if not autor:
        db.close()
        return jsonify({"erro": "Autor informado não existe"}), 400

    cursor = db.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (dados["titulo"], dados["ano"], dados["autor_id"]),
    )
    db.commit()
    livro = db.execute(SELECT_LIVRO + " WHERE l.id = ?", (cursor.lastrowid,)).fetchone()
    db.close()
    return jsonify(livro_json(livro)), 201


@livros_bp.put("/<int:id>")
@token_required()
def atualizar_livro(payload, id):
    dados, erro = validar_dados(request.get_json(silent=True))
    if erro:
        return jsonify({"erro": erro}), 400

    db = get_db()
    livro = db.execute("SELECT * FROM livros WHERE id = ?", (id,)).fetchone()
    if not livro:
        db.close()
        return jsonify({"erro": "Livro não encontrado"}), 404

    autor = db.execute("SELECT id FROM autores WHERE id = ?", (dados["autor_id"],)).fetchone()
    if not autor:
        db.close()
        return jsonify({"erro": "Autor informado não existe"}), 400

    db.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (dados["titulo"], dados["ano"], dados["autor_id"], id),
    )
    db.commit()
    atualizado = db.execute(SELECT_LIVRO + " WHERE l.id = ?", (id,)).fetchone()
    db.close()
    return jsonify(livro_json(atualizado)), 200


@livros_bp.delete("/<int:id>")
@token_required(admin_required=True)
def excluir_livro(payload, id):
    db = get_db()
    livro = db.execute("SELECT * FROM livros WHERE id = ?", (id,)).fetchone()
    if not livro:
        db.close()
        return jsonify({"erro": "Livro não encontrado"}), 404

    db.execute("DELETE FROM livros WHERE id = ?", (id,))
    db.commit()
    db.close()
    return jsonify({"mensagem": "Livro excluído com sucesso"}), 200
