from models.base import BaseModel
from database import DatabaseManager
db = DatabaseManager ()

class Sistema(BaseModel):
    tabela = 'sistema'
    coluna1 = 'nome'
    coluna2 = 'sigla'
    def __init__(self, id=None, nome="", sigla=""):
        self.id = id
        self.nome = nome
        self.sigla = sigla

    @classmethod
    def existe(cls, nome, sigla):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'''
            SELECT * FROM {cls.tabela} WHERE {cls.coluna1} = ? OR {cls.coluna2} = ?
        ''', (nome, sigla))
        existe = cursor.fetchone() is not None
        conn.close()
        return existe

    @classmethod
    def listar(cls):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'SELECT * FROM {cls.tabela}')
        rows = cursor.fetchall()
        conn.close()
        return [Sistema(id=row['id'], nome=row['nome'], sigla=row['sigla']) for row in rows]

    @classmethod
    def save(cls, x, y):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'''
                INSERT INTO {cls.tabela} ({cls.coluna1},{cls.coluna2})
                VALUES (?, ?)
            ''', (x, y))
        lastrow = cursor.lastrowid
        conn.commit()
        conn.close()

        return lastrow
    
    