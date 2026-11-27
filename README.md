# Método de Euler e Runge-Kutta

Apresentação final da disciplina **ECOM036 – Métodos Numéricos** do curso de **Engenharia de Computação da UFAL**.

**Equipe:** Caio Anjos, Matheus Pedro, Pedro Giló e Thiago Laurentino.

O trabalho compara os métodos de **Euler**, **Heun (RK2)** e **Runge-Kutta de 4ª ordem (RK4)** na solução de EDOs.
Primeiro com exemplos didáticos, depois em dois problemas:

- **Circuito RLC série:** tem solução exata, que serve de referência para medir precisão, ordem de convergência e estabilidade.
- **Circuito RC com controlador PI no Arduino:** a saturação do PWM tira a solução analítica. O RK4 simula o sistema, e o próprio PI embarcado é um método de Euler.

## Estrutura

```
├── main.typ, main.pdf     # slides (Typst + typslides)
├── config.typ             # flags dos testes práticos e caixa de "A PREENCHER"
├── demonstracao.ipynb     # demonstração passo a passo de todos os resultados
├── src/
│   ├── metodos.py         # euler, heun, rk4
│   ├── sistemas.py        # RLC (com solução exata) e RC + PI (com saturação)
│   └── figuras.py         # gera as figuras dos slides em figures/
├── tests/test_metodos.py  # confere os resultados apresentados
├── figures/               # SVGs gerados (não editar à mão)
├── arduino/pi_rc/pi_rc.ino
└── data/                  # medições do Arduino (ver data/README.md)
```

## Preparar o ambiente

Requisitos: **Python 3.10+** e **[Typst](https://typst.app) 0.13+** (testado com 0.15).

```bash
# 1. Ambiente Python
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt    # numpy, matplotlib, pytest, jupyter

# 2. Typst (escolha um)
#    Linux/macOS: brew install typst   |   Windows: winget install --id Typst.Typst
#    ou o binário em https://github.com/typst/typst/releases
```

Os pacotes Typst (`typslides 1.4.0` e `cetz 0.4.2`) são baixados automaticamente na primeira compilação,
por isso ela precisa de internet. Os slides usam a fonte **Ubuntu Sans**. Sem ela, o Typst avisa e usa outra fonte.

## Reproduzir os resultados

Todos os comandos são rodados na raiz do projeto, com o ambiente ativado.

```bash
pytest tests/                 # 1. confere os números apresentados (ordens, erros, estabilidade, t*)
python src/figuras.py         # 2. regenera todas as figuras em figures/
typst compile main.typ        # 3. gera main.pdf
jupyter notebook demonstracao.ipynb   # 4. demonstração passo a passo
```

O notebook refaz cada etapa dos slides com `assert`s. Se alguma célula falhar, algum número dos slides está desatualizado.
Para executar tudo sem abrir o navegador:

```bash
jupyter nbconvert --to notebook --execute --inplace demonstracao.ipynb
```

### Principais resultados

| Resultado | Valor |
|---|---|
| Erro máximo no RLC com h = 40 µs | Euler 1,87 V · RK4 5,04·10⁻⁵ V |
| Redução do erro ao dividir h por 2 | Euler ≈ 2 · Heun ≈ 4 · RK4 ≈ 16 |
| Limite de estabilidade no RLC | Euler h < 100 µs · RK4 h ≲ 935 µs |
| RC + PI: saída da saturação | t* ≈ 0,83 s (raiz de 11 − 8t − 10e⁻ᵗ = 0) |
| RC + PI: pico da tensão | 3,37 V com saturação · 3,24 V sem |
