#import "@preview/typslides:1.4.0": *
#import "@preview/cetz:0.4.2"
#import "config.typ": *

#show: typslides.with(
  ratio: "16-9",
  theme: "bluey",
  font: "Ubuntu Sans",
  font-size: 20pt,
  link-style: "color",
  show-page-numbers: true,
  show-progress: true,
)
#set text(lang: "pt", region: "br")
#show raw: set text(size: 15pt)

#let cor-euler = rgb("#d62728")
#let cor-heun = rgb("#ff7f0e")
#let cor-rk4 = rgb("#00808a")
#let fig(nome, ..args) = image("figures/" + nome, ..args)
#let grande(body) = text(size: 26pt, body)

// ---------- desenhos em cetz ----------
#let resistor(a, b) = {
  import cetz.draw: *
  let (x0, y) = a
  let x1 = b.at(0)
  let n = 6
  let w = (x1 - x0) / n
  let pts = range(n + 1).map(k => (x0 + k * w, y + if k == 0 or k == n { 0 } else if calc.odd(k) { 0.2 } else { -0.2 }))
  line(..pts)
}

#let circuito-rlc = cetz.canvas(length: 1cm, {
  import cetz.draw: *
  set-style(stroke: 1.6pt)
  // fonte
  circle((0, 2), radius: 0.5)
  content((0, 2.2), text(14pt)[+])
  content((0, 1.75), text(14pt)[−])
  content((-1.3, 2), [$V$])
  line((0, 2.5), (0, 4), (1, 4))
  resistor((1, 4), (2.8, 4))
  content((1.9, 4.6), [$R$])
  line((2.8, 4), (3.4, 4))
  for k in range(4) { arc((3.4 + k * 0.45, 4), start: 180deg, stop: 0deg, radius: 0.225) }
  content((4.3, 4.6), [$L$])
  line((5.2, 4), (6.2, 4), (6.2, 2.2))
  line((5.6, 2.2), (6.8, 2.2))
  line((5.6, 1.8), (6.8, 1.8))
  content((7.6, 2), [$C$])
  content((5.1, 2), [$v_C$])
  line((6.2, 1.8), (6.2, 0), (0, 0), (0, 1.5))
  line((0.4, 3.4), (1.0, 3.4), mark: (end: ">"), stroke: 1.2pt)
  content((0.7, 3.0), [$i$])
})

#let circuito-arduino = cetz.canvas(length: 1cm, {
  import cetz.draw: *
  set-style(stroke: 1.5pt)
  rect((-0.2, -0.4), (2.0, 3.4), radius: 0.15, fill: luma(235))
  content((0.9, 3.0), text(14pt, weight: "bold")[Arduino])
  content((1.45, 2.0), text(13pt)[D9])
  content((1.45, 1.0), text(13pt)[A0])
  content((1.25, 0.0), text(13pt)[GND])
  line((2.0, 2.0), (2.6, 2.0))
  resistor((2.6, 2.0), (4.2, 2.0))
  content((3.4, 2.6), text(14pt)[10 kΩ])
  line((4.2, 2.0), (5.2, 2.0), (5.2, 1.2))
  line((4.7, 1.2), (5.7, 1.2))
  line((4.7, 0.85), (5.7, 0.85))
  content((6.7, 1.0), text(14pt)[100 µF])
  line((5.2, 0.85), (5.2, 0.0), (2.0, 0.0))
  line((2.0, 1.0), (4.2, 1.0), (4.2, 2.0), stroke: (dash: "dashed", thickness: 1.2pt))
  circle((4.2, 2.0), radius: 0.07, fill: black)
  content((4.6, 2.4), text(14pt)[$v$])
})

// =====================================================================
#front-slide(
  title: "Método de Euler e Runge-Kutta",
  subtitle: [Métodos numéricos para solução de EDO],
  authors: "Caio Anjos · Matheus Pedro · Pedro Giló · Thiago Laurentino",
  info: [Engenharia de Computação — UFAL],
)

#table-of-contents(title: "Sumário")

// ---------- 1. Abertura ----------
#slide(title: "Motivação", outlined: true)[
  #set text(size: 23pt)
  - Circuitos, motores e temperatura são descritos por *EDOs*: $dot(x) = f(t, x)$.
  - A maioria #stress[não tem solução analítica] (não linearidades, saturação etc.).
  - O computador não integra no contínuo: ele calcula *em passos* de tamanho $h$.

  #v(0.6cm)
  #align(center, grande[$x(t_n) quad --> quad x(t_n + h)$ #h(1em) ?])
]

#focus-slide[Euler e Runge-Kutta]

// ---------- 2. Euler ----------
#slide(title: "Método de Euler", outlined: true)[
  #cols(columns: (1fr, 1.25fr), gutter: 1em)[
    Segue a *reta tangente* por um passo $h$:
    #framed[$ y_(n+1) = y_n + h dot f(t_n, y_n) $]
    Taylor:
    $ y(t_n + h) = y_n + h y'_n + underbrace(h^2 / 2 y''(xi), "erro local" O(h^2)) $
  ][
    #fig("euler_tangente.svg", width: 100%)
  ]
]

#slide(title: "Euler: o erro se acumula")[
  #cols(columns: (1fr, 1.4fr), gutter: 1em)[
    - Cada passo cai numa *solução vizinha* (em cinza).
    - $N = T slash h$ passos, cada um com erro $O(h^2)$:
    #framed[$ "erro global" = O(h) $]
    Dividir $h$ por 2 #sym.arrow.r erro cai *pela metade*.
  ][
    #fig("euler_acumulo.svg", width: 100%)
  ]
]

// ---------- 3. Heun ----------
#slide(title: "Heun (RK2): a média das inclinações", outlined: true)[
  #cols(columns: (1fr, 1.25fr), gutter: 1em)[
    $ k_1 &= f(t_n, y_n) \
      k_2 &= f(t_n + h, y_n + h k_1) $
    #framed[$ y_(n+1) = y_n + h / 2 (k_1 + k_2) $]
    - É a *regra do trapézio*.
    - Erro global $O(h^2)$, 2 avaliações de $f$.
  ][
    #fig("heun_inclinacoes.svg", width: 100%)
  ]
]

// ---------- 4. RK4 ----------
#slide(title: "Runge-Kutta de 4ª ordem (RK4)", outlined: true)[
  #cols(columns: (1fr, 1.05fr), gutter: 1em)[
    #set text(size: 18pt)
    $ k_1 &= f(t_n, y_n) \
      k_2 &= f(t_n + h slash 2, thick y_n + h slash 2 dot k_1) \
      k_3 &= f(t_n + h slash 2, thick y_n + h slash 2 dot k_2) \
      k_4 &= f(t_n + h, thick y_n + h k_3) $
    #framed[$ y_(n+1) = y_n + h / 6 (k_1 + 2 k_2 + 2 k_3 + k_4) $]
    Pesos 1-2-2-1 = *Simpson*. Erro $O(h^4)$, 4 avaliações.
  ][
    #only(1)[#fig("rk4_k1.svg", width: 100%)]
    #only(2)[#fig("rk4_k2.svg", width: 100%)]
    #only(3)[#fig("rk4_k3.svg", width: 100%)]
    #only(4)[#fig("rk4_k4.svg", width: 100%)]
  ]
]

#slide(title: "Um passo, três métodos")[
  #cols(columns: (1.3fr, 1fr), gutter: 1em)[
    #fig("desvio_comparado.svg", width: 100%)
  ][
    #set text(size: 19pt)
    #table(
      columns: 3,
      align: center + horizon,
      inset: 9pt,
      stroke: none,
      table.hline(),
      table.header([*Método*], [*Ordem*], [*$f$ por passo*]),
      table.hline(stroke: 0.6pt),
      text(cor-euler)[Euler], [$O(h)$], [1],
      text(cor-heun)[Heun], [$O(h^2)$], [2],
      text(cor-rk4)[RK4], [$O(h^4)$], [4],
      table.hline(),
    )
    #v(0.4cm)
    RK4 custa 4× mais por passo... \ mas erra *muito* menos.
  ]
]

// ---------- 5. Problema: RLC ----------
#slide(title: "Problema real: circuito RLC série", outlined: true)[
  #cols(columns: (1.2fr, 1fr), gutter: 1em)[
    $ L (d i) / (d t) = V - R i - v_C, quad C (d v_C) / (d t) = i $
    Estado $bold(x) = [i, v_C]^T$:
    $ dot(bold(x)) = underbrace(mat(-R/L, -1/L; 1/C, 0), A) bold(x) + mat(V/L; 0) $
  ][
    #align(center, scale(110%, reflow: true, circuito-rlc))
  ]
  #align(center)[$R = 10 thin Omega$, #h(0.6em) $L = 10$ mH, #h(0.6em) $C = 10$ µF, #h(0.6em) degrau $V = 10$ V, condições iniciais nulas]
]

#slide(title: "Solução exata: a régua para medir o erro")[
  Polos (autovalores de $A$): #h(0.5em) $lambda = -alpha plus.minus j omega_d = -500 plus.minus j 3122 " s"^(-1)$
  #v(0.2cm)
  #align(center, text(size: 18pt)[$omega_n approx 3162 "rad/s"$ #h(2em) $zeta approx 0","158$ (subamortecido)])
  #framed[
    $ v_C (t) = V [1 - e^(-alpha t) (cos omega_d t + alpha / omega_d sin omega_d t)] $
  ]
  Erro de cada método $=$ máx $|v_C^"num" - v_C^"exata"|$ em $[0, 8]$ ms.
]

#slide(title: "Implementação (Python + NumPy)")[
  #cols(columns: (1.75fr, 1fr), gutter: 1em)[
    ```python
    def rk4(f, x0, h, T):
        def passo(f, t, x, h):
            k1 = f(t, x)
            k2 = f(t + h/2, x + h/2 * k1)
            k3 = f(t + h/2, x + h/2 * k2)
            k4 = f(t + h, x + h * k3)
            return x + h/6 * (k1 + 2*k2 + 2*k3 + k4)
        return _integra(passo, f, x0, h, T)

    f_rlc = lambda t, x: A @ x + b
    t, x = rk4(f_rlc, [0, 0], 40e-6, 8e-3)
    ```
  ][
    - Vetorial: o mesmo código serve para $i$ e $v_C$.
    - Euler e Heun: mesma estrutura, só muda `passo`.
    - Testes (`pytest`) conferem ordens e estabilidade.
  ]
]

// ---------- 6. Comparação ----------
#slide(title: "Precisão", outlined: true)[
  #align(center, fig("rlc_precisao.svg", height: 8.8cm))
  #align(center)[Com $h = 40$ µs: #text(cor-euler)[Euler erra 1,87 V]\; #text(cor-rk4)[RK4 erra $5","04 dot 10^(-5)$ V].]
]

#slide(title: "Convergência: dividir h por 2")[
  #cols(columns: (1.15fr, 1fr), gutter: 0.8em)[
    #fig("rlc_convergencia.svg", width: 100%)
  ][
    #set text(size: 17pt)
    #table(
      columns: 5,
      align: center + horizon,
      inset: (x: 6pt, y: 7pt),
      stroke: none,
      table.hline(),
      table.header([$h$ (µs)], text(cor-euler)[*Euler* (V)], [razão], text(cor-rk4)[*RK4* (V)], [razão]),
      table.hline(stroke: 0.6pt),
      [40], [1,87], [—], [$5","04 dot 10^(-5)$], [—],
      [20], [0,825], [2,3], [$3","13 dot 10^(-6)$], [16,1],
      [10], [0,392], [2,1], [$1","95 dot 10^(-7)$], [16,1],
      [5], [0,191], [2,1], [$1","22 dot 10^(-8)$], [16,0],
      table.hline(),
    )
    #v(0.3cm)
    Razões $approx 2$, $approx 4$ (Heun) e $approx 16$: as ordens 1, 2 e 4 aparecem na prática.
  ]
]

#slide(title: "Estabilidade")[
  #cols(columns: (1.3fr, 1fr), gutter: 1em)[
    #set text(size: 18pt)
    Euler em $dot(x) = lambda x$: #h(0.3em) $x_(n+1) = (1 + h lambda) x_n$ \
    estável se $|1 + h lambda|^2 = (1 - h alpha)^2 + (h omega_d)^2 < 1$
  ][
    #set text(size: 18pt)
    #framed[Euler: $h < (2 alpha) slash omega_n^2 = 100 thin "µs"$ \ RK4: #h(0.2em) $h lt.tilde 935 thin "µs"$]
  ]
  #align(center, fig("regioes_estabilidade.svg", height: 9.2cm))
]

#slide(title: "O circuito é estável, mas o Euler explode")[
  #align(center, fig("rlc_estabilidade.svg", height: 9cm))
  #align(center)[Mesmo $h = 110$ µs: #text(cor-euler)[Euler diverge], #text(cor-rk4)[RK4 acompanha a exata].]
]

// ---------- 7. Do projeto à prática ----------
#slide(title: "RC + PI: uma EDO com solução analítica", outlined: true)[
  #cols(columns: (1fr, 1.15fr), gutter: 0.8em)[
    #set text(size: 17pt)
    $ tau dot(v) = u - v, quad u = K_p e + K_i integral e thin d t $
    EDO linear de 2ª ordem ($tau = 1$ s, $K_p = 2$, $K_i = 4$):
    $ dot.double(v) + 3 dot(v) + 4 v = 4 r quad (r = 3 "V") $
    Polos $s = -1","5 plus.minus j 1","32$, com $omega = sqrt(7) slash 2$:
    #framed[$ v(t) = 3 - 3 e^(-1","5 t) (cos omega t - (0","5) / omega sin omega t) $]
    Mas $u(0) = K_p r = 6$ V, e o PWM só entrega #stress[0~a~5 V].
  ][
    #fig("rcpi_linear.svg", width: 100%)
  ]
]

#slide(title: "A saturação quebra a fórmula")[
  #cols(columns: (1fr, 1fr), gutter: 0.8em)[
    #set text(size: 16pt)
    $ u = "sat"_([0, 5] "V")(K_p e + K_i z) $
    - *Fase 1* ($0 <= t < t^*$): o PI pede mais de 5 V e o PWM trava em 5 V. É só um RC carregando:
      $ v = 5(1 - e^(-t slash tau)) $
    - *Fim da fase 1*: o PI volta a pedir 5 V. Isso só acontece em
      #align(center, box(stroke: 1.5pt, radius: 5pt, inset: 8pt, fill: luma(248))[$ 11 - 8 t^* - 10 e^(-t^*) = 0 $])
      transcendental: $t^*$ não sai com funções elementares.
    - *Fase 2* ($t >= t^*$): volta a EDO linear, mas as constantes dependem de $v(t^*)$ e $z(t^*)$ #sym.arrow.r #stress[sem fórmula com funções elementares]. Cada troca de fase traz outra equação transcendental.
  ][
    #fig("rcpi_fases.svg", width: 100%)
  ]
]

#slide(title: "Sem fórmula? O RK4 resolve")[
  #cols(columns: (1fr, 1.15fr), gutter: 0.8em)[
    ```python
    def f(t, s):
        v, z = s
        u = KP*(R_REF - v) + KI*z
        u = np.clip(u, 0, 5)   # PWM
        return [(u - v)/TAU, R_REF - v]
    ```
    #set text(size: 17pt)
    Para o método, a saturação é *uma linha a mais*.
    - $t^* approx 0","83$ s: a raiz da equação ✔
    - Pico 3,37 V contra 3,24 V do linear: *windup*.
  ][
    #fig("rcpi_simulacao.svg", width: 100%)
  ]
]

#slide(title: "O PI no Arduino é um método de Euler")[
  #cols(columns: (1.25fr, 1fr), gutter: 1em)[
    ```cpp
    float erro = R_REF - v;
    // Euler: z[n+1] = z[n] + h*e[n], h = Ts
    integral += erro * TS;
    float u = KP*erro + KI*integral;
    int pwm = constrain(u/VCC*255, 0, 255);
    analogWrite(PINO_PWM, pwm);
    ```
    $T_s = 10$ ms, $K_p = 2$, $K_i = 4$, $r = 3$ V.
  ][
    #align(center, scale(130%, reflow: true, circuito-arduino))
    #v(0.3cm)
    #text(size: 17pt)[Aqui o Euler basta: a realimentação corrige o erro a cada amostra.]
  ]
]

#slide(title: "Simulação × realidade")[
  #if tem-dados-arduino {
    align(center, fig("rcpi_sim_vs_real.svg", height: 9cm))
  } else {
    placeholder(height: 7.5cm)[sobreposição da simulação RK4 com a medição real (`data/arduino.csv`). Gerada por `src/figuras.py` quando o teste for feito.]
  }
  #v(0.3cm)
  #if tem-dados-arduino {
    align(center, text(size: 17pt, table(
      columns: 3,
      stroke: none,
      inset: (x: 14pt, y: 5pt),
      table.header([], [*sai da saturação*], [*pico*]),
      table.hline(stroke: 0.6pt),
      [Arduino], [1,09 s], [3,43 V],
      [RK4], [0,83 s], [3,37 V],
    )))
  }
]

// ---------- 8. Conclusão ----------
#slide(title: "Conclusão: melhor para quê?", outlined: true)[
  #align(center)[
    #set text(size: 18pt)
    #table(
      columns: (auto, 1fr, 1fr),
      align: (left + horizon, center + horizon, center + horizon),
      inset: 9pt,
      stroke: none,
      table.hline(),
      table.header([], text(cor-euler)[*Euler*], text(cor-rk4)[*RK4*]),
      table.hline(stroke: 0.6pt),
      [Custo por passo], [1 avaliação de $f$], [4 avaliações de $f$],
      [Ordem], [$O(h)$], [$O(h^4)$],
      [Estabilidade (RLC)], [$h < 100$ µs], [$h lt.tilde 935$ µs],
      [Uso típico], [controlador digital em tempo real], [simulação (`ode45`, Simulink)],
      table.hline(),
    )
  ]
  #v(0.3cm)
  Não existe "melhor" absoluto: *RK4 para simular*, *Euler para o tempo real*.
]

#focus-slide[Obrigado! \ Perguntas?]
