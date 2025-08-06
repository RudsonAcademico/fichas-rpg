from models.ficha import Ficha
from models.atributo import Atributo
from models.elemento import Elemento
from models.item import Item
from models.pericia import Pericia

class FichaController:
    def __init__(self, db):
        self.db = db

    def criar_ficha(self, ficha):
        ficha_id = Ficha.save(ficha.nome, ficha.sistema_id, ficha.usuario_id)

        # Cria os atributos ligados à ficha
        for elementoID, valor in ficha.atributos.items():
            Atributo.save(ficha_id, elementoID, valor)

    def buscar_ficha(self, ficha_id):
        row = Ficha.selecionar_com_sistema(ficha_id)

        if not row:
            return None

        atributos = Elemento.selecionar_com_ficha(ficha_id)
        inventario = Item.inventario(ficha_id)
        pericia = Pericia.inventario(ficha_id)

        return Ficha(
            id=row['id'],
            nome=row['nome'],
            sistema_id=row['sistemaID'],
            atributos=atributos,
            usuario_id=row['usuarioID'],
            sistema_nome=row['sistema_nome'],
            inventario=inventario,
            pericia=pericia
        )

    def listar_fichas_por_usuario(self, usuario_id):
        rows = Ficha.ficha_usuario(usuario_id)
        fichas = Atributo.listar_atributos(rows)
        return fichas

    def atualizar_ficha(self, ficha):
        Ficha.atualizar(ficha.nome, ficha.sistema_id, ficha.id)
        # Remove atributos antigos
        Atributo.delete(ficha.id)
        Elemento.atualizar(ficha)


    def deletar_ficha(self, ficha_id):
        Atributo.delete(ficha_id)
        Ficha.delete(ficha_id)
    
    def remover_item_da_ficha(self, ficha_id, item_id):
        Item.retirar(ficha_id, item_id)

    def remover_pericia_da_ficha(self, ficha_id, pericia_id):
        Pericia.retirar(ficha_id, pericia_id)

    def buscar_por_id(self, ficha_id):
        return Ficha.buscar_por_id(ficha_id)

