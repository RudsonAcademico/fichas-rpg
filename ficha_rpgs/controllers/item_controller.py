from models.item import Item

class ItemController:
    def __init__(self, db):
        self.db = db

    def criar_item(self, item):
        Item.save(item.nome, item.tipo, item.descricao, item.sistema_id)

    def listar_itens_por_sistema(self, sistema_id):
        Item.itens_por_sitema(sistema_id)