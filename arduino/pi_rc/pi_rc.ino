// PI digital controlando a tensão de um circuito RC (R = 10 kΩ, C = 100 µF, τ = 1 s).
// Montagem: pino 9 (PWM) -> R -> nó v -> C -> GND; nó v -> A0.
// Saída pela Serial em CSV: t,v,u  (s, V, V). Ver data/README.md.

// ---- Ajustes (mudar aqui) ----
const float KP = 2.0;               // ganho proporcional
const float KI = 4.0;               // ganho integral (1/s)
const float R_REF = 3.0;            // referência (V)
const unsigned long TS_MS = 10;     // período de amostragem (ms)
const float VCC = 5.0;              // calibrar: tensão real do 5 V da placa (medir com multímetro)

const int PINO_PWM = 9;
const int PINO_V = A0;
const float TS = TS_MS / 1000.0;

float integral = 0;
unsigned long t0, proximo;

void setup() {
  Serial.begin(115200);
  pinMode(PINO_PWM, OUTPUT);
  analogWrite(PINO_PWM, 0);
  Serial.println("t,v,u");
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

  Serial.print((millis() - t0) / 1000.0, 3);
  Serial.print(',');
  Serial.print(v, 3);
  Serial.print(',');
  Serial.println(pwm * VCC / 255.0, 3);                  // u efetivamente aplicado
}
