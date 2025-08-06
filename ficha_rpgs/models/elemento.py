from models.base import BaseModel
from models.atributo import Atributo
from database import DatabaseManager
db = DatabaseManager ()

class Elemento(BaseModel):
    tabela = "elemento"
    coluna1 = "sistemaID"
    coluna2 = "nome"
    coluna3 = "tipo"

    @classmethod
    def save(cls, x, y, z):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'''
                INSERT INTO {cls.tabela} ({cls.coluna1},{cls.coluna2},{cls.coluna3})
                VALUES (?, ?, ?)
            ''', (x, y, z))
        last_row = cursor.lastrowid
        conn.commit()
        conn.close()
        return last_row

    @classmethod
    def criar(cls, sistema_id, elementos):
        elementos_id = []
        # Insere os elementos do sistema na tabela elemento
        for nome_attr, tipo_attr in elementos.items():
            elementos_id.append(Elemento.save(sistema_id, nome_attr.title(), tipo_attr))
        return elementos_id

    @staticmethod
    def atualizar(ficha):
        conn = db.conectar()
        cursor = conn.cursor()
        if ficha.id:
            ficha_id = ficha.id
        else:
            ficha_id = cursor.lastrowid
        for elemento_id, valor in ficha.atributos.items():
            Atributo.save(ficha_id, elemento_id, valor)

        conn.commit()
        conn.close()

    @staticmethod
    def selecionar_com_ficha(ficha_id):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT e.nome AS nome_elemento, a.valor
            FROM atributo a
            JOIN elemento e ON a.elementoID = e.id
            WHERE a.fichaID = ?
        ''', (ficha_id,))
        atributos = {r['nome_elemento']: r['valor'] for r in cursor.fetchall()}

        conn.close()
        return atributos