"""Referencia Euler-Bernoulli, independiente del solver; unidades N-mm-MPa."""

def seccion(p, Ec):
    b = p["b_mm"]
    hm = p["hm_mm"]
    hc = p["hc_mm"]
    Em = p["Em_MPa"]

    # Areas y centroides
    Am = b * hm
    Ac = b * hc

    ym = hm / 2
    yc = hm + hc / 2

    # Eje neutro ponderado por E
    ybar = (Em * Am * ym + Ec * Ac * yc) / (Em * Am + Ec * Ac)

    # Inercias centroidales
    Im = b * hm**3 / 12
    Ic = b * hc**3 / 12

    # Rigidez equivalente a flexion
    D = (
        Em * (Im + Am * (ym - ybar)**2)
        + Ec * (Ic + Ac * (yc - ybar)**2)
    )

    return ybar, D


def referencia(p, q, Ec):
    L = p["L_mm"]
    hm = p["hm_mm"]
    hc = p["hc_mm"]
    Em = p["Em_MPa"]

    ybar, D = seccion(p, Ec)

    # Reacciones verticales
    RAy = q * L / 2
    RBy = q * L / 2

    # Momento maximo
    Mmax = q * L**2 / 8

    # Magnitud de la flecha maxima
    flecha = 5 * q * L**4 / (384 * D)

    # Tensiones longitudinales
    sx_m = -Em * Mmax * (hm / 2 - ybar) / D
    sx_c = -Ec * Mmax * (hm + hc / 2 - ybar) / D

    return {
        "flecha_mm": flecha,
        "RAy_N": RAy,
        "RBy_N": RBy,
        "sx_m_MPa": sx_m,
        "sx_c_MPa": sx_c
    }