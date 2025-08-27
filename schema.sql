-- Apaga a tabela se ela já existir, para podermos rodar o script várias vezes sem erro
DROP TABLE IF EXISTS ordens;

-- Cria a tabela 'ordens' com as colunas que precisamos
CREATE TABLE ordens (
    id INTEGER PRIMARY KEY AUTOINCREMENT, -- Um ID numérico que se auto-incrementa
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, -- Data e hora da criação
    placa TEXT NOT NULL, -- A placa do veículo (texto, obrigatório)
    setor TEXT NOT NULL, -- O setor atual (texto, obrigatório)
    status TEXT NOT NULL -- O status atual (texto, obrigatório)
);
