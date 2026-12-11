"""Modelo de viga bicapa mediante PyMAPDL."""
import math
from malla_2d import crear_malla, fuerzas_superiores


def propiedades(mapdl, p, Ec):
    # Elemento, formulacion y espesor
    mapdl.et(1, "PLANE182")
    mapdl.keyopt(1, 1, p["keyopt_1"])
    mapdl.keyopt(1, 3, p["keyopt_3"])
    mapdl.r(1, p["b_mm"])

    # Material 1: madera
    mapdl.mp("EX", 1, p["Em_MPa"])
    mapdl.mp("PRXY", 1, p["num"])

    # Material 2: hormigon
    mapdl.mp("EX", 2, Ec)
    mapdl.mp("PRXY", 2, p["nuc"])

    mapdl.type(1)
    mapdl.real(1)


def contorno_y_carga(mapdl, malla, q):
    mapdl.allsel("ALL")

    # Apoyo articulado A
    mapdl.d(int(malla.apoyo_a), "UX", 0)
    mapdl.d(int(malla.apoyo_a), "UY", 0)

    # Apoyo movil B
    mapdl.d(int(malla.apoyo_b), "UY", 0)

    # Fuerzas nodales equivalentes
    for nodo, fuerza in fuerzas_superiores(malla, q):
        mapdl.f(int(nodo), "FY", float(fuerza))

    mapdl.allsel("ALL")


def extraer(mapdl, malla):
    mapdl.allsel("ALL")

    # Desplazamiento vertical y reacciones
    uy = mapdl.get_value(
        "NODE", int(malla.consulta_u), "U", "Y"
    )
    RAy = mapdl.get_value(
        "NODE", int(malla.apoyo_a), "RF", "FY"
    )
    RBy = mapdl.get_value(
        "NODE", int(malla.apoyo_b), "RF", "FY"
    )

    # Tension longitudinal en madera
    mapdl.esel("S", "MAT", "", 1)
    mapdl.nsle("S")
    sx_m = mapdl.get_value(
        "NODE", int(malla.consulta_m), "S", "X"
    )
    mapdl.allsel("ALL")

    # Tension longitudinal en hormigon
    mapdl.esel("S", "MAT", "", 2)
    mapdl.nsle("S")
    sx_c = mapdl.get_value(
        "NODE", int(malla.consulta_c), "S", "X"
    )
    mapdl.allsel("ALL")

    return {
        "u_c_mm": float(uy),
        "RAy_N": float(RAy),
        "RBy_N": float(RBy),
        "sx_m_MPa": float(sx_m),
        "sx_c_MPa": float(sx_c)
    }


# Funcion de ejecucion suministrada
def ejecutar_caso(mapdl, p, malla_data, q, Ec, log_path):
    mapdl.finish()
    mapdl.clear()
    mapdl.prep7()

    propiedades(mapdl, p, Ec)

    m = crear_malla(
        malla_data["nx"],
        malla_data["nym"],
        malla_data["nyc"],
        p["L_mm"],
        p["hm_mm"],
        p["hc_mm"]
    )

    # Geometria y conectividad suministradas
    with mapdl.non_interactive:
        for nid, x, y in m.nodos:
            mapdl.n(int(nid), float(x), float(y), 0.)

        for eid, mat, n1, n2, n3, n4 in m.elementos:
            mapdl.mat(int(mat))
            mapdl.e(int(n1), int(n2), int(n3), int(n4))

    contorno_y_carga(mapdl, m, q)

    mapdl.allsel("ALL")
    mapdl.finish()
    mapdl.slashsolu()

    mapdl.antype("STATIC")
    mapdl.nlgeom("OFF")
    mapdl.outres("ALL", "ALL")

    response = mapdl.solve()
    log_path.write_text(str(response), encoding="utf-8")

    mapdl.finish()
    mapdl.post1()
    mapdl.set("LAST")
    mapdl.rsys(0)
    mapdl.allsel("ALL")

    out = extraer(mapdl, m)

    for key in [
        "u_c_mm", "RAy_N", "RBy_N",
        "sx_m_MPa", "sx_c_MPa"
    ]:
        if key not in out or not math.isfinite(float(out[key])):
            raise ValueError("Salida ausente/no finita: " + key)

    mapdl.allsel("ALL")
    mapdl.finish()

    return dict(
        out,
        nelem=len(m.elementos),
        nnodos=len(m.nodos)
    )