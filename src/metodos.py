"""Métodos de passo fixo para x' = f(t, x). Todos retornam (t, x)."""
import numpy as np


def _integra(passo, f, x0, h, T):
    n = round(T / h)
    t = np.arange(n + 1) * h
    x = np.zeros((n + 1, np.size(x0)))
    x[0] = x0
    for k in range(n):
        x[k + 1] = passo(f, t[k], x[k], h)
    return t, x


def euler(f, x0, h, T):
    def passo(f, t, x, h):
        return x + h * f(t, x)
    return _integra(passo, f, x0, h, T)


def heun(f, x0, h, T):
    def passo(f, t, x, h):
        k1 = f(t, x)
        k2 = f(t + h, x + h * k1)
        return x + h / 2 * (k1 + k2)
    return _integra(passo, f, x0, h, T)


def rk4(f, x0, h, T):
    def passo(f, t, x, h):
        k1 = f(t, x)
        k2 = f(t + h / 2, x + h / 2 * k1)
        k3 = f(t + h / 2, x + h / 2 * k2)
        k4 = f(t + h, x + h * k3)
        return x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return _integra(passo, f, x0, h, T)
