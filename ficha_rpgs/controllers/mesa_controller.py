from models.mesa import Mesa

class MesaController:
    def __init__(self, db):
        self.db = db

    def criar_mesa(self, mesa):
        Mesa.save(mesa.nome, mesa.criador_id, mesa.sistema_id)

    def listar_mesas(self):
        return Mesa.listar(self.db)


    def adicionar_ficha_em_mesa(self, ficha_id, mesa_id):
        Mesa.vincular(ficha_id, mesa_id)


    def remover_ficha_de_mesa(self, ficha_id, mesa_id):
        Mesa.retirar(ficha_id, mesa_id)


    def listar_fichas_da_mesa(self, mesa_id):
        fichas = Mesa.selecionar_fichas_mesa(mesa_id)
        return fichas
    
    def buscar_mesa_por_id(self, mesa_id):
        return Mesa.buscar_usuario(mesa_id)


    def buscar_mesas_por_ficha(self, ficha_id):
        return Mesa.buscar_fichas(ficha_id)
    

    def deletar_mesa(self, mesa_id):
        Mesa.delete(mesa_id)
