import pytest
from sistema import Pessoa, Medico, Paciente, Consulta

def test_criar_medico():
    m = Medico('Dr. João', '111.111.111-11', 'CRM123', 'Cardiologia', 300.0)
    assert m.nome == 'Dr. João'
    assert m.crm == 'CRM123'
    assert m.valor_consulta == 300.0

def test_pessoe_e_abstrata():
    with pytest.raises(TypeError):
        Pessoa('Fulano', '000.000.000-00')

def test_paciente_comeca_sem_historico():
    p = Paciente('Maria Santos', '222.222.222-22', 'Unimed')
    assert p.historico == []

def test_adicionar_consulta_ao_historico():
    m = Medico('Dr. João', '111.111.111-11', 'CRM123', 'Cardiologia', 300.0)
    p = Paciente('Maria Santos', '222.222.222-22', 'Unimed')
    c = Consulta(m, p, '20/10/2026', '14:00')

    p.adicionar_consulta(c)

    assert len(p.historico) == 1
    assert p.historico[0] == c
