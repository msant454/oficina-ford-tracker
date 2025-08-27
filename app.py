import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Função para conectar ao banco de dados
def get_db_connection():
    conn = sqlite3.connect('oficina.db')
    # Isso faz com que os resultados venham como dicionários, o que é muito mais fácil de usar
    conn.row_factory = sqlite3.Row
    return conn

# ROTA PRINCIPAL - AGORA ELA CALCULA OS RESUMOS ANTES DE RENDERIZAR
@app.route('/')
def pagina_inicial():
    conn = get_db_connection()
    # Pega todas as ordens da tabela que NÃO estão com status 'Finalizado'
    ordens = conn.execute("SELECT * FROM ordens WHERE status != 'Finalizado' ORDER BY timestamp DESC").fetchall()
    conn.close()

    # --- INÍCIO DO CÁLCULO DOS RESUMOS ---

    # 1. Prepara os dicionários para guardar as contagens
    resumo_setor = {}
    resumo_status = {}

    # 2. Percorre cada OS que veio do banco de dados
    for os in ordens:
        # Contagem por Setor
        setor = os['setor']
        resumo_setor[setor] = resumo_setor.get(setor, 0) + 1

        # Contagem por Status
        status = os['status']
        resumo_status[status] = resumo_status.get(status, 0) + 1

    # --- FIM DO CÁLCULO DOS RESUMOS ---

    # Agora, passamos TRÊS variáveis para o template:
    # 1. A lista de OSs para a tabela de alertas
    # 2. O dicionário com o resumo por setor
    # 3. O dicionário com o resumo por status
    return render_template('index.html', 
                           lista_de_oss=ordens, 
                           resumo_setor=resumo_setor, 
                           resumo_status=resumo_status)


# ROTA PARA CRIAR OS - AGORA ELA SALVA NO BANCO DE DADOS
@app.route('/criar_os', methods=['POST'])
def criar_os():
    placa = request.form['placa']
    setor = request.form['setor']
    
    conn = get_db_connection()
    # Insere uma nova linha na tabela 'ordens'
    conn.execute('INSERT INTO ordens (placa, setor, status) VALUES (?, ?, ?)',
                 (placa, setor, 'Em Andamento')) # Status padrão inicial
    conn.commit() # Salva (persiste) a alteração
    conn.close()
    
    return redirect(url_for('pagina_inicial'))


# ROTA PARA ATUALIZAR O STATUS - ELA MODIFICA UM DADO EXISTENTE
@app.route('/atualizar_status', methods=['POST'])
def atualizar_status():
    os_id = request.form['os_id']
    novo_status = request.form['novo_status']

    conn = get_db_connection()
    # O comando UPDATE modifica uma linha existente
    # A cláusula WHERE é crucial para garantir que estamos atualizando a OS correta
    conn.execute('UPDATE ordens SET status = ? WHERE id = ?',
                 (novo_status, os_id))
    conn.commit()
    conn.close()

    return redirect(url_for('pagina_inicial'))


# ROTA PARA BUSCAR UMA OS ESPECÍFICA PELA PLACA
# A sintaxe <placa> na URL cria uma variável que é passada para a função
@app.route('/buscar/<placa>')
def buscar_por_placa(placa):
    conn = get_db_connection()
    # Usamos a cláusula WHERE para encontrar a OS com a placa fornecida
    # fetchone() pega apenas o primeiro resultado encontrado
    os_encontrada = conn.execute('SELECT * FROM ordens WHERE placa = ?', (placa,)).fetchone()
    conn.close()

    # Renderiza uma NOVA PÁGINA HTML, mostrando apenas os detalhes da OS encontrada
    return render_template('detalhes_os.html', os=os_encontrada)

# ROTA PARA A PÁGINA DE HISTÓRICO E BUSCA NO HISTÓRICO
@app.route('/historico')
def pagina_historico():
    # Pega o termo de busca da URL (ex: /historico?q=ABC-1234)
    query = request.args.get('q', '')
    
    conn = get_db_connection()
    
    if query:
        # Se houver uma busca, modifica a consulta SQL para filtrar por placa ou ID
        # O operador 'LIKE' com '%' permite buscar por partes de um texto
        search_term = f"%{query}%"
        finalizadas = conn.execute(
            "SELECT * FROM ordens WHERE status = 'Finalizado' AND (placa LIKE ? OR id LIKE ?) ORDER BY timestamp DESC",
            (search_term, search_term)
        ).fetchall()
    else:
        # Se não houver busca, pega todos os registros finalizados
        finalizadas = conn.execute(
            "SELECT * FROM ordens WHERE status = 'Finalizado' ORDER BY timestamp DESC"
        ).fetchall()
        
    conn.close()
    
    # Renderiza a nova página de histórico, passando a lista de OSs e o termo de busca
    return render_template('historico.html', lista_finalizadas=finalizadas, search_query=query)



if __name__ == '__main__':
    app.run(debug=True)
