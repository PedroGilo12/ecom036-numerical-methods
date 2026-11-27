# data/

`arduino.csv` entra aqui quando o teste com o Arduino for feito. **Não criar dados à mão.**

## Formato

CSV com cabeçalho, uma linha por amostra (Ts = 10 ms):

```
t,v,u
0.000,0.000,5.000
...
```

- `t`: tempo em segundos desde o início
- `v`: tensão medida no capacitor (V)
- `u`: tensão média aplicada pelo PWM (V)

## Como capturar

1. Pôr `PLOTTER = false` no sketch e gravar `arduino/pi_rc/pi_rc.ino`.
2. Fechar o Monitor Serial da IDE e, com a placa conectada:
   ```bash
   stty -F /dev/ttyACM0 115200 raw
   cat /dev/ttyACM0 > data/arduino.csv   # Ctrl+C depois de ~10 s (5 s de descarga sem saída + ~5 s de dados)
   ```
   (ou copiar a saída do Monitor Serial a 115200 baud e colar no arquivo).
3. Apagar linhas incompletas no começo/fim, se houver.
4. Rodar `python3 src/figuras.py` (gera `figures/rcpi_sim_vs_real.svg`), mudar
   `tem-dados-arduino` para `true` em `config.typ` e recompilar `main.typ`.
