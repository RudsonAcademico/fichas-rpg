# Sistema de Gerenciamento de Fichas de RPG

Este projeto é um sistema web desenvolvido com **Python (Flask)** que permite aos usuários **criar, editar e visualizar fichas de RPG** de forma personalizada, com suporte a elementos e sistemas diversos.

## 📌 Funcionalidades Principais

- Cadastro e login de usuários
- Criação de fichas de RPG personalizadas
- Edição e visualização de fichas
- Associação das fichas a sistemas específicos de RPG
- Uso de elementos customizáveis (atributos numéricos, textos, etc.)
- Validação de dados na edição de fichas
- Controle de acesso por sessão

## 🛠️ Tecnologias Utilizadas

- Python 3.x
- Flask
- SQLite
- HTML (Jinja2 Templates)
- CSS (opcional/personalizável)

## 📂 Estrutura do Projeto

```bash
project/
│
├── app.py                   # Arquivo principal com rotas Flask
├── database.py              # Gerenciador de conexão com SQLite
├── controllers/             # Lógica de controle (ex: ficha_controller.py)
├── models/                  # Modelos de dados (ex: Ficha, Sistema, Usuario)
├── templates/               # Templates HTML (Jinja2)
├── static/                  # Arquivos estáticos (CSS, imagens, JS, etc.)
└── README.md                # Documentação do projeto
