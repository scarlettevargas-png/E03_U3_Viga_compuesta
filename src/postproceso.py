"""Verificaciones y figuras a partir de resultados reales del solver."""
import argparse
import csv
import json
import math
from pathlib import Path
from collections import defaultdict

from referencia import referencia
from malla_2d import crear_malla, fuerzas_superiores

ROOT = Path(__file__).resolve().parents[1]
VARS = {'u_c_mm': 'mm', 'RAy_N': 'N', 'RBy_N': 'N',
        'sx_m_MPa': 'MPa', 'sx_c_MPa': 'MPa'}
ABS = {'mm': 1e-8, 'N': 1e-5, 'MPa': 1e-8}


def leer(ruta):
    with ruta.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if r['estado'] == 'ok':
            for k in [*VARS, 'q_N_mm', 'Ec_MPa', 'nelem']:
                r[k] = float(r[k])
                if not math.isfinite(r[k]):
                    raise ValueError(f"{r['caso']}: {k} no finito")
    return rows


def guardar(ruta, filas, campos):
    with ruta.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)


def analizar(conv, param, apdl, p, destino):
    verificaciones = []

    def registrar(caso, prueba, valor, ref, tol, unidad, cumple, obs=''):
        verificaciones.append(dict(caso=caso, prueba=prueba, valor=valor,
            referencia=ref, tolerancia=tol, unidad=unidad, cumple=cumple,
            observacion=obs))

    def comparar(caso, prueba, valor, ref, tol, unidad, obs=''):
        if abs(ref) <= ABS[unidad]:
            error = abs(valor-ref)
            limite, medida = ABS[unidad], unidad
        else:
            error = 100*abs(valor-ref)/abs(ref)
            limite, medida = tol, '%'
        estado = 'informativo' if tol is None else ('si' if error <= limite else 'no')
        registrar(caso, prueba, error, 0, '' if tol is None else limite,
                  medida, estado, f'{obs}; calculado={valor:.10g}; comparado={ref:.10g}')

    for r in conv + param:
        caso = r['caso']
        if r['estado'] != 'ok':
            registrar(caso, 'ejecucion', '', '', '', '', 'no evaluado', r['error'])
            continue
        q, ec = r['q_N_mm'], r['Ec_MPa']
        m = crear_malla(int(r['nx']), int(r['nym']), int(r['nyc']),
                       p['L_mm'], p['hm_mm'], p['hc_mm'])
        carga = sum(f for _, f in fuerzas_superiores(m, q))
        comparar(caso, 'resultante nodal prevista', carga, -q*p['L_mm'], 1e-8, 'N',
                 'Distribucion calculada, no lectura del solver')
        comparar(caso, 'equilibrio vertical', r['RAy_N']+r['RBy_N'], q*p['L_mm'], 0.1, 'N')
        ref = referencia(p, q, ec)
        ref['u_c_mm'] = -ref['flecha_mm']
        for k, unidad in VARS.items():
            comparar(caso, 'Euler-Bernoulli '+k, r[k], ref[k], None, unidad,
                     'Referencia analitica; sin umbral de identidad')

    mallas = {r['malla']: r for r in conv if r['estado'] == 'ok'}
    if apdl is not None and 'M1' in mallas:
        m1 = mallas['M1']
        comparar('APDL_M1', 'equilibrio vertical', apdl['RAY']+apdl['RBY'],
                 p['q_N_mm']*p['L_mm'], 0.1, 'N')
        for k, a in zip(VARS, ['UMID','RAY','RBY','SXM','SXC']):
            comparar('M1', 'APDL vs PyMAPDL '+k, apdl[a], m1[k], 0.1, VARS[k],
                     'Criterio de equivalencia propuesto: 0.1 %')
    else:
        registrar('M1','equivalencia APDL-PyMAPDL','','','','','no evaluado','Faltan resultados validos')

    tabla = []
    for nombre in ['M1','M2','M3']:
        r = mallas.get(nombre)
        if r:
            tabla.append({k:r[k] for k in ['malla','nelem',*VARS]})
    for anterior, fina in [('M1','M2'),('M2','M3')]:
        for k, tol in [('u_c_mm',2),('sx_m_MPa',5),('sx_c_MPa',5)]:
            if anterior in mallas and fina in mallas:
                comparar(anterior+'-'+fina, 'cambio '+k, mallas[anterior][k],
                         mallas[fina][k], tol if fina=='M3' else None, VARS[k])
            else:
                registrar(anterior+'-'+fina,'cambio '+k,'','','','','no evaluado','Falta una malla valida')

    grupos = defaultdict(list)
    for r in param:
        if r['estado']=='ok':
            grupos[(r['malla'],r['Ec_MPa'])].append(r)
    for grupo in grupos.values():
        base = next((r for r in grupo if math.isclose(r['q_N_mm'],p['q_N_mm'])),None)
        for r in grupo:
            if base is None:
                registrar(r['caso'],'linealidad','','','','','no evaluado','Falta caso q base')
            elif r is not base:
                for k, unidad in VARS.items():
                    comparar(r['caso'],'linealidad '+k,r[k],base[k]*r['q_N_mm']/base['q_N_mm'],
                             0.1,unidad,'Criterio propuesto: 0.1 %')
    if not param:
        registrar('barrido','linealidad','','','','','no evaluado','Sin resultados parametricos')

    destino.mkdir(parents=True,exist_ok=True)
    guardar(destino/'verificacion.csv',verificaciones,
            ['caso','prueba','valor','referencia','tolerancia','unidad','cumple','observacion'])
    guardar(destino/'tabla_convergencia.csv',tabla,['malla','nelem',*VARS])
    graficar(tabla, grupos, destino)


def graficar(tabla, grupos, destino):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for nombre in ['convergencia.png','sensibilidad.png']:
        (destino/nombre).unlink(missing_ok=True)
    if tabla:
        fig, ejes = plt.subplots(1,3,figsize=(10,3.4))
        for ax,k,titulo in zip(ejes,['u_c_mm','sx_m_MPa','sx_c_MPa'],['UY [mm]','SX madera [MPa]','SX hormigon [MPa]']):
            ax.plot([r['nelem'] for r in tabla],[r[k] for r in tabla],'o-')
            ax.set(xlabel='Elementos',ylabel=titulo); ax.grid(alpha=.3)
        fig.tight_layout(); fig.savefig(destino/'convergencia.png',dpi=200); plt.close(fig)
    if grupos:
        fig,ejes=plt.subplots(1,3,figsize=(10,3.4))
        for (malla,ec), grupo in sorted(grupos.items()):
            grupo=sorted(grupo,key=lambda r:r['q_N_mm'])
            for ax,k,titulo in zip(ejes,['u_c_mm','sx_m_MPa','sx_c_MPa'],['UY [mm]','SX madera [MPa]','SX hormigon [MPa]']):
                ax.plot([r['q_N_mm'] for r in grupo],[r[k] for r in grupo],'o-',label=f'{malla}, E={ec:g} MPa')
                ax.set(xlabel='q [N/mm]',ylabel=titulo); ax.grid(alpha=.3)
        ejes[0].legend(fontsize=7); fig.tight_layout(); fig.savefig(destino/'sensibilidad.png',dpi=200); plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--conv',type=Path,required=True,help='CSV de convergencia')
    parser.add_argument('--param',type=Path,help='CSV parametrico')
    parser.add_argument('--apdl',type=Path,help='JSON del caso APDL')
    args=parser.parse_args()
    p=json.loads((ROOT/'datos/modelo.json').read_text())
    conv=leer(args.conv); param=leer(args.param) if args.param else []
    for ruta in [args.conv,args.param]:
        if ruta is not None and json.loads((ruta.parent/'modelo.json').read_text()) != p:
            raise ValueError('Datos de modelo distintos: '+str(ruta))
    for r in conv:
        if r['estado']=='ok' and (r['q_N_mm'] != p['q_N_mm'] or r['Ec_MPa'] != p['Ec_MPa']):
            raise ValueError('Convergencia con entradas distintas al caso base')
    if len({r['malla'] for r in param})>1:
        raise ValueError('El barrido debe mantener una unica malla')
    apdl=json.loads(args.apdl.read_text()) if args.apdl else None
    analizar(conv,param,apdl,p,ROOT/'salidas')
    print('Postproceso guardado en', ROOT/'salidas')


if __name__=='__main__':
    main()
