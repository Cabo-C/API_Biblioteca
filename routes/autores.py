# Desenvolvido por Felipe Evangelista e Silva
from flask import Blueprint, jsonify, request

from database import get_db
from routes.auth import token_required

autores_bp = Blueprint("autores", __name__, url_prefix="/autores")


def autor_json(row):
    return {"id": row["id"], "nome": row["nome"], "nacionalidade": row["nacionalidade"]}


@autores_bp.get("")
def listar_autores():
    db = get_db()
    autores = db.execute("SELECT * FROM autores ORDER BY id").fetchall()
    db.close()
    return jsonify([autor_json(a) for a in autores]), 200


@autores_bp.get("/<int:id>")
def consultar_autor(id):
    db = get_db()
    autor = db.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()
    db.close()
    if not autor:
        return jsonify({"erro": "Autor não encontrado"}), 404
    return jsonify(autor_json(autor)), 200


@autores_bp.post("")
@token_required()
def cadastrar_autor(payload):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Corpo da requisição deve ser JSON"}), 400

    nome = dados.get("nome", "").strip() if isinstance(dados.get("nome"), str) else ""
    nacionalidade = dados.get("nacionalidade")
    if not nome:
        return jsonify({"erro": "nome é obrigatório"}), 400

    db = get_db()
    cursor = db.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
        (nome, nacionalidade),
    )
    db.commit()
    autor = db.execute("SELECT * FROM autores WHERE id = ?", (cursor.lastrowid,)).fetchone()
    db.close()
    return jsonify(autor_json(autor)), 201


@autores_bp.put("/<int:id>")
@token_required()
def atualizar_autor(payload, id):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Corpo da requisição deve ser JSON"}), 400

    nome = dados.get("nome", "").strip() if isinstance(dados.get("nome"), str) else ""
    if not nome:
        return jsonify({"erro": "nome é obrigatório"}), 400

    db = get_db()
    autor = db.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()
    if not autor:
        db.close()
        return jsonify({"erro": "Autor não encontrado"}), 404

    nacionalidade = dados.get("nacionalidade", autor["nacionalidade"])
    db.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
        (nome, nacionalidade, id),
    )
    db.commit()
    atualizado = db.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()
    db.close()
    return jsonify(autor_json(atualizado)), 200


@autores_bp.delete("/<int:id>")
@token_required(admin_required=True)
def excluir_autor(payload, id):
    db = get_db()
    autor = db.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()
    if not autor:
        db.close()
        return jsonify({"erro": "Autor não encontrado"}), 404

    vinculados = db.execute("SELECT COUNT(*) AS total FROM livros WHERE autor_id = ?", (id,)).fetchone()
    if vinculados["total"] > 0:
        db.close()
        return jsonify({"erro": "Não é possível excluir autor com livros vinculados"}), 409

    db.execute("DELETE FROM autores WHERE id = ?", (id,))
    db.commit()
    db.close()
    return jsonify({"mensagem": "Autor excluído com sucesso"}), 200
