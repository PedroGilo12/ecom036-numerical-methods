import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from metodos import euler, heun, rk4  # noqa: E402
import sistemas as s  # noqa: E402

T = 8e-3
HS = [40e-6, 20e-6, 10e-6, 5e-6]


def erro(metodo, h):
    t, x = metodo(s.f_rlc, np.zeros(2), h, T)
    return np.max(np.abs(x[:, 1] - s.vc_exata(t)))


# Tabela do CLAUDE.md (valores arredondados)
TABELA = {euler: [1.87, 0.825, 0.392, 0.191], rk4: [5.04e-5, 3.13e-6, 1.95e-7, 1.22e-8]}


@pytest.mark.parametrize("metodo", [euler, rk4])
def test_tabela(metodo):
    for h, ref in zip(HS, TABELA[metodo]):
        assert erro(metodo, h) == pytest.approx(ref, rel=0.01)


@pytest.mark.parametrize("metodo,razao", [(euler, 2), (heun, 4), (rk4, 16)])
def test_ordem(metodo, razao):
    e = [erro(metodo, h) for h in HS]
    for a, b in zip(e, e[1:]):
        assert a / b == pytest.approx(razao, rel=0.15)


def test_estabilidade_euler():
    assert erro(euler, 110e-6) > 10      # diverge (limite 100 µs)
    assert erro(euler, 90e-6) < 10       # limitado
    assert 2 * s.alpha / s.wn**2 == pytest.approx(100e-6)


def test_rcpi_windup():
    t, x = rk4(s.f_rcpi(sat=True), np.zeros(2), 1e-3, 5.0)
    u = s.u_rcpi(x, sat=False)
    t_star = t[1:][np.argmax(u[1:] < s.U_MAX)]
    assert t_star == pytest.approx(0.83, abs=0.01)
    assert x[:, 0].max() == pytest.approx(3.37, abs=0.01)
    assert s.t_star_eq(t_star) == pytest.approx(0, abs=0.01)
    t1 = t[t < t_star]
    assert np.allclose(x[t < t_star, 0], 5 * (1 - np.exp(-t1 / s.TAU)), atol=1e-9)  # fase 1 analítica
    _, xl = rk4(s.f_rcpi(sat=False), np.zeros(2), 1e-3, 5.0)
    assert xl[:, 0].max() == pytest.approx(3.24, abs=0.01)


def test_rcpi_linear_exata():
    t, x = rk4(s.f_rcpi(sat=False), np.zeros(2), 1e-3, 5.0)
    assert np.allclose(x[:, 0], s.v_linear_exata(t), atol=1e-9)
    assert s.v_linear_exata(t).max() == pytest.approx(3.24, abs=0.01)
