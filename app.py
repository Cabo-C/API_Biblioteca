# Desenvolvido por Felipe Evangelista e Silva
from flask import Flask, jsonify

from database import init_db
from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp


app = Flask(__name__)
app.config["SECRET_KEY"] = "chave-secreta-da-biblioteca-com-mais-de-32-caracteres"

init_db()

app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)
app.register_blueprint(auth_bp)


@app.route("/")
def inicio():
    return jsonify({
        "mensagem": "API da Biblioteca funcionando",
        "endpoints": ["/cadastro", "/login", "/perfil", "/autores", "/livros"]
    })


@app.errorhandler(404)
def erro_404(error):
    return jsonify({"erro": "Recurso não encontrado"}), 404


@app.errorhandler(405)
def erro_405(error):
    return jsonify({"erro": "Método não permitido"}), 405


@app.errorhandler(500)
def erro_500(error):
    return jsonify({"erro": "Erro interno do servidor"}), 500


if __name__ == "__main__":
    app.run(debug=True)
