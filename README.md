# API REST - Biblioteca

API em Flask e SQLite para gerenciar autores, livros e usuários.

## Instalação no Windows

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

A API será iniciada em `http://127.0.0.1:5000`. O banco `biblioteca.db` é criado automaticamente.

## Instalação no Linux

No Linux, crie e ative o ambiente virtual, instale as dependências e execute a API:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

A API será iniciada em `http://127.0.0.1:5000`.

## Instalação no macOS

No macOS, crie e ative o ambiente virtual, instale as dependências e execute a API:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

A API será iniciada em `http://127.0.0.1:5000`.

## Autenticação

- `POST /cadastro`
- `POST /login`
- `GET /perfil`

Envie o token retornado pelo login no cabeçalho:

`Authorization: Bearer <token>`

GET de autores e livros é público. POST, PUT e DELETE exigem autenticação. Apenas administradores podem cadastrar livros; DELETE de livros e autores também exige perfil `administrador`.

## Exemplos

Cadastro:

```json
{"nome":"Maria Silva","email":"maria@email.com","senha":"123456","perfil":"usuario"}
```

Login:

```json
{"email":"maria@email.com","senha":"123456"}
```

Autor:

```json
{"nome":"Machado de Assis","nacionalidade":"Brasileira"}
```

Livro:

```json
{"titulo":"Dom Casmurro","ano":1899,"autor_id":1}
```

## Roteiro de testes no Postman ou Thunder Client

1. POST `/cadastro` como administrador: cadastre um usuário administrador.
2. POST `/cadastro` como usuário comum: cadastre outro usuário para testar a restrição de acesso.
3. POST `/login`: faça login como administrador e copie o token JWT.
4. GET `/perfil` com `Authorization: Bearer SEU_TOKEN`: teste o acesso autenticado.
5. GET `/perfil` sem o cabeçalho Authorization: espere resposta `401`.
6. POST `/autores` com token: cadastre um autor.
7. GET `/autores`: liste todos os autores.
8. GET `/autores/1`: consulte o autor criado pelo identificador.
9. PUT `/autores/1` com token: atualize o nome ou a nacionalidade do autor.
10. POST `/livros` com token de usuário comum: espere `403`, pois apenas administradores podem cadastrar livros.
11. POST `/livros` com token de administrador e informe `autor_id`: cadastre um livro relacionado ao autor.
12. GET `/livros`: liste livros com dados completos dos autores.
13. GET `/livros/1`: consulte o livro pelo identificador.
14. PUT `/livros/1` com token de administrador: atualize título, ano ou autor do livro.
15. DELETE `/livros/1` com token de administrador: exclua o livro.
16. DELETE `/autores/1` com token de administrador: exclua o autor após remover livros vinculados.
17. GET `/livros/999` ou `/autores/999`: teste o erro de registro inexistente e espere `404`.

Corpo de exemplo para cadastro de administrador:

```json
{"nome":"Administrador","email":"admin@biblioteca.com","senha":"123456","perfil":"administrador"}
```

Corpo de exemplo para cadastro de usuário comum:

```json
{"nome":"Usuário","email":"usuario@biblioteca.com","senha":"123456","perfil":"usuario"}
```

## Resultados dos testes obrigatórios

| Nº | Método | Endpoint | Resultado esperado | Status HTTP recebido |
|---:|---|---|---|---:|
| 1 | POST | `/autores` | Autor cadastrado com sucesso | `201` |
| 2 | GET | `/autores` | Lista de autores retornada | `200` |
| 3 | GET | `/autores/<id>` | Dados do autor consultado | `200` |
| 4 | PUT | `/autores/<id>` | Autor atualizado com sucesso | `200` |
| 5 | DELETE | `/autores/<id>` | Autor excluído com sucesso | `200` |
| 6 | POST | `/livros` | Livro cadastrado com autor válido | `201` |
| 7 | GET | `/livros` | Lista com livros e dados dos autores | `200` |
| 8 | PUT | `/livros/<id>` | Livro atualizado com sucesso | `200` |
| 9 | DELETE | `/livros/<id>` | Livro excluído com sucesso | `200` |
| 10 | POST | `/cadastro` | Usuário cadastrado com sucesso | `201` |
| 11 | POST | `/login` | Login realizado e JWT retornado | `200` |
| 12 | GET | `/perfil` | Perfil exibido com token válido | `200` |
| 13 | GET | `/perfil` | Acesso negado sem token | `401` |
| 14 | POST | `/livros` | Usuário comum não pode cadastrar livro | `403` |
| 15 | POST | `/livros` | Administrador cadastra livro relacionado ao autor | `201` |
| 16 | GET | `/livros/<id_inexistente>` | Registro inexistente não encontrado | `404` |
