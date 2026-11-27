"""Sistemas do trabalho: RLC série (com solução exata) e RC + PI com PWM saturado."""
import numpy as np

# ---- RLC série: x = [i, vC] ----
R, L, C, V = 10.0, 10e-3, 10e-6, 10.0
A = np.array([[-R / L, -1 / L], [1 / C, 0.0]])
b = np.array([V / L, 0.0])
alpha = R / (2 * L)                    # 500 1/s
wn = 1 / np.sqrt(L * C)                # ≈ 3162 rad/s
wd = np.sqrt(wn**2 - alpha**2)         # ≈ 3122 rad/s
polos = np.linalg.eigvals(A)           # -alpha ± j wd


def f_rlc(t, x):
    return A @ x + b


def vc_exata(t):
    return V * (1 - np.exp(-alpha * t) * (np.cos(wd * t) + alpha / wd * np.sin(wd * t)))


def i_exata(t):
    return V / (L * wd) * np.exp(-alpha * t) * np.sin(wd * t)


# ---- RC + PI: s = [v, z], z = integral do erro ----
TAU, R_REF, KP, KI, U_MAX = 1.0, 3.0, 2.0, 4.0, 5.0


def u_rcpi(s, sat=True):
    v, z = s[..., 0], s[..., 1]
    u = KP * (R_REF - v) + KI * z
    return np.clip(u, 0.0, U_MAX) if sat else u


def f_rcpi(sat=True):
    def f(t, s):
        return np.array([(u_rcpi(s, sat) - s[0]) / TAU, R_REF - s[0]])
    return f


# ---- RC + PI: soluções analíticas (para comparar com o RK4) ----
_sig = (1 + KP) / (2 * TAU)                 # malha fechada linear: s² + 2σs + Ki/τ = 0
_w = np.sqrt(KI / TAU - _sig**2)


def v_linear_exata(t):
    """Resposta ao degrau r do PI linear (sem saturação)."""
    return R_REF * (1 - np.exp(-_sig * t) * (np.cos(_w * t) + (_sig - KP / TAU) / _w * np.sin(_w * t)))


def t_star_eq(t):
    """Fase 1 (u = U_MAX): a saturação termina na raiz de a + b t + c e^(-t/τ) = 0."""
    U = U_MAX
    a = KP * R_REF - KP * U + KI * U * TAU - U    # 11
    b = KI * (R_REF - U)                          # -8
    c = U * (KP - KI * TAU)                       # -10
    return a + b * t + c * np.exp(-t / TAU)
