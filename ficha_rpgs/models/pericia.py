from models.item import Item
from database import DatabaseManager
db = DatabaseManager ()

class Pericia(Item):
    tabela = 'pericia'
    coluna1 = 'nome'
    coluna2 = 'tipo'
    coluna3 = 'descricao'

    def __init__(self, id=None, nome="", tipo="", descricao="", sistema_id=None):
        self.id = id
        self.nome = nome
        self.tipo = tipo
        self.descricao = descricao
        self.sistema_id = sistema_id

    @classmethod
    def save(cls, nome, tipo, descricao, sistema_id):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'''
            INSERT INTO {cls.tabela} ({cls.coluna1}, {cls.coluna2}, {cls.coluna3}, sistemaID)
            VALUES (?, ?, ?, ?)
        ''', (nome, tipo, descricao, sistema_id))
        conn.commit()
        conn.close()


    @staticmethod
    def listar_por_sistema(sistema_id):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM pericia WHERE sistemaID = ?', (sistema_id,))
        resultado = cursor.fetchall()
        conn.close()
        return resultado

    @staticmethod
    def listar_por_ficha(ficha_id):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.*
            FROM pericia p
            JOIN fichapericia fp ON p.id = fp.periciaID
            WHERE fp.fichaID = ?
        ''', (ficha_id,))
        resultado = cursor.fetchall()
        conn.close()
        return resultado