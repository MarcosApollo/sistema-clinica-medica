import sqlite3
from flask import Flask, jsonify, request
from banco import create_tables, listar_medicos, listar_pacientes, salvar_medico, salvar_paciente, listar_consultas, inserir_consulta, buscar_id_por_cpf, medico_ocupado, paciente_ocupado
from sistema import Medico, Paciente

app = Flask(__name__)
create_tables()


@app.route('/')
def inicio():
    return 'Olá, clínica!'


@app.route('/sobre')
def sobre():
    return 'Sistema de Clínica Médica feito por Marcos'


@app.route('/medicos')
def medicos():
    lista = []
    for m in listar_medicos():
        lista.append({
            'id': m[0],
            'nome': m[1],
            'cpf': m[2],
            'crm': m[3],
            'especialidade': m[4],
            'valor_consulta': m[5]
        })
    return jsonify(lista)

@app.route('/pacientes')
def pacientes():
    lista = []
    for p in listar_pacientes():
        lista.append({
            'id': p[0],
            'nome': p[1],
            'cpf': p[2],
            'data_nascimento': p[3]
        })
    return jsonify(lista)

@app.route('/consultas')
def consultas():
    lista =[]
    for c in listar_consultas():
        lista.append({
            'id': c[0],
            'medico': c[1],
            'paciente': c[2],
            'data': c[3],
            'hora': c[4]
        })
    return jsonify(lista)

# ------------------------------ Separação de partes ------------------------------

@app.route('/medicos', methods=['POST'])
def criar_medico():
    dados = request.get_json()

    campos = ['nome', 'cpf', 'crm', 'especialidade', 'valor_consulta']
    for campo in campos:
        return jsonify({'erro': f"Campo '{campo}' é obrigatório"}), 400

    medico = Medico(dados['nome'], dados['cpf'], dados['crm'], dados['especialidade'], dados['valor_consulta'])

    try:
        salvar_medico(medico)
    except sqlite3.IntegrityErro:
        return jsonify({'erro': 'já existe um medico com essse CPF'}), 409

    return jsonify({'mensagem': 'Médico cadastrado!'}), 201

@app.route('/pacientes', methods=['POST'])
def criar_pacientes():
    dados = request.get_json()

    campos = ['nome', 'cpf', 'plano']
    for campo in campos:
        if campo not in dados:
            return jsonify({'erro': f"Campo '{campo}' é obrigatório"}), 400

    paciente = Paciente(dados['nome'], dados['cpf'], dados['plano'])

    try:
        salvar_paciente(paciente)
    except sqlite3.IntegrityError:
        return jsonify({'erro': 'já existe um paciente com esse CPF'}), 409

    return jsonify({'mensagem': 'Paciente cadastrado!'}), 201

@app.route('/consultas', methods=['POST'])
def criar_consultas():
    dados = request.get_json()

    campos = ['cpf_medico', 'cpf_paciente', 'data', 'hora']
    for campo in campos:
        if campo not in dados:
            return jsonify({'erro': f"Campo '{campo}' é obrigatório"}), 400

    id_medico = buscar_id_por_cpf('medicos', dados['cpf_medico'])
    id_paciente = buscar_id_por_cpf('pacientes', dados['cpf_paciente'])

    if id_medico is None:
        return jsonify({'erro': 'Médico não encontrado'}),404
    if id_paciente is None:
        return jsonify({'erro': 'Paciente não encontrado'}),404
    if medico_ocupado(id_medico, dados['data'], dados['hora']):
        return jsonify({'erro': 'O médico ja tem consulta nesse horário'}), 409
    if paciente_ocupado(id_paciente, dados['data'], dados['hora']):
        return jsonify({'erro': 'O paciente ja tem consulta nesse horário'}),

    inserir_consulta(id_medico, id_paciente, dados['data'], dados['hora'])
    return jsonify({'mensagem': 'consulta agendada!'}), 201

if __name__ == '__main__':
    app.run(debug=True)