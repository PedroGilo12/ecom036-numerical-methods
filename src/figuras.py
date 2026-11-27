"""Gera todas as figuras da apresentação em figures/*.svg.  Uso: python3 src/figuras.py"""
from pathlib import Path

import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

from metodos import euler, heun, rk4
import sistemas as s

RAIZ = Path(__file__).resolve().parents[1]
FIG = RAIZ / "figures"
CSV = RAIZ / "data" / "arduino.csv"
FIG.mkdir(exist_ok=True)

COR = {"exata": "black", "euler": "#d62728", "heun": "#ff7f0e", "rk4": "#00808a"}
CINZA = "#bbbbbb"
plt.rcParams.update({
    "font.size": 16, "axes.labelsize": 16, "legend.fontsize": 14,
    "xtick.labelsize": 14, "ytick.labelsize": 14, "lines.linewidth": 2.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "svg.hashsalt": "slides",  # SVG determinístico
})
VIRGULA = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))


def virgula(*axs):
    for ax in axs:
        ax.xaxis.set_major_formatter(VIRGULA)
        ax.yaxis.set_major_formatter(VIRGULA)


def salva(fig, nome):
    fig.tight_layout()
    fig.savefig(FIG / nome)
    plt.close(fig)
    print("ok", nome)


def ponto(ax, x, y, cor, rot=None, **kw):
    ax.plot(x, y, "o", color=cor, ms=10, zorder=5)
    if rot:
        ax.annotate(rot, (x, y), textcoords="offset points", fontsize=16, color=cor, **kw)


def chave(ax, x, y0, y1, texto, cor):
    """Chave vertical marcando um erro entre y0 e y1 em x."""
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="|-|,widthA=0.4,widthB=0.4", color=cor, lw=2))
    ax.annotate(texto, (x, (y0 + y1) / 2), textcoords="offset points", xytext=(12, -6), color=cor, fontsize=16)


# ---------- figuras didáticas: y' = y, y(0) = 1 ----------
f = lambda t, y: y
ex = np.exp


def eixos_didaticos(ax):
    ax.set_xlabel("t")
    ax.set_ylabel("y")
    virgula(ax)


def euler_tangente():
    fig, ax = plt.subplots(figsize=(6, 4.2))
    tn, h = 0.5, 0.9
    yn = ex(tn)
    tt = np.linspace(0, 1.6, 200)
    ax.plot(tt, ex(tt), color=COR["exata"], label="solução exata")
    y1 = yn + h * f(tn, yn)
    ax.plot([tn, tn + h], [yn, y1], "--", color=COR["euler"], label="reta tangente")
    ponto(ax, tn, yn, "black", r"$(t_n, y_n)$", xytext=(-75, 12))
    ponto(ax, tn + h, y1, COR["euler"], r"$y_{n+1}$", xytext=(10, -20))
    chave(ax, tn + h + 0.04, y1, ex(tn + h), "erro local", COR["euler"])
    ax.annotate("", (tn + h, 0.7), (tn, 0.7), arrowprops=dict(arrowstyle="<->", color="gray"))
    ax.text(tn + h / 2, 0.8, "h", ha="center", color="gray", fontsize=18)
    ax.set_xlim(0, 1.9)
    ax.set_ylim(0.5, 4.8)
    eixos_didaticos(ax)
    ax.legend(loc="upper left", frameon=False)
    salva(fig, "euler_tangente.svg")


def euler_acumulo():
    fig, ax = plt.subplots(figsize=(6, 4.2))
    h, T = 0.5, 2.0
    t, y = euler(f, 1.0, h, T)
    y = y[:, 0]
    tt = np.linspace(0, T, 200)
    for c in np.linspace(0.3, 3, 10):
        ax.plot(tt, c * ex(tt), color=CINZA, lw=1, zorder=0)
    for tk, yk in zip(t[1:-1], y[1:-1]):   # solução que passa por cada ponto calculado
        ax.plot(tt, yk * ex(tt - tk), ":", color="gray", lw=1.5, zorder=1)
    ax.plot(tt, ex(tt), color=COR["exata"], label="solução exata")
    ax.plot(t, y, "o-", color=COR["euler"], ms=9, label="Euler (h = 0,5)")
    chave(ax, T + 0.04, y[-1], ex(T), "erro\nacumulado", COR["euler"])
    ax.set_xlim(0, 2.6)
    ax.set_ylim(0, 8.5)
    eixos_didaticos(ax)
    ax.legend(loc="upper left", frameon=False)
    salva(fig, "euler_acumulo.svg")


def heun_inclinacoes():
    fig, ax = plt.subplots(figsize=(6, 4.2))
    h = 1.0
    tt = np.linspace(0, 1.25, 200)
    ax.plot(tt, ex(tt), color=COR["exata"], label="solução exata")
    k1 = f(0, 1)
    yp = 1 + h * k1
    k2 = f(h, yp)
    y1 = 1 + h / 2 * (k1 + k2)
    ax.plot([0, h], [1, yp], "--", color=COR["euler"], lw=2, label=r"$k_1$ (previsão de Euler)")
    d = 0.2
    ax.plot([h - d, h + d], [yp - d * k2, yp + d * k2], "-", color="#7f3fbf", lw=3, label=r"$k_2$ no ponto previsto")
    ax.plot([0, h], [1, y1], color=COR["heun"], lw=3, label=r"média $(k_1+k_2)/2$")
    ponto(ax, 0, 1, "black")
    ponto(ax, h, yp, COR["euler"])
    ponto(ax, h, y1, COR["heun"], "Heun", xytext=(12, -8))
    ponto(ax, h, ex(h), "black")
    ax.set_xlim(-0.05, 1.3)
    ax.set_ylim(0.8, 3.3)
    eixos_didaticos(ax)
    ax.legend(loc="upper left", frameon=False, fontsize=13)
    salva(fig, "heun_inclinacoes.svg")


def rk4_passo(h=1.0):
    k1 = f(0, 1)
    k2 = f(h / 2, 1 + h / 2 * k1)
    k3 = f(h / 2, 1 + h / 2 * k2)
    k4 = f(h, 1 + h * k3)
    pts = [(0, 1), (h / 2, 1 + h / 2 * k1), (h / 2, 1 + h / 2 * k2), (h, 1 + h * k3)]
    return [k1, k2, k3, k4], pts, 1 + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


def rk4_painel(ax, n, h=1.0):
    """Painel n (1..4): mostra k1..kn; no 4º, também a média 1-2-2-1."""
    ks, pts, y1 = rk4_passo(h)
    cores = ["#1f77b4", "#2ca02c", "#9467bd", "#8c564b"]
    tt = np.linspace(0, 1.15, 200)
    ax.plot(tt, ex(tt), color=COR["exata"], lw=2)
    d = 0.14
    for i in range(n):
        (ti, yi), k = pts[i], ks[i]
        if i > 0:  # reta-guia: de (t0, y0) com a inclinação anterior até onde k_i é avaliado
            ax.plot([0, ti], [1, yi], ":", color=cores[i - 1], lw=1.8)
        ax.plot([ti - d, ti + d], [yi - d * k, yi + d * k], color=cores[i], lw=4)
        ponto(ax, ti, yi, cores[i], f"$k_{i + 1}$", xytext=(-30 if i in (2, 3) else 8, 8 if i != 1 else -24))
    if n == 4:
        ax.plot([0, h], [1, y1], color=COR["rk4"], lw=3)
        ponto(ax, h, y1, COR["rk4"], "RK4", xytext=(10, -22))
    ax.set_xlim(-0.05, 1.25)
    ax.set_ylim(0.8, 3.3)
    ax.set_xticks([0, 0.5, 1], ["$t_n$", r"$t_n+\frac{h}{2}$", "$t_n+h$"])
    ax.set_yticks([])


def rk4_inclinacoes():
    fig, axs = plt.subplots(1, 4, figsize=(16, 4.5), sharey=True)
    for n, ax in enumerate(axs, 1):
        rk4_painel(ax, n)
    salva(fig, "rk4_inclinacoes.svg")
    for n in range(1, 5):  # um SVG por etapa, para revelar com #only
        fig, ax = plt.subplots(figsize=(6, 4.2))
        rk4_painel(ax, n)
        salva(fig, f"rk4_k{n}.svg")


def desvio_comparado():
    fig, ax = plt.subplots(figsize=(6, 4.2))
    h = 1.0
    tt = np.linspace(0, 1.2, 200)
    ax.plot(tt, ex(tt), color=COR["exata"], label="exata")
    for nome, m in [("Euler", euler), ("Heun", heun), ("RK4", rk4)]:
        y1 = m(f, 1.0, h, h)[1][-1, 0]
        cor = COR[nome.lower()]
        ax.plot([0, h], [1, y1], color=cor, label=f"{nome}: desvio {abs(ex(h) - y1):.3f}".replace(".", ","))
        ponto(ax, h, y1, cor)
    ponto(ax, h, ex(h), "black")
    ponto(ax, 0, 1, "black", r"$(t_n, y_n)$", xytext=(10, -24))
    ax.set_xlim(-0.05, 1.3)
    ax.set_ylim(0.5, 3.3)
    eixos_didaticos(ax)
    ax.legend(loc="upper left", frameon=False, fontsize=13)
    salva(fig, "desvio_comparado.svg")


# ---------- RLC ----------
X0 = np.zeros(2)
METODOS = [("Euler", euler), ("Heun", heun), ("RK4", rk4)]


def erro_rlc(m, h, T=8e-3):
    t, x = m(s.f_rlc, X0, h, T)
    return np.max(np.abs(x[:, 1] - s.vc_exata(t)))


def rlc_precisao():
    fig, ax = plt.subplots(figsize=(9, 3.9))
    h, T = 40e-6, 8e-3
    tt = np.linspace(0, T, 2000)
    ax.plot(tt * 1e3, s.vc_exata(tt), color=COR["exata"], lw=4, label="exata")
    for nome, m in METODOS:
        t, x = m(s.f_rlc, X0, h, T)
        estilo = dict(lw=2.2) if nome != "RK4" else dict(lw=0, marker="o", ms=4)
        ax.plot(t * 1e3, x[:, 1], color=COR[nome.lower()], label=nome, **estilo)
    ax.set_xlabel("t (ms)")
    ax.set_ylabel(r"$v_C$ (V)")
    ax.set_title("h = 40 µs", fontsize=16)
    virgula(ax)
    ax.legend(loc="lower right", frameon=False, ncol=4)
    salva(fig, "rlc_precisao.svg")


def rlc_convergencia():
    fig, ax = plt.subplots(figsize=(6, 4.6))
    hs = np.array([40, 20, 10, 5, 2.5]) * 1e-6
    for (nome, m), p in zip(METODOS, [1, 2, 4]):
        e = np.array([erro_rlc(m, h) for h in hs])
        cor = COR[nome.lower()]
        ax.loglog(hs * 1e6, e, "o-", color=cor, ms=8, label=nome)
        ax.loglog(hs * 1e6, e[0] * (hs / hs[0]) ** p * 2.5, "--", color="gray", lw=1.5)
        ax.text(hs[0] * 1e6 * 1.08, e[0] * 2.5, f"incl. {p}", color="gray", fontsize=14, va="center")
    ax.set_xlabel("h (µs)")
    ax.set_ylabel(r"erro máximo em $v_C$ (V)")
    ax.set_xlim(2, 70)
    ax.xaxis.set_major_formatter(VIRGULA)
    ax.set_xticks([2.5, 5, 10, 20, 40])
    ax.minorticks_off()
    ax.legend(loc="lower right", frameon=False)
    salva(fig, "rlc_convergencia.svg")


def rlc_estabilidade():
    h, T = 110e-6, 40e-3
    tt = np.linspace(0, T, 4000)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.9))
    for ax, (nome, m) in zip(axs, [("Euler", euler), ("RK4", rk4)]):
        t, x = m(s.f_rlc, X0, h, T)
        ax.plot(tt * 1e3, s.vc_exata(tt), color=COR["exata"], lw=2, label="exata")
        ax.plot(t * 1e3, x[:, 1], color=COR[nome.lower()], lw=2, label=f"{nome}, h = 110 µs")
        ax.set_xlabel("t (ms)")
        ax.set_ylabel(r"$v_C$ (V)")
        virgula(ax)
        ax.legend(loc="upper left", frameon=False)
    salva(fig, "rlc_estabilidade.svg")


def regioes_estabilidade():
    x, y = np.meshgrid(np.linspace(-3.2, 0.8, 700), np.linspace(-3.2, 3.2, 700))
    z = x + 1j * y
    R4 = np.abs(1 + z + z**2 / 2 + z**3 / 6 + z**4 / 24)
    Re = np.abs(1 + z)
    fig, axs = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw=dict(width_ratios=[1, 1.5]))
    for a in axs:
        a.contourf(x, y, R4, levels=[0, 1], colors=[COR["rk4"]], alpha=0.25)
        a.contour(x, y, R4, levels=[1], colors=[COR["rk4"]], linewidths=2.5)
        a.contourf(x, y, Re, levels=[0, 1], colors=[COR["euler"]], alpha=0.25)
        a.contour(x, y, Re, levels=[1], colors=[COR["euler"]], linewidths=2.5)
        a.axhline(0, color="gray", lw=0.8)
        a.axvline(0, color="gray", lw=0.8)
        for h, mk in [(40e-6, "o"), (110e-6, "s")]:
            hl = h * s.polos
            a.plot(hl.real, hl.imag, mk, color="black", ms=8, mfc="black" if h < 50e-6 else "white",
                   label=f"hλ, h = {h * 1e6:.0f} µs")
        a.set_xlabel(r"Re($h\lambda$)")
        virgula(a)
    a0, a1 = axs
    a0.set_aspect("equal")
    a0.set_ylabel(r"Im($h\lambda$)")
    a0.text(-1, 0.3, "Euler", color=COR["euler"], ha="center", fontsize=15, weight="bold")
    a0.text(-2.2, 2.4, "RK4", color=COR["rk4"], ha="center", fontsize=15, weight="bold")
    a0.add_patch(plt.Rectangle((-0.12, 0), 0.2, 0.45, fill=False, ec="black", lw=1.5))
    a1.set_xlim(-0.12, 0.08)
    a1.set_ylim(0, 0.45)
    a1.set_title("zoom perto da origem", fontsize=15)
    a1.text(-0.11, 0.2, "Euler estável", color=COR["euler"], fontsize=14)
    a1.text(0.0, 0.42, "RK4 estável", color=COR["rk4"], fontsize=14, ha="center", va="top")
    a1.legend(loc="lower right", framealpha=0.95, fontsize=13)
    salva(fig, "regioes_estabilidade.svg")


# ---------- RC + PI ----------
def rcpi_linear():
    h, T = 0.1, 5.0
    tt = np.linspace(0, T, 500)
    t, xl = rk4(s.f_rcpi(sat=False), np.zeros(2), h, T)
    ul = s.u_rcpi(xl, sat=False)
    fig, (a, b) = plt.subplots(2, 1, figsize=(6.4, 4.8), sharex=True, gridspec_kw=dict(height_ratios=[1.3, 1]))
    a.axhline(s.R_REF, color="gray", ls=":", lw=1.5)
    a.plot(tt, s.v_linear_exata(tt), color=COR["exata"], label="v(t) exata")
    a.plot(t, xl[:, 0], "o", color=COR["rk4"], ms=5, label="RK4 (h = 0,1 s)")
    a.set_ylabel("v (V)")
    a.legend(loc="lower right", frameon=False, fontsize=13)
    b.axhspan(s.U_MAX, 6.5, color=COR["euler"], alpha=0.15, lw=0)
    b.text(4.9, 5.75, "o PWM não entrega", color=COR["euler"], fontsize=14, ha="right", va="center")
    b.plot(t, ul, color=COR["exata"], label="u pedido pelo PI")
    b.set_ylim(2.5, 6.5)
    b.set_ylabel("u (V)")
    b.set_xlabel("t (s)")
    virgula(a, b)
    salva(fig, "rcpi_linear.svg")


def rcpi_fases():
    h, T = 1e-3, 3.0
    t, xs = rk4(s.f_rcpi(sat=True), np.zeros(2), h, T)
    us = s.u_rcpi(xs, sat=True)
    t_star = t[1:][np.argmax(s.u_rcpi(xs, sat=False)[1:] < s.U_MAX)]
    fig, (a, b) = plt.subplots(2, 1, figsize=(6.4, 5), sharex=True)
    for ax in (a, b):
        ax.axvspan(0, t_star, color=COR["euler"], alpha=0.12, lw=0)
        ax.axvline(t_star, color=COR["euler"], lw=1.5)
    a.axhline(s.R_REF, color="gray", ls=":", lw=1.5)
    a.plot(t, xs[:, 0], color=COR["rk4"])
    a.text(t_star / 2, 3.75, "fase 1", ha="center", color=COR["euler"], fontsize=15, weight="bold")
    a.text((t_star + T) / 2, 3.75, "fase 2", ha="center", color=COR["rk4"], fontsize=15, weight="bold")
    a.set_ylim(0, 4.3)
    a.set_ylabel("v (V)")
    b.plot(t, us, color=COR["rk4"])
    b.text(t_star / 2, 4.4, "travado\nem 5 V", ha="center", va="top", color=COR["euler"], fontsize=13)
    b.text((t_star + T) / 2, 4.4, "PI atuando", ha="center", va="top", color=COR["rk4"], fontsize=13)
    b.text(t_star + 0.05, 5.2, f"t* ≈ {t_star:.2f} s".replace(".", ","), color=COR["euler"], fontsize=14)
    b.set_ylim(2.5, 5.8)
    b.set_ylabel("u (V)")
    b.set_xlabel("t (s)")
    virgula(a, b)
    salva(fig, "rcpi_fases.svg")


def rcpi_simulacao():
    h, T = 1e-3, 5.0
    t, xs = rk4(s.f_rcpi(sat=True), np.zeros(2), h, T)
    _, xl = rk4(s.f_rcpi(sat=False), np.zeros(2), h, T)
    us, ul = s.u_rcpi(xs, sat=True), s.u_rcpi(xl, sat=False)
    t_star = t[1:][np.argmax(s.u_rcpi(xs, sat=False)[1:] < s.U_MAX)]
    fig, (a, b) = plt.subplots(2, 1, figsize=(6.4, 4.8), sharex=True, gridspec_kw=dict(height_ratios=[1.3, 1]))
    a.axhline(s.R_REF, color="gray", ls=":", lw=1.5)
    a.plot(t, xl[:, 0], "--", color=COR["exata"], lw=2, label=f"sem saturação (pico {xl[:, 0].max():.2f} V)".replace(".", ","))
    a.plot(t, xs[:, 0], color=COR["rk4"], label=f"com saturação (pico {xs[:, 0].max():.2f} V)".replace(".", ","))
    a.set_ylabel("v (V)")
    a.legend(loc="lower right", frameon=False, fontsize=13)
    b.axhline(s.U_MAX, color="gray", ls=":", lw=1.5)
    b.plot(t, ul, "--", color=COR["exata"], lw=2, label="u pedido pelo PI linear")
    b.plot(t, us, color=COR["rk4"], label="u aplicado (PWM 0–5 V)")
    b.axvline(t_star, color=COR["euler"], lw=1.5)
    b.text(t_star + 0.08, 5.6, f"t* ≈ {t_star:.2f} s".replace(".", ","), color=COR["euler"], fontsize=16)
    b.set_ylabel("u (V)")
    b.set_xlabel("t (s)")
    b.legend(loc="center right", frameon=False, fontsize=13)
    virgula(a, b)
    salva(fig, "rcpi_simulacao.svg")


def rcpi_sim_vs_real():
    if not CSV.exists():
        print(f"aviso: {CSV.relative_to(RAIZ)} não existe; rcpi_sim_vs_real.svg não foi gerada")
        return
    d = np.loadtxt(CSV, delimiter=",", skiprows=1)
    tm, vm = d[:, 0] - d[0, 0], d[:, 1]
    t, xs = rk4(s.f_rcpi(sat=True), np.zeros(2), 1e-3, tm[-1])
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(tm, vm, ".", color="gray", ms=5, label="medição (Arduino)")
    ax.plot(t, xs[:, 0], color=COR["rk4"], label="simulação RK4")
    ax.set_xlabel("t (s)")
    ax.set_ylabel("v (V)")
    virgula(ax)
    ax.legend(loc="lower right", frameon=False)
    salva(fig, "rcpi_sim_vs_real.svg")


if __name__ == "__main__":
    euler_tangente()
    euler_acumulo()
    heun_inclinacoes()
    rk4_inclinacoes()
    desvio_comparado()
    rlc_precisao()
    rlc_convergencia()
    rlc_estabilidade()
    regioes_estabilidade()
    rcpi_linear()
    rcpi_fases()
    rcpi_simulacao()
    rcpi_sim_vs_real()
