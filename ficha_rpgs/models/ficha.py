from models.base import BaseModel
from sqlite3 import Row
import json
from database import DatabaseManager
db = DatabaseManager ()

class Ficha(BaseModel):
    tabela = 'ficha'
    coluna1 = 'nome'
    coluna2 = 'sistemaID'
    coluna3 = 'usuarioID'
    def __init__(self,id=None, nome="", sistema_id=0, atributos=None, usuario_id=None, sistema_nome=None, inventario=None, pericia=None):
        super().__init__()
        self.id = id
        self.nome = nome
        self.sistema_id = sistema_id
        self.atributos = atributos or {}
        self.usuario_id = usuario_id
        self.sistema_nome = sistema_nome
        self.inventario = inventario or []
        self.pericia = pericia or []

    @classmethod
    def delete(cls, id):
        if not id:
            raise ValueError("Objeto precisa ter um ID para ser deletado.")

        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'DELETE FROM {cls.tabela} WHERE id = ?', (id,))
        conn.commit()
        conn.close()

    @staticmethod
    def from_row(row):
        return Ficha(
            id=row["id"],
            nome=row["nome"],
            sistema_id=row["sistemaID"],
            atributos=json.loads(row["atributos"]) if "atributos" in row else {},
            usuario_id=row["usuarioID"] if "usuarioID" in row else None
        )

    def to_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "sistema_id": self.sistema_id,
            "usuario_id": self.usuario_id,
            "atributos": self.atributos,
        }

    @staticmethod
    def atualizar(nome, sistemaID, fichaID):
        conn = db.conectar()
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE ficha
            SET nome = ?, sistemaID = ?
            WHERE id = ?
        ''', (nome, sistemaID, fichaID))

        conn.commit()
        conn.close()

    @staticmethod
    def selecionar_com_sistema(ficha_id):
        conn = db.conectar()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT f.*, s.nome AS sistema_nome
            FROM ficha f
            JOIN sistema s ON f.sistemaID = s.id
            WHERE f.id = ?
        ''', (ficha_id,))
        row = cursor.fetchone()
        conn.close()
        return row
    
    @staticmethod
    def ficha_usuario(usuario_id):
        conn = db.conectar()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT ficha.*, sistema.nome AS sistema_nome, sistema.sigla AS sistema_sigla
            FROM ficha
            JOIN sistema ON ficha.sistemaID = sistema.id
            WHERE ficha.usuarioID = ?
        ''', (usuario_id,))
        rows = cursor.fetchall()
        conn.close()
        return rows
    

    @staticmethod
    def buscar_por_id(ficha_id):
        conn = db.conectar()
        conn.row_factory = Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM ficha WHERE id = ?', (ficha_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None