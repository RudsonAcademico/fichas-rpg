from database import DatabaseManager
db = DatabaseManager ()

class BaseModel:
    tabela = None
    coluna1 = None
    coluna2 = None
    coluna3 = None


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
    def delete(cls, id):
        if not id:
            raise ValueError("Objeto precisa ter um ID para ser deletado.")

        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute(f'DELETE FROM {cls.tabela} WHERE id = ?', (id,))
        conn.commit()
        conn.close()
