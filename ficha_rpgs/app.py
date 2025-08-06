# Importações principais do Flask
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, abort

# Importação dos modelos (entidades principais do sistema)
from models.sistema import Sistema
from models.ficha import Ficha
from models.usuario import Usuario
from models.mesa import Mesa
from models.item import Item
from models.pericia import Pericia

# Importação dos controladores (lógica de negócio separada dos modelos e das rotas)

from controllers.ficha_controller import FichaController
from controllers.sistema_controller import SistemaController
from controllers.mesa_controller import MesaController
from controllers.item_controller import ItemController
from controllers.pericia_controller import PericiaController

# Módulo responsável por gerenciar o banco de dados SQLite
from database import DatabaseManager
import sqlite3

# Inicialização do aplicativo Flask
app = Flask(__name__)
app.secret_key = 'tsi4m2opa'   # Chave para criptografia de sessões.


# Instanciando o gerenciador de banco de dados e os controladores
db = DatabaseManager()
ficha_controller = FichaController(db)
sistema_controller = SistemaController(db)
mesa_controller = MesaController(db)
item_controller = ItemController(db)
pericia_controller = PericiaController(db)

# ============================
# ROTAS PRINCIPAIS DO SISTEMA
# ============================

# Página inicial após login
@app.route('/', endpoint='home')  # Rota principal da aplicação, nomeada como 'home'
def home():
    if 'usuario_id' not in session:  # Verifica se o usuário está logado; se não, redireciona para login
        return redirect(url_for('login'))

    usuario_id = session['usuario_id']  # Obtém o ID do usuário da sessão
    fichas = ficha_controller.listar_fichas_por_usuario(usuario_id)  # Busca as fichas do usuário logado
    mesas = mesa_controller.listar_mesas()  # Busca todas as mesas ja cadastradas

    # Renderiza a página inicial passando as fichas, mesas e o ID do usuário
    return render_template('home.html', fichas=fichas, mesas=mesas, usuario_id=usuario_id)



# ========================
# AUTENTICAÇÃO DE USUÁRIO
# ========================

# Página de login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Coleta os dados enviados pelo formulário de login
        email = request.form['email']
        senha = request.form['senha']

        row = Usuario.encontrar(email, senha)
        # Se encontrou usuário com email e senha corretos, cria sessão e redireciona para a home
        if row:
            session['usuario_id'] = row['id']
            session['usuario_nome'] = row['nome']
            return redirect(url_for('home'))

        # Se não encontrou, retorna erro 401 (não autorizado)
        return "Login inválido", 401

    # Para requisições GET, retorna a página de login
    return render_template('login.html')



# Encerrar sessão
@app.route('/logout')
def logout():
    session.clear() # Limpa todos os dados da sessão, desconectando o usuário
    return redirect(url_for('login')) # Redireciona para a página de login após logout


# Recuperar senha
@app.route('/recuperar', methods=['GET', 'POST'])  
def recuperar_senha():
    if request.method == 'POST':  # Se o formulário foi enviado (método POST)
        email = request.form['email']  # Recupera o e-mail fornecido no formulário
        nova_senha = request.form['nova_senha']  # Recupera a nova senha fornecida
        result = Usuario.recuperar(nova_senha, email)
        if result:  # Se o usuário foi encontrado
            return redirect(url_for('login'))  # Redireciona para a página de login
        else:
            return "Email não encontrado", 404  # Retorna erro 404
    return render_template('recuperar_senha.html')  # Se for uma requisição GET, exibe o formulário de recuperação



# Registro
@app.route('/registrar', methods=['GET', 'POST'])
def registrar():
    if request.method == 'POST':  # Se o formulário foi enviado (requisição POST)
        nome = request.form['nome']  # Pega o nome do formulário
        email = request.form['email']  # Pega o e-mail do formulário
        senha = request.form['senha']  # Pega a senha do formulário
        if Usuario.existe_email(email):
            flash("Este e-mail já está registrado. Tente outro.", "error")
            return render_template('registro.html', nome=nome, email=email)
        Usuario.save(nome, email, senha)
        return redirect(url_for('login'))  # Redireciona o usuário para a página de login após o registro
    return render_template('registro.html')  # Se a requisição for GET, exibe o formulário de registro



# ======================
# FUNCIONALIDADE DE MESA
# ======================

# Criação de nova mesa
@app.route('/mesas/criar', methods=['GET', 'POST'])
def criar_mesa():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    sistemas = sistema_controller.listar_sistemas()

    if request.method == 'POST':
        nome = request.form['nome']
        sistema_id = int(request.form['sistema'])
        nova_mesa = Mesa(nome=nome, criador_id=session['usuario_id'], sistema_id=sistema_id)
        mesa_controller.criar_mesa(nova_mesa)
        return redirect(url_for('home'))

    return render_template('criar_mesa.html', sistemas=sistemas)


# Exibir fichas vinculadas à mesa
@app.route('/mesas/<int:mesa_id>/fichas')
def ver_fichas_na_mesa(mesa_id):
    mesa = mesa_controller.buscar_mesa_por_id(mesa_id)
    if not mesa:
        return "Mesa não encontrada", 404

    fichas_na_mesa = mesa_controller.listar_fichas_da_mesa(mesa_id)
    usuario_id = session.get('usuario_id')
    fichas_usuario = ficha_controller.listar_fichas_por_usuario(usuario_id)

    # Filtra fichas do usuário que não estão na mesa e são do mesmo sistema
    fichas_possiveis = [
        f for f in fichas_usuario
        if f.id not in [fm['id'] for fm in fichas_na_mesa]
        and f.sistema_id == mesa['sistema_id']
    ]

    # Buscar itens e pericias do sistema da mesa
    conn = db.conectar()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM item WHERE sistemaID = ?', (mesa['sistema_id'],))
    itens_sistema = cursor.fetchall()
    cursor.execute('SELECT * FROM pericia WHERE sistemaID = ?', (mesa['sistema_id'],))
    pericias_sistema = cursor.fetchall()
    conn.close()

    return render_template(
        'fichas_mesa.html',
        fichas=fichas_na_mesa,
        mesa_id=mesa_id,
        mesa_nome=mesa['nome'],
        fichas_possiveis=fichas_possiveis,
        usuario_id=usuario_id,
        criador_id=mesa['criador_id'],
        itens_sistema=itens_sistema,
        pericias_sistema=pericias_sistema
    )




# Adicionar item a uma ficha dentro da mesa (apenas o criador da mesa pode)
@app.route('/mesas/<int:mesa_id>/fichas/<int:ficha_id>/adicionar_item', methods=['POST'])
def adicionar_item_a_ficha(mesa_id, ficha_id):
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    usuario_id = session['usuario_id']
    mesa = mesa_controller.buscar_mesa_por_id(mesa_id)
    ficha = ficha_controller.buscar_por_id(ficha_id)

    if not mesa or not ficha:
        return "Mesa ou ficha não encontrada", 404

    # Apenas o criador da mesa pode adicionar itens
    if usuario_id != mesa['criador_id']:
        return "Acesso negado", 403

    item_id = int(request.form.get('item_id'))

    # Verifica se o item pertence ao sistema da mesa
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM item WHERE id = ? AND sistemaID = ?', (item_id, mesa['sistema_id']))
    item = cursor.fetchone()

    if not item:
        conn.close()
        return "Item inválido para este sistema", 400

    # Verifica se a ficha já tem esse item
    cursor.execute('SELECT * FROM fichaitem WHERE fichaID = ? AND itemID = ?', (ficha_id, item_id))
    existe = cursor.fetchone()

    if not existe:
        cursor.execute('INSERT INTO fichaitem (fichaID, itemID) VALUES (?, ?)', (ficha_id, item_id))
        conn.commit()
    conn.close()

    return redirect(url_for('ver_fichas_na_mesa', mesa_id=mesa_id))

# Adicionar pericia a uma ficha dentro da mesa (apenas o criador da mesa pode)
@app.route('/mesas/<int:mesa_id>/fichas/<int:ficha_id>/adicionar_pericia', methods=['POST'])
def adicionar_pericia_a_ficha(mesa_id, ficha_id):
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    usuario_id = session['usuario_id']
    mesa = mesa_controller.buscar_mesa_por_id(mesa_id)
    ficha = ficha_controller.buscar_por_id(ficha_id)

    if not mesa or not ficha:
        return "Mesa ou ficha não encontrada", 404

    # Apenas o criador da mesa pode adicionar itens
    if usuario_id != mesa['criador_id']:
        return "Acesso negado", 403

    pericia_id = int(request.form.get('pericia_id'))

    # Verifica se o pericia pertence ao sistema da mesa
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM pericia WHERE id = ? AND sistemaID = ?', (pericia_id, mesa['sistema_id']))
    pericia = cursor.fetchone()

    if not pericia:
        conn.close()
        return "pericia inválido para este sistema", 400

    # Verifica se a ficha já tem esse pericia
    cursor.execute('SELECT * FROM fichapericia WHERE fichaID = ? AND periciaID = ?', (ficha_id, pericia_id))
    existe = cursor.fetchone()

    if not existe:
        cursor.execute('INSERT INTO fichapericia (fichaID, periciaID) VALUES (?, ?)', (ficha_id, pericia_id))
        conn.commit()
    conn.close()

    return redirect(url_for('ver_fichas_na_mesa', mesa_id=mesa_id))


# Adicionar uma ficha à mesa
@app.route('/mesas/<int:mesa_id>/adicionar_ficha', methods=['POST'])
def adicionar_ficha_na_mesa(mesa_id):
    ficha_id = int(request.form['ficha_id'])
    mesa_controller.adicionar_ficha_em_mesa(ficha_id, mesa_id)
    return redirect(url_for('ver_fichas_na_mesa', mesa_id=mesa_id))


# Remover uma ficha da mesa (se for do próprio usuário ou criador da mesa)
@app.route('/mesas/<int:mesa_id>/fichas/<int:ficha_id>/remover', methods=['POST'])
def remover_ficha_da_mesa(mesa_id, ficha_id):
    usuario_id = session.get('usuario_id')
    ficha = ficha_controller.buscar_por_id(ficha_id)
    mesa = mesa_controller.buscar_mesa_por_id(mesa_id)
    if not ficha or not mesa:
        return "Ficha ou Mesa não encontrada", 404
    if usuario_id == ficha['usuarioID'] or usuario_id == mesa['criador_id']:
        mesa_controller.remover_ficha_de_mesa(ficha_id, mesa_id)
    return redirect(url_for('ver_fichas_na_mesa', mesa_id=mesa_id))



# Deletar mesa (apenas pelo criador)
@app.route('/mesa/<int:mesa_id>/deletar', methods=['POST'], endpoint='deletar_mesa_post')
def deletar_mesa(mesa_id):
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    mesa = mesa_controller.buscar_mesa_por_id(mesa_id)
    if not mesa or mesa['criador_id'] != session['usuario_id']:
        # bloqueia acesso
        return "Acesso negado", 403
    mesa_controller.deletar_mesa(mesa_id)
    return redirect(url_for('home'))


# ========================
# CRUD DE FICHAS DE PERSONAGEM
# ========================

# Criação de uma nova ficha, preenchendo os atributos do sistema selecionado
@app.route('/nova', methods=['GET', 'POST'])
def nova_ficha():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    sistemas = sistema_controller.listar_sistemas()
    if request.method == 'POST':
        nome = request.form['nome']
        sistema_id = int(request.form['sistema'])
        atributos_ficha = {}
        if sistema_id == 0:
            # Sistema editável: cria novo sistema e elementos
            nome_sistema = request.form['nome_sistema']
            sigla_sistema = request.form['sigla_sistema']
            elementos_sistema = {}
            i = 0
            while True:
                nome_attr = request.form.get(f'atributo_nome_{i}')
                tipo_attr = request.form.get(f'atributo_tipo_{i}')
                if not nome_attr or not tipo_attr:
                    break
                elementos_sistema[nome_attr] = tipo_attr
                i += 1

            # Verifica se o sistema já existe
            if Sistema.existe(nome_sistema, sigla_sistema):
                flash('Já existe um sistema com esse nome ou sigla.', 'error')
                return redirect(url_for('nova_ficha'))

            # Cria sistema e retorna os elementos_id gerados
            sistema_id, elementos_id = sistema_controller.criar_sistema_com_elementos(nome_sistema, sigla_sistema, elementos_sistema)

            # Captura os valores dos atributos
            for idx, elemento_id in enumerate(elementos_id):
                valor = request.form.get(f'atributo_valor_{idx}', '')
                atributos_ficha[elemento_id] = valor
        else:
            # Sistema já existente: busca os elementos do banco
            conn = db.conectar()
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT id FROM elemento WHERE sistemaID = ?', (sistema_id,))
            elementos = cursor.fetchall()
            conn.close()
            for elemento in elementos:
                campo = f'elemento_{elemento["id"]}'
                valor = request.form.get(campo)
                if valor is not None:
                    atributos_ficha[elemento["id"]] = valor
        usuario_id = session['usuario_id']
        ficha = Ficha(nome=nome, sistema_id=sistema_id, atributos=atributos_ficha, usuario_id=usuario_id)
        ficha_controller.criar_ficha(ficha)
        return redirect(url_for('home'))
    return render_template('nova_ficha.html', sistemas=sistemas)




# Visualização completa de uma ficha (inclusive seus itens)
@app.route('/ficha/<int:id>')
def ver_ficha(id):
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    ficha = ficha_controller.buscar_ficha(id)
    if int(ficha.usuario_id) != int(session['usuario_id']):
        return "Acesso negado", 403
    if ficha:
        return render_template('ver_ficha.html', ficha=ficha)
    return "Ficha não encontrada", 404




@app.route('/fichas/<int:ficha_id>/visualizar')
def ver_ficha_visualizar(ficha_id):
    usuario_id = session.get('usuario_id')

    ficha = ficha_controller.buscar_ficha(ficha_id)  # usa o método que retorna objeto Ficha com atributos
    if not ficha:
        return "Ficha não encontrada", 404

    mesas = mesa_controller.buscar_mesas_por_ficha(ficha_id)
    if not any(mesa['criador_id'] == usuario_id for mesa in mesas):
        return "Acesso não autorizado", 403

    return render_template('ficha_visualizar.html', ficha=ficha)



# Edição de uma ficha já existente
@app.route('/ficha/<int:id>/editar', methods=['GET', 'POST'])
def editar_ficha(id):
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    ficha = ficha_controller.buscar_ficha(id)
    if not ficha or int(ficha.usuario_id) != int(session['usuario_id']):
        return "Acesso negado", 403
    sistemas = sistema_controller.listar_sistemas()
    conn = db.conectar()
    cursor = conn.cursor()
    cursor.execute('SELECT id, nome, tipo FROM elemento WHERE sistemaID = ?', (ficha.sistema_id,))
    elementos = [dict(id=row[0], nome=row[1], tipo=row[2]) for row in cursor.fetchall()]
    conn.close()
    if request.method == 'POST':
        ficha.nome = request.form['nome']
        novos_atributos = {}
        for el in elementos:
            valor = request.form.get(f'elemento_{el["id"]}', '').strip()
            if el["tipo"] == "numero":
                if valor == '':
                    # Se vazio, define zero ou ignore? Aqui defini zero
                    valor = 0
                else:
                    try:
                        valor = int(valor)
                    except ValueError:
                        return "Valor inválido para o atributo '{}'.".format(el["nome"]), 400
            novos_atributos[el["id"]] = valor
        ficha.atributos = novos_atributos
        ficha_controller.atualizar_ficha(ficha)
        return redirect(url_for('ver_ficha', id=ficha.id))
    return render_template('editar_ficha.html', ficha=ficha, sistemas=sistemas, elementos=elementos)



@app.route('/ficha/<int:id>/deletar', methods=['POST'])
def deletar_ficha(id):
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    ficha = ficha_controller.buscar_ficha(id)
    if not ficha or ficha.usuario_id != session['usuario_id']:
        abort(403)  # Proibido deletar ficha de outro usuário

    ficha_controller.deletar_ficha(id)
    flash('Ficha deletada com sucesso.', 'success')
    return redirect(url_for('home'))


# =====================
# FUNCIONALIDADE DE ITENS
# =====================

# Criação de item personalizado para o sistema (com nome e descrição)
@app.route('/criar_item', methods=['GET', 'POST'])
def criar_item():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    sistemas = sistema_controller.listar_sistemas()
    if request.method == 'POST':
        nome = request.form.get('nome')
        tipo = request.form.get('tipo')
        descricao = request.form.get('descricao')
        sistema_id = request.form.get('sistema')  # seu form deve usar name="sistema" para o select
        if not nome or not tipo or not descricao or not sistema_id:
            flash("Por favor, preencha todos os campos.", "error")
            return render_template('criar_item.html', sistemas=sistemas)
        item = Item(nome=nome, tipo=tipo, descricao=descricao, sistema_id=int(sistema_id))
        item_controller.criar_item(item)
        flash("Item criado com sucesso!", "success")
        return redirect(url_for('home'))
    return render_template('criar_item.html', sistemas=sistemas)



# Remoção de um item da ficha (feito dentro de uma mesa)
@app.route('/ficha/<int:ficha_id>/remover_item/<int:item_id>', methods=['POST'])
def remover_item(ficha_id, item_id):
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    ficha = ficha_controller.buscar_ficha(ficha_id)
    if not ficha or ficha.usuario_id != session['usuario_id']:
        return "Acesso negado", 403

    ficha_controller.remover_item_da_ficha(ficha_id, item_id)
    return redirect(url_for('ver_ficha', id=ficha_id))


@app.route('/api/sistema/<int:sistema_id>/elementos')
def api_elementos_por_sistema(sistema_id):
    conn = db.conectar()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT id, nome, tipo FROM elemento WHERE sistemaID = ?', (sistema_id,))
    elementos = [dict(id=row['id'], nome=row['nome'], tipo=row['tipo']) for row in cursor.fetchall()]
    conn.close()
    return jsonify(elementos)


#  ========================
#  FUNCIONALIDADE DE PERICIA
#  ========================

# Página de pericia
@app.route('/pericia/nova', methods=['GET', 'POST'])
def nova_pericia():
    sistemas = sistema_controller.listar_sistemas()
    return render_template("criar_pericia.html", sistemas=sistemas)


# Rota que cria a pericia
@app.route('/criar_pericia', methods=['POST'])
def criar_pericia():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    sistemas = sistema_controller.listar_sistemas()
    if request.method == 'POST':
        nome = request.form.get('nome')
        tipo = request.form.get('tipo')
        descricao = request.form.get('descricao')
        sistema_id = request.form.get('sistema')
        if not nome or not tipo or not descricao or not sistema_id:
            flash("Por favor, preencha todos os campos.", "error")
            return render_template('criar_item.html', sistemas=sistemas)
        pericia = Pericia(nome=nome, tipo=tipo, descricao=descricao, sistema_id=int(sistema_id))
        pericia_controller.gerar_pericia(pericia)
        return redirect(url_for('home'))
    return render_template('criar_pericia.html', sistemas=sistemas)


@app.route('/ficha/<int:ficha_id>/remover_pericia/<int:pericia_id>', methods=['POST'])
def remover_pericia(ficha_id, pericia_id):
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    ficha = ficha_controller.buscar_ficha(ficha_id)
    if not ficha or ficha.usuario_id != session['usuario_id']:
        return "Acesso negado", 403

    ficha_controller.remover_pericia_da_ficha(ficha_id, pericia_id)
    return redirect(url_for('ver_ficha', id=ficha_id))



# ========================
# EXECUÇÃO DO APP
# ========================

if __name__ == '__main__':
    db.criar_tabelas()

    # Adiciona sistemas predefinidos se ainda não existirem
    sistemas_existentes = sistema_controller.listar_sistemas()

    app.run(debug=True)
