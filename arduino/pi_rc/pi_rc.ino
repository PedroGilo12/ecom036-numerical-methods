// PI digital controlando a tensão de um circuito RC (R = 10 kΩ, C = 100 µF, τ = 1 s).
// Montagem: pino 9 (PWM) -> R -> nó v -> C -> GND; nó v -> A0.
// Ao ligar, segura o PWM em 0 por 5 s (descarrega C) antes de começar o controle.
// Saída pela Serial em CSV: t,v,u  (s, V, V). Ver data/README.md.
// Com PLOTTER = true, a saída vira ref:..,v:..,u:.. para o Serial Plotter da IDE.

// ---- Ajustes ----
const float KP = 2.0;               // ganho proporcional
const float KI = 4.0;               // ganho integral (1/s)
const float R_REF = 3.0;            // referência (V)
const unsigned long TS_MS = 10;     // período de amostragem (ms)
const float VCC = 5.0;              // calibrar: tensão real do 5 V da placa (medir com multímetro)
const bool PLOTTER = true;          // true: Serial Plotter; false: CSV para data/arduino.csv
const int PLOT_CADA = 5;            // no plotter, imprime 1 a cada N amostras (janela mais longa na tela)

const int PINO_PWM = 9;
const int PINO_V = A0;
const float TS = TS_MS / 1000.0;

float integral = 0;
unsigned long t0, proximo;
unsigned long n = 0;

void setup() {
  Serial.begin(115200);
  pinMode(PINO_PWM, OUTPUT);
  analogWrite(PINO_PWM, 0);
  delay(5000);                      // descarrega C por R (5τ) para partir de v = 0, como na simulação
  if (!PLOTTER) Serial.println("t,v,u");
  t0 = millis();
  proximo = t0;
}

void loop() {
  while (millis() < proximo) {}     // espera o próximo instante de amostragem
  proximo += TS_MS;

  float v = analogRead(PINO_V) * VCC / 1023.0;
  float erro = R_REF - v;

  // Integral do erro pelo MÉTODO DE EULER com h = Ts:
  //   z[n+1] = z[n] + h * e[n]
  // Sem anti-windup de propósito: o windup é o que comparamos com a simulação.
  integral += erro * TS;

  float u = KP * erro + KI * integral;
  int pwm = constrain((int)(u / VCC * 255.0), 0, 255);   // saturação 0–255 (0–5 V)
  analogWrite(PINO_PWM, pwm);

  float u_ap = pwm * VCC / 255.0;                         // u efetivamente aplicado

  if (PLOTTER) {
    if (n++ % PLOT_CADA) return;
    Serial.print("ref:"); Serial.print(R_REF, 3);
    Serial.print(",v:");  Serial.print(v, 3);
    Serial.print(",u:");  Serial.println(u_ap, 3);
    return;
  }
  Serial.print((millis() - t0) / 1000.0, 3);
  Serial.print(',');
  Serial.print(v, 3);
  Serial.print(',');
  Serial.println(u_ap, 3);
}
