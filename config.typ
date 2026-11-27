// Flags dos testes práticos. Mude para true quando o material existir.
#let tem-dados-arduino = true  // data/arduino.csv capturado e figures/rcpi_sim_vs_real.svg gerada

// Caixa tracejada para o que ainda não foi feito. Nunca inventar dados no lugar dela.
#let placeholder(descricao, height: 6cm) = box(
  width: 100%,
  height: height,
  stroke: (paint: gray, thickness: 1.5pt, dash: "dashed"),
  fill: luma(246),
  radius: 6pt,
  inset: 12pt,
  align(center + horizon, text(fill: gray.darken(25%), size: 18pt)[
    *A PREENCHER:* #descricao
  ]),
)
