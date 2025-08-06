from models.base import BaseModel
from sqlite3 import Row
from database import DatabaseManager
db = DatabaseManager ()

class Item(BaseModel):
    tabela = 'item'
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

    @classmethod
    def vincular(cls, ficha_id, id):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'''
            INSERT INTO ficha{cls.tabela} (fichaID, {cls.tabela}ID)
            VALUES (?, ?)
        ''', (ficha_id, id))
        conn.commit()
        conn.close()

    @classmethod
    def retirar(cls, ficha_id, item_id):
        conn = db.conectar()
        cursor = conn.cursor()

        cursor.execute(f'''
            DELETE FROM ficha{cls.tabela}
            WHERE fichaID = ? AND {cls.tabela}ID = ?
        ''', (ficha_id, item_id))

        conn.commit()
        conn.close()

    @staticmethod
    def itens_por_sitema(sistema_id):
        conn = db.conectar()
        conn.row_factory = Row
        cursor = conn.cursor()
        cursor.execute(f'SELECT * FROM item WHERE sistemaID = ?', (sistema_id,))
        rows = cursor.fetchall()
        conn.close()
        return [Item(id=row['id'], nome=row['nome'], tipo=row['tipo'], descricao=row['descricao'], sistema_id=row['sistemaID']) for row in rows]
    

    @classmethod
    def inventario(cls, ficha_id):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'''
            SELECT *
            FROM ficha{cls.tabela} fi
            JOIN {cls.tabela} i ON fi.{cls.tabela}ID = i.id
            WHERE fi.fichaID = ?
        ''', (ficha_id,))
        inventario = [dict(id=r['id'], nome=r['nome'], tipo=r['tipo'], descricao=r['descricao']) for r in cursor.fetchall()]
        conn.close()

        return inventario
    
    @classmethod
    def select_pra_mesa(cls, ficha_dict):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'''
                SELECT {cls.tabela}.*
                FROM {cls.tabela}
                JOIN ficha{cls.tabela} ON {cls.tabela}.id = ficha{cls.tabela}.{cls.tabela}ID
                WHERE ficha{cls.tabela}.fichaID = ?
            ''', (ficha_dict['id'],))
        if cls.tabela == 'item':
            itens = [dict(item) for item in cursor.fetchall()]
            conn.close()
            return itens
        else: 
            pericias = [dict(pericia) for pericia in cursor.fetchall()]
            conn.close()
            return pericias