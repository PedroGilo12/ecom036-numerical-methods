# CLAUDE.md — Apresentação: Métodos de Euler e Runge-Kutta para EDOs

## Contexto

Trabalho final da disciplina de **Métodos Numéricos**. Apresentação em equipe de **até 20 minutos**
contendo: o conteúdo teórico, um problema real e uma implementação com a solução.

Tema: **Método de Euler e Runge-Kutta para solução de EDO.**

Equipe: Caio Anjos, Matheus Pedro, Pedro Giló, Thiago Laurentino — Engenharia de Computação, UFAL.

A equipe cursa também **Controle 1**, então o problema real foi escolhido na área de controle,
mas os **métodos numéricos são os protagonistas**. O controle é o palco, não o assunto.

Idioma de todo o material: **português do Brasil**.

## Fio condutor

A pergunta central da apresentação é **"Euler ou RK4: qual é melhor?"**, e a resposta é
**"melhor para quê?"**. A pergunta guia a fala e a conclusão, mas não tem slide próprio
(o divisor depois da motivação diz só "Euler e Runge-Kutta"):

- **RK4** → simular com precisão (é a família usada pelo `ode45` do MATLAB e pelo Simulink).
- **Euler** → calcular em tempo real dentro de um controlador digital, onde a realimentação
  corrige o erro a cada amostragem e o custo por passo importa.

O **RK2 (Heun)** entra como ponte didática entre Euler e RK4, para o RK4 não parecer uma fórmula mágica.

## Roteiro (≈ 20 min)

| # | Seção | Tempo | Conteúdo |
|---|-------|-------|----------|
| 1 | Abertura | 1,5 min | EDOs descrevem sistemas dinâmicos; a maioria não tem solução analítica; computadores só calculam em passos discretos. Pergunta central. |
| 2 | Euler | 2,5 min | Reta tangente, yₙ₊₁ = yₙ + h·f(tₙ, yₙ), dedução por Taylor, erro global O(h). |
| 3 | RK2 (Heun) | 1 min | Média das inclinações no início e no fim; regra do trapézio; erro O(h²). Ponte para o RK4. |
| 4 | RK4 | 2 min | k₁…k₄, média ponderada 1-2-2-1, relação com Simpson, erro O(h⁴), 4 avaliações por passo. |
| 5 | Problema: RLC série | 2 min | Modelo em espaço de estados, polos, solução exata como referência. |
| 6 | Comparação no RLC | 4,5 min | Precisão (curvas), convergência (erro × h, razões ≈2, ≈4, ≈16), estabilidade (Euler diverge acima de 100 µs). Clímax. |
| 7 | Do projeto à prática | 5 min | RC + PI linear tem solução analítica → a saturação do PWM a destrói (t* vem de equação transcendental) → RK4 resolve com uma linha a mais → mesmo PI no Arduino (Euler) → sobreposição simulação × medição real. |
| 8 | Conclusão | 1,5 min | Não existe "melhor" absoluto; tabela-resumo: RK4 para simular, Euler para o tempo real. |

## Parâmetros e resultados matemáticos de referência

### RLC série (comparação dos métodos)
- R = 10 Ω, L = 10 mH, C = 10 µF, degrau V = 10 V, condições iniciais nulas.
- Estados: x = [i, v_C]. A = [[-R/L, -1/L], [1/C, 0]], b = [V/L, 0].
- ωₙ = 1/√(LC) ≈ 3162 rad/s, ζ = (R/2)√(C/L) ≈ 0,158, α = R/2L = 500 s⁻¹, ω_d ≈ 3122 rad/s.
- Solução exata: v_C(t) = V[1 − e^(−αt)(cos ω_d t + (α/ω_d) sin ω_d t)], i(t) = V/(L ω_d)·e^(−αt) sin ω_d t.
- Estabilidade do Euler: |1 + hλ| < 1 ⇒ h < 2α/ωₙ² = **100 µs**.
- Estabilidade do RK4: |R(hλ)| < 1, R(z) = 1 + z + z²/2 + z³/6 + z⁴/24 ⇒ h ≲ **935 µs**.
- Erro máximo em v_C, janela [0, 8 ms] (valores já verificados):

| h (µs) | Euler (V) | RK4 (V) |
|---|---|---|
| 40 | 1,87 | 5,04e-5 |
| 20 | 0,825 | 3,13e-6 |
| 10 | 0,392 | 1,95e-7 |
| 5 | 0,191 | 1,22e-8 |

### RC + PI (projeto → prática)
- R = 10 kΩ, C = 100 µF ⇒ τ = 1 s. Referência r = 3 V, Kp = 2, Ki = 4.
- PWM do Arduino limitado a [0, 5] V ⇒ u = sat(Kp·e + Ki·z), com e = r − v e ż = e.
- Sem saturação: τv̈ + (1+Kp)v̇ + Ki·v = Ki·r (linear, solução fechada). Polos s = −1,5 ± j1,32 (ω = √7/2):
  v(t) = 3 − 3e^(−1,5t)(cos ωt − (0,5/ω) sin ωt), pico 3,24 V. Mas u(0) = Kp·r = 6 V > 5 V.
- Com saturação: linear por partes; o instante de saída da saturação satisfaz
  a + b·t* + c·e^(−t*/τ) = 0 (transcendental, sem solução com funções elementares).
  Com os parâmetros: fase 1 (u = 5 V) v = 5(1 − e^(−t/τ)); 11 − 8t* − 10e^(−t*) = 0 ⇒ t* = 0,830 s, v(t*) = 2,82 V.
  Rigor: t* = 11/8 + W₀(−(5/4)e^(−11/8)) pela função W de Lambert (não elementar). Nos slides dizer
  "sem fórmula com funções elementares", nunca "sem solução fechada". Na fase 2 a EDO volta a ser linear,
  mas as constantes dependem de v(t*) e z(t*); cada troca de fase gera nova equação transcendental.
- Simulação RK4 (h = 1 ms): sai da saturação em t* ≈ 0,83 s; pico de 3,37 V (contra 3,24 V do modelo linear) → windup.
- No Arduino, a integral é `integral += erro * Ts`, que é o método de Euler com h = Ts.

## Estado dos testes (boilerplate)

Os experimentos práticos **ainda não foram feitos**. A apresentação tem espaços reservados para eles.

- [ ] Montagem RC no Arduino e coleta de dados pela Serial (`data/arduino.csv`).
- [ ] Ajuste final de Kp, Ki e Ts conforme o comportamento real.
- [ ] Figura de sobreposição simulação (RK4) × medição real.
- [ ] Vídeo curto da demonstração como plano B.

**Nunca inventar dados experimentais.** Enquanto um teste não tiver sido feito, o slide
correspondente mostra um placeholder claramente marcado. Os resultados de simulação podem ser
gerados normalmente, porque dependem só do código.

## Estrutura do projeto

```
final/
├── CLAUDE.md
├── main.typ            # slides (typslides 1.4.0)
├── config.typ          # flags dos testes (ex.: tem-dados-arduino) e helper de placeholder
├── requirements.txt    # numpy, matplotlib, pytest, jupyter
├── README.md           # contexto (ECOM036), instalação e como reproduzir
├── ROTEIRO.md          # o que falar em cada slide, divisão da equipe, perguntas prováveis
├── demonstracao.ipynb  # demo ao vivo: reproduz passo a passo cada número dos slides (com asserts)
├── figures/            # SVGs gerados pelos scripts (não editar à mão)
├── src/
│   ├── metodos.py      # euler, heun, rk4 (vetoriais) — a "implementação" mostrada nos slides
│   ├── sistemas.py     # RLC (com solução exata) e RC+PI (com saturação)
│   └── figuras.py      # gera todas as figuras em figures/
├── arduino/
│   └── pi_rc/pi_rc.ino # PI no Arduino, imprime t,v,u em CSV pela Serial
├── data/               # arduino.csv entra aqui quando o teste for feito
└── tests/
    └── test_metodos.py # verifica ordens de convergência (≈2, ≈4, ≈16) e o limite de 100 µs
```

## Comandos

```bash
python3 src/figuras.py          # regenera todas as figuras
pytest tests/                   # confere os métodos
typst compile main.typ          # gera main.pdf
typst watch main.typ            # recompila ao salvar
jupyter notebook demonstracao.ipynb   # demo (ou abrir no VS Code com o kernel do .venv)
jupyter nbconvert --to notebook --execute --inplace demonstracao.ipynb   # reexecuta e confere
```

Python: usar o `.venv` da raiz (`../.venv/bin/python`, `../.venv/bin/jupyter`); o python3 do sistema
não tem matplotlib.

## Convenções

- Slides em português, frases curtas, no máximo ~5 linhas de texto por slide.
- Uma ideia por slide; o detalhe fica na fala, não no slide.
- Cores fixas em todas as figuras: **exata = preto**, **Euler = vermelho**, **Heun = laranja**, **RK4 = azul-petróleo**.
- Unidades no SI, vírgula decimal nos rótulos visíveis.
- Figuras em SVG, geradas por script, para poderem ser refeitas quando os parâmetros mudarem.
- Não citar o conversor boost de Controle 1 (decisão da equipe).