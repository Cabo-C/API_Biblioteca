# Desenvolvido por Felipe Evangelista e Silva
from datetime import datetime, timedelta
from functools import wraps

import jwt
from flask import Blueprint, jsonify, request, current_app
from werkzeug.security import generate_password_hash, check_password_hash

from database import get_db


auth_bp = Blueprint("auth", __name__)


def criar_token(usuario):
    dados = {
        "id": usuario["id"],
        "email": usuario["email"],
        "perfil": usuario["perfil"],
        "exp": datetime.utcnow() + timedelta(hours=8),
    }
    return jwt.encode(dados, current_app.config["SECRET_KEY"], algorithm="HS256")


def token_obrigatorio(admin=False):
    def decorator(funcao):
        @wraps(funcao)
        def funcao_protegida(*args, **kwargs):
            header = request.headers.get("Authorization")

            if not header:
                return jsonify({"erro": "Token não informado"}), 401

            partes = header.split()
            if len(partes) != 2 or partes[0].lower() != "bearer":
                return jsonify({"erro": "Token inválido"}), 401

            try:
                dados = jwt.decode(
                    partes[1],
                    current_app.config["SECRET_KEY"],
                    algorithms=["HS256"],
                )
            except jwt.ExpiredSignatureError:
                return jsonify({"erro": "Token expirado"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"erro": "Token inválido"}), 401

            if admin and dados["perfil"] != "administrador":
                return (
                    jsonify({"erro": "Apenas administradores podem realizar esta ação"}),
                    403,
                )

            return funcao(dados, *args, **kwargs)

        return funcao_protegida
    return decorator


def token_required(admin_required=False):
    return token_obrigatorio(admin=admin_required)


@auth_bp.route("/cadastro", methods=["POST"])
def cadastro():
    dados = request.get_json()

    if not dados:
        return jsonify({"erro": "Envie os dados em JSON"}), 400

    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")
    perfil = dados.get("perfil", "usuario")

    if not nome or not email or not senha:
        return jsonify({"erro": "Nome, email e senha são obrigatórios"}), 400

    if perfil not in ["usuario", "administrador"]:
        return jsonify({"erro": "Perfil inválido"}), 400

    db = get_db()
    usuario = db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()

    if usuario:
        db.close()
        return jsonify({"erro": "Email já cadastrado"}), 409

    senha_hash = generate_password_hash(senha)

    cursor = db.execute(
        "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
        (nome, email, senha_hash, perfil),
    )
    db.commit()
    db.close()

    return jsonify({"mensagem": "Usuário cadastrado", "id": cursor.lastrowid}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json()

    if not dados:
        return jsonify({"erro": "Envie os dados em JSON"}), 400

    email = dados.get("email")
    senha = dados.get("senha")

    if not email or not senha:
        return jsonify({"erro": "Email e senha são obrigatórios"}), 400

    db = get_db()
    usuario = db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    db.close()

    if not usuario:
        return jsonify({"erro": "Email ou senha inválidos"}), 401

    if not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "Email ou senha inválidos"}), 401

    token = criar_token(usuario)
    return jsonify({"token": token, "tipo": "Bearer"}), 200


@auth_bp.route("/perfil", methods=["GET"])
@token_obrigatorio()
def perfil(dados_token):
    db = get_db()
    usuario = db.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
        (dados_token["id"],),
    ).fetchone()
    db.close()

    if not usuario:
        return jsonify({"erro": "Usuário não encontrado"}), 404

    return jsonify(dict(usuario)), 200
