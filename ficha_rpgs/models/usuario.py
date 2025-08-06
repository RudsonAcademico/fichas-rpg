from models.base import BaseModel
from database import DatabaseManager
db = DatabaseManager ()

class Usuario(BaseModel):
    tabela = 'usuario'
    coluna1 = 'nome'
    coluna2 = 'login'
    coluna3 = 'senha'
    def __init__(self, id=None, nome="", email=""):
        self.id = id
        self.nome = nome
        self.email = email

    @staticmethod
    def existe_email(email):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute('SELECT 1 FROM usuario WHERE login = ?', (email,))
        resultado = cursor.fetchone()
        conn.close()
        return resultado is not None


    @staticmethod
    def recuperar(nova_senha, email):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM usuario WHERE login = ?', (email,))
        usuario = cursor.fetchone()

        if usuario:
            cursor.execute('UPDATE usuario SET senha = ? WHERE login = ?', (nova_senha, email))
            conn.commit() 
            conn.close()
            return True 
        else: 
            conn.close()
            return False
        
    
    @staticmethod
    def encontrar(email, senha):
        conn = db.conectar()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM usuario WHERE login = ? AND senha = ?', (email, senha))
        row = cursor.fetchone()
        conn.close()

        return row