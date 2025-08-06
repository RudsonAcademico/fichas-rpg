from database import DatabaseManager
from models.base import BaseModel
from models.ficha import Ficha

db = DatabaseManager()

class Atributo(BaseModel):
    tabela = "atributo"
    coluna1 = "fichaID"
    coluna2 = "elementoID"
    coluna3 = "valor"

    @classmethod
    def delete(cls, ficha_id):
        if not ficha_id:
            raise ValueError("ID da ficha necessário para deletar os atributos.")
        
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'DELETE FROM {cls.tabela} WHERE fichaID = ?', (ficha_id,))
        conn.commit()
        conn.close()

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
    
    def listar_atributos(rows):
        conn = db.conectar()
        cursor = conn.cursor()
        fichas = []
        for row in rows:
            ficha_id = row['id']

            # Pega os atributos relacionados à ficha
            cursor.execute('SELECT elementoID, valor FROM atributo WHERE fichaID = ?', (ficha_id,))
            atributos = {r['elementoID']: r['valor'] for r in cursor.fetchall()}

            ficha = Ficha(
                id=row['id'],
                nome=row['nome'],
                sistema_id=row['sistemaID'],
                atributos=atributos,
                usuario_id=row['usuarioID']
            )
            ficha.sistema_nome = row['sistema_nome']
            ficha.sistema_sigla = row['sistema_sigla']
            fichas.append(ficha)

        conn.close()
        return fichas