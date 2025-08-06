import sqlite3

def seed():
    conn = sqlite3.connect('db.sqlite')  # Ajuste se seu DB estiver em outro caminho
    cursor = conn.cursor()

    # Insere os usuários
    cursor.execute("INSERT INTO usuario (nome, login, senha) VALUES (?, ?, ?)", ('Mamede', 'mdx@mamade', '1234'))
    cursor.execute("INSERT INTO usuario (nome, login, senha) VALUES (?, ?, ?)", ('Rams', 'rams@rams', '1234'))

    conn.commit()
    conn.close()
    print("Usuários inseridos com sucesso.")

if __name__ == '__main__':
    seed()
