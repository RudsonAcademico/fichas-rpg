import sqlite3

class DatabaseManager:
    def __init__(self, db_path='db.sqlite'):
        self.db_path = db_path

    def conectar(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def criar_tabelas(self):
        conn = self.conectar()
        cursor = conn.cursor()

        # Tabela sistema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sistema (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                sigla TEXT NOT NULL UNIQUE
            );
        ''')

        # Tabela elemento
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS elemento (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL,
                sistemaID INT,
                FOREIGN KEY (sistemaID) REFERENCES sistema(id)
            );
        ''')

        # Tabela usuario
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome VARCHAR(50) NOT NULL,
                login TEXT NOT NULL UNIQUE,
                senha TEXT NOT NULL
            );
        ''')

        # Tabela mesa
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mesa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome VARCHAR(50) NOT NULL,
                criadorID INT,
                sistemaID INT,
                FOREIGN KEY (criadorID) REFERENCES usuario(id),
                FOREIGN KEY (sistemaID) REFERENCES sistema(id)
            );
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fichamesa (
                fichaID INT,
                mesaID INT,
                PRIMARY KEY (fichaID, mesaID),
                FOREIGN KEY (mesaID) REFERENCES mesa(id) ON DELETE CASCADE,
                FOREIGN KEY (fichaID) REFERENCES ficha(id) ON DELETE CASCADE,
                UNIQUE (mesaID, fichaID)
            );
        ''')


        # Tabela item
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS item (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome VARCHAR(50) NOT NULL,
                tipo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                sistemaID INTEGER,
                FOREIGN KEY (sistemaID) REFERENCES sistema(id)
            );
        ''')

        # Tabela pericia
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pericia (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome VARCHAR(50) NOT NULL,
                tipo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                sistemaID INTEGER,
                FOREIGN KEY (sistemaID) REFERENCES sistema(id)
            );
        ''')

        # Tabela ficha
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ficha (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome VARCHAR(50) NOT NULL,
                sistemaID INTEGER,
                usuarioID INTEGER,
                FOREIGN KEY (sistemaID) REFERENCES sistema(id),
                FOREIGN KEY (usuarioID) REFERENCES usuario(id)
            );
        ''')

        # Tabela atributo
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS atributo (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                valor TEXT,
                fichaID INT,
                elementoID INT,
                FOREIGN KEY (fichaID) REFERENCES ficha(id),
                FOREIGN KEY (elementoID) REFERENCES elemento(id)
            );
        ''')

        # Tabela fichaitem
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fichaitem (
                fichaID INTEGER,
                itemID INTEGER,
                FOREIGN KEY (fichaID) REFERENCES ficha(id),
                FOREIGN KEY (itemID) REFERENCES item(id)
            );
        ''')

        # Tabela fichapericia
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fichapericia (
                fichaID INTEGER,
                periciaID INTEGER,
                FOREIGN KEY (fichaID) REFERENCES ficha(id),
                FOREIGN KEY (periciaID) REFERENCES pericia(id)
            );
        ''')

        conn.commit()
        conn.close()
