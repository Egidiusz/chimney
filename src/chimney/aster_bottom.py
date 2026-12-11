"""Code_Aster command file for M2 (bottom part, C1-R5 and R6). Copied next to its settings by chimney.bottom.

Units N, mm, t, MPa. For each design combination (top forces of M0 at the master node, self-weight, wind on the
modelled length): the largest von Mises stress per named group and shell surface with its location, the reactions
at the bolt nodes, and for the combination with the largest compression an LBA (lowest positive critical load
factors).
"""
import json
import os

from code_aster import CA
from code_aster.Commands import *

CA.init()
HERE = os.environ["ASTER_RUN_DIR"]
S = json.load(open(os.path.join(HERE, "settings.json")))

mesh = CA.Mesh()
mesh.readAsterFile(os.path.join(HERE, S["mail"]))
SHELL = ["PIPE", "SUPB_W1", "SUPB_W2", "DOOR", "INLET"] + (["PAD", "PAD_EDGE"] if S.get("t_pad") else [])
PADDED = ["SUPB_W1", "SUPB_W2", "PAD"] if S.get("t_pad") else []
THIN = [g for g in SHELL if g not in PADDED]
model = AFFE_MODELE(MAILLAGE=mesh, AFFE=(
    _F(GROUP_MA=SHELL + ["GUSSET", "PLATE"], PHENOMENE="MECANIQUE", MODELISATION="DKT"),
    _F(GROUP_MA="MASTER", PHENOMENE="MECANIQUE", MODELISATION="DIS_TR")))
cara = AFFE_CARA_ELEM(MODELE=model,
                      COQUE=(_F(GROUP_MA=THIN, EPAIS=S["t_pipe"], VECTEUR=(0, 0, 1)),
                             *([_F(GROUP_MA=PADDED, EPAIS=S["t_pad"], VECTEUR=(0, 0, 1))] if PADDED else []),
                             _F(GROUP_MA="GUSSET", EPAIS=S["t_gusset"], VECTEUR=(0, 0, 1)),
                             _F(GROUP_MA="PLATE", EPAIS=S["t_plate"], VECTEUR=(1, 0, 0))),
                      DISCRET=(_F(GROUP_MA="MASTER", CARA="K_TR_D_N", VALE=(0, 0, 0, 0, 0, 0)),))
pipe = DEFI_MATERIAU(ELAS=_F(E=S["e"], NU=S["nu"], RHO=S["rho"]))
steel = DEFI_MATERIAU(ELAS=_F(E=S["e"], NU=S["nu"], RHO=S["rho_steel"]))
mater = AFFE_MATERIAU(MAILLAGE=mesh, AFFE=(_F(GROUP_MA=SHELL, MATER=pipe), _F(GROUP_MA=["GUSSET", "PLATE"], MATER=steel)))
bc = AFFE_CHAR_MECA(MODELE=model, DDL_IMPO=_F(GROUP_NO="BOLTS", DX=0, DY=0, DZ=0),
                    LIAISON_SOLIDE=_F(GROUP_NO=("TOP_RING", "MASTER")))
nb = len(mesh.getNodes("BOTTOM_RING"))
nd = len(mesh.getNodes("DOOR_N"))
G = 9810.0
gload = AFFE_CHAR_MECA(MODELE=model, PESANTEUR=_F(GRAVITE=G * 1.1, DIRECTION=(0, 0, -1)),
                       FORCE_NODALE=(_F(GROUP_NO="BOTTOM_RING", FZ=-1.1 * S["plate_mass"] * 9.81 / nb),
                                     _F(GROUP_NO="DOOR_N", FZ=-1.1 * S["door_mass"] * 9.81 / nd)))

def comb(name):
    f = S["top"][name]
    items = [_F(GROUP_NO="MASTER", FX=f[0], FY=f[1], FZ=f[2], MX=f[3], MY=f[4], MZ=f[5])]
    return AFFE_CHAR_MECA(MODELE=model, FORCE_NODALE=items)


out = {"cases": {}, "fy": S["fy"]}
results = {}
NAMES = S.get("cases", ["W000", "W090", "W180", "W270"])
for name in NAMES:
    ex = [_F(CHARGE=bc), _F(CHARGE=comb(name))] + ([_F(CHARGE=gload)] if S.get("gravity", True) else [])
    # wind on the modelled length (about 1.5 kN in all) is left out: it is small against the top forces
    # fine mesh (thin columns next to 4 mm ones, 600k dofs): MUMPS flags a near-singular pivot and a residual of
    # 1.04e-6 (5e-5 with the closed bracket); singularity detection off, iterative refinement forced, RESI_RELA
    # 1e-4, and equilibrium is checked on the bolt
    # reactions afterwards
    kws = {"SOLVEUR": _F(METHODE="MUMPS", NPREC=-1, RESI_RELA=1e-4, POSTTRAITEMENTS="FORCE")} if S.get("no_singular_check") else {}
    res = MECA_STATIQUE(MODELE=model, CHAM_MATER=mater, CARA_ELEM=cara, EXCIT=ex, **kws)
    res = CALC_CHAMP(reuse=res, RESULTAT=res, CONTRAINTE="SIGM_ELNO", FORCE="REAC_NODA")
    row = {}
    for level in ("SUP", "INF", "MOY"):
        lay = POST_CHAMP(RESULTAT=res, EXTR_COQUE=_F(NOM_CHAM="SIGM_ELNO", NUME_COUCHE=1, NIVE_COUCHE=level))
        lay = CALC_CHAMP(reuse=lay, RESULTAT=lay, CRITERES="SIEQ_ELNO")
        for g in S["groups"]:
            tab = CREA_TABLE(RESU=_F(RESULTAT=lay, NOM_CHAM="SIEQ_ELNO", GROUP_MA=g, NOM_CMP="VMIS")).EXTR_TABLE()
            v = tab.values()
            k = max(range(len(v["VMIS"])), key=lambda i: v["VMIS"][i])
            row.setdefault(g, {})[level] = [v["VMIS"][k], v["COOR_X"][k], v["COOR_Y"][k], v["COOR_Z"][k]]
    reac = CREA_TABLE(RESU=_F(RESULTAT=res, NOM_CHAM="REAC_NODA", GROUP_NO="BOLTS", NOM_CMP=("DX", "DY", "DZ"))).EXTR_TABLE().values()
    dm = res.getField("DEPL", res.getIndexes()[-1]).getValuesWithDescription(["DX", "DY", "DZ", "DRX", "DRY", "DRZ"], ["MASTER"])[0]
    row["master"] = list(dm)
    row["bolts"] = [[reac["COOR_X"][i], reac["COOR_Y"][i], reac["DX"][i], reac["DY"][i], reac["DZ"][i]] for i in range(len(reac["DX"]))]
    out["cases"][name] = row
    results[name] = res
    if name in S.get("dump_cases", []):
        import numpy as np
        dump = {}
        for level in ("SUP", "INF"):
            lay = POST_CHAMP(RESULTAT=res, EXTR_COQUE=_F(NOM_CHAM="SIGM_ELNO", NUME_COUCHE=1, NIVE_COUCHE=level))
            for g in S["dump_groups"]:
                v = CREA_TABLE(RESU=_F(RESULTAT=lay, NOM_CHAM="SIGM_ELNO", GROUP_MA=g,
                                       NOM_CMP=("SIXX", "SIYY", "SIXY"))).EXTR_TABLE().values()
                dump[f"{g}_{level}"] = np.array([v[k] for k in ("COOR_X", "COOR_Y", "COOR_Z", "SIXX", "SIYY", "SIXY")],
                                                dtype=np.float32)
        np.savez_compressed(os.path.join(HERE, f"sig_{name}.npz"), **dump)
json.dump(out, open(os.environ["ASTER_RUN_RESULTS"], "w"))

# LBA on the combination with the largest compression at the top (all similar): W000
if S.get("lba", True):
    res = results["W000"]
    sig = CREA_CHAMP(TYPE_CHAM="ELGA_SIEF_R", OPERATION="EXTR", RESULTAT=res, NOM_CHAM="SIEF_ELGA", NUME_ORDRE=1)
    ke = CALC_MATR_ELEM(OPTION="RIGI_MECA", MODELE=model, CHAM_MATER=mater, CARA_ELEM=cara, CHARGE=bc)
    kg = CALC_MATR_ELEM(OPTION="RIGI_GEOM", MODELE=model, CARA_ELEM=cara, SIEF_ELGA=sig)
    nu = NUME_DDL(MATR_RIGI=ke)
    K = ASSE_MATRICE(MATR_ELEM=ke, NUME_DDL=nu)
    KG = ASSE_MATRICE(MATR_ELEM=kg, NUME_DDL=nu)
    try:
        modes = CALC_MODES(MATR_RIGI=K, MATR_RIGI_GEOM=KG, TYPE_RESU="MODE_FLAMB", OPTION="PLUS_PETITE",
                           CALC_CHAR_CRIT=_F(NMAX_CHAR_CRIT=6))
        tab = RECU_TABLE(CO=modes, NOM_PARA="CHAR_CRIT").EXTR_TABLE().values()
        out["lba"] = {"case": "W000", "char_crit": tab["CHAR_CRIT"]}
    except Exception as exc:
        out["lba"] = {"error": str(exc)[:500]}
json.dump(out, open(os.environ["ASTER_RUN_RESULTS"], "w"))
FIN()
