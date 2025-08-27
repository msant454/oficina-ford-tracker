import sqlite3

# Conecta ao banco de dados (cria o arquivo se ele não existir)
connection = sqlite3.connect('oficina.db')

# Abre o arquivo schema.sql para ler os comandos de criação da tabela
with open('schema.sql') as f:
    connection.executescript(f.read())

# Cria um "cursor" para executar comandos
cur = connection.cursor()

# (Opcional) Insere os dois dados iniciais para a tabela não começar vazia
cur.execute("INSERT INTO ordens (placa, setor, status) VALUES (?, ?, ?)",
            ('XYZ-9876', 'Funilaria', 'Aguardando Peça')
            )

cur.execute("INSERT INTO ordens (placa, setor, status) VALUES (?, ?, ?)",
            ('JKL-5566', 'Elétrica', 'Em Andamento')
            )

# Salva as alterações (commit) e fecha a conexão
connection.commit()
connection.close()
