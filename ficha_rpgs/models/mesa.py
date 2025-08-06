from models.item import Item
from models.pericia import Pericia
from sqlite3 import Row
from database import DatabaseManager
db = DatabaseManager ()


class Mesa(Item):
    tabela = 'mesa'
    coluna1 = "nome"
    coluna2 = "criadorID"
    coluna3 = "sistemaID"

    def __init__(self, id=None, nome="", criador_id=None, sistema_id=None):
        self.id = id
        self.nome = nome
        self.criador_id = criador_id
        self.sistema_id = sistema_id

    @staticmethod
    def from_row(row):
        return Mesa(
            id=row["id"],
            nome=row["nome"],
            criador_id=row["criador_id"],
            sistema_id=row["sistema_id"]
        )
    
    @classmethod
    def save(cls, nome, criadorID, sistema_id):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'''
            INSERT INTO {cls.tabela} ({cls.coluna1}, {cls.coluna2}, {cls.coluna3})
            VALUES (?, ?, ?)
        ''', (nome, criadorID, sistema_id))
        conn.commit()
        conn.close()

    @staticmethod
    def listar(db):
        conn = db.conectar()
        conn.row_factory = Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT mesa.id, mesa.nome, mesa.criadorID, usuario.nome AS criador_nome, sistema.nome AS sistema_nome
            FROM mesa
            JOIN usuario ON mesa.criadorID = usuario.id
            JOIN sistema ON mesa.sistemaID = sistema.id
        ''')
        mesas = cursor.fetchall()
        conn.close()
        return mesas
    
    @staticmethod
    def selecionar_fichas_mesa(mesa_id):
        conn = db.conectar()
        conn.row_factory = Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ficha.* FROM ficha
            JOIN fichamesa ON ficha.id = fichamesa.fichaID
            WHERE fichamesa.mesaID = ?
        ''', (mesa_id,))
        fichas = []
        for row in cursor.fetchall():
            ficha_dict = dict(row)
            itens = Item.select_pra_mesa(ficha_dict)
            ficha_dict['itens'] = itens
            pericias = Pericia.select_pra_mesa(ficha_dict)
            ficha_dict['pericias'] = pericias
            fichas.append(ficha_dict)
        conn.close()
        return fichas
    
    def buscar_fichas(ficha_id):
        conn = db.conectar()
        conn.row_factory = Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT mesa.id, mesa.nome, mesa.criadorID AS criador_id
            FROM mesa
            JOIN fichamesa ON mesa.id = fichamesa.mesaID
            WHERE fichamesa.fichaID = ?
        ''', (ficha_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def buscar_usuario(mesa_id):
        conn = db.conectar()
        conn.row_factory = Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, nome, criadorID AS criador_id, sistemaID AS sistema_id
            FROM mesa
            WHERE id = ?
        ''', (mesa_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None