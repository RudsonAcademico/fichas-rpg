from models.pericia import Pericia


class PericiaController:
    def __init__(self, db):
        self.db = db

    def gerar_pericia(self, pericia):
        Pericia.save(pericia.nome, pericia.tipo, pericia.descricao, pericia.sistema_id)

    def listar_pericias_sistema(self, sistema_id):
        return Pericia.listar_por_sistema(sistema_id)

    def adicionar_pericia_a_ficha(self, ficha_id, pericia_id):
        Pericia.vincular(ficha_id, pericia_id)

    def listar_pericias_ficha(self, ficha_id):
        return Pericia.listar_por_ficha(ficha_id)

