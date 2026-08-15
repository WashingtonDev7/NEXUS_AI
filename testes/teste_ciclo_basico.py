"""Teste rápido do ciclo principal (sem precisar de Ollama para a parte de memória)."""

from cerebro.pensamento import PensamentoNexus
from cerebro.planejador import PlanejadorNexus
from cerebro.estado import EstadoPensamento


def teste_pensamento_e_plano():
    p = PensamentoNexus("Pesquisar a versão atual do Python")
    estado = p.analisar()

    assert estado.intencao == "pesquisa"
    assert estado.objetivo is not None

    planejador = PlanejadorNexus()
    estado = planejador.criar_plano(estado)

    assert len(estado.plano) > 0
    print("✓ Pensamento e Planejador OK")
    estado.mostrar()


def teste_memoria_guardar_e_buscar():
    from memoria.memoria import guardar_informacao, buscar_aproximado

    guardar_informacao("Qual meu nome?", "Washington Toscano")
    resultado = buscar_aproximado("Qual meu nome?")
    assert "Washington" in resultado
    print("✓ Memória OK:", resultado)


if __name__ == "__main__":
    teste_pensamento_e_plano()
    teste_memoria_guardar_e_buscar()
    print("\nTodos os testes básicos passaram!")
