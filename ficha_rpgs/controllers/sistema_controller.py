from models.sistema import Sistema
from models.elemento import Elemento

class SistemaController:
    def __init__(self, db):
        self.db = db

    def listar_sistemas(self):
        sistema = Sistema.listar()
        return sistema

    def criar_sistema_com_elementos(self, nome, sigla, elementos):
        sistema_id = Sistema.save(nome, sigla)
        elementos_id = Elemento.criar(sistema_id,elementos)

        return sistema_id, elementos_id
