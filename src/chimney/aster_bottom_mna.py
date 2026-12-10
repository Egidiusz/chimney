"""Code_Aster command file for M2, MNA (materially nonlinear, small displacements) of the bottom part (C1-R5).

EN 1993-1-6 8.4 (LS1 by MNA): the design combination (settings mna_case: top forces and factored self-weight) is
raised proportionally; r_Rpl is the factor at which the master node displacement runs away. Elastic-plastic von
Mises material with fy and near-zero hardening, five layers through the shells.
"""
import json
import os

from code_aster import CA
from code_aster.Commands import *

CA.init()
HERE = os.environ["ASTER_RUN_DIR"]
S = json.load(open(os.path.join(HERE, "settings.json")))
NAME = S.get("mna_case", "W090")

mesh = CA.Mesh()
mesh.readAsterFile(os.path.join(HERE, S["mail"]))
SHELL = ["PIPE", "SUPB_W1", "SUPB_W2", "DOOR", "INLET"] + (["PAD", "PAD_EDGE"] if S.get("t_pad") else [])
PADDED = ["SUPB_W1", "SUPB_W2", "PAD"] if S.get("t_pad") else []
THIN = [g for g in SHELL if g not in PADDED]
model = AFFE_MODELE(MAILLAGE=mesh, AFFE=(
    _F(GROUP_MA=SHELL + ["GUSSET", "PLATE"], PHENOMENE="MECANIQUE", MODELISATION="DKT"),
    _F(GROUP_MA="MASTER", PHENOMENE="MECANIQUE", MODELISATION="DIS_TR")))
cara = AFFE_CARA_ELEM(MODELE=model,
                      COQUE=(_F(GROUP_MA=THIN, EPAIS=S["t_pipe"], VECTEUR=(0, 0, 1), COQUE_NCOU=5),
                             *([_F(GROUP_MA=PADDED, EPAIS=S["t_pad"], VECTEUR=(0, 0, 1), COQUE_NCOU=5)] if PADDED else []),
                             _F(GROUP_MA="GUSSET", EPAIS=S["t_gusset"], VECTEUR=(0, 0, 1), COQUE_NCOU=5),
                             _F(GROUP_MA="PLATE", EPAIS=S["t_plate"], VECTEUR=(1, 0, 0), COQUE_NCOU=5)),
                      DISCRET=(_F(GROUP_MA="MASTER", CARA="K_TR_D_N", VALE=(0, 0, 0, 0, 0, 0)),))
pipe = DEFI_MATERIAU(ELAS=_F(E=S["e"], NU=S["nu"], RHO=S["rho"]), ECRO_LINE=_F(D_SIGM_EPSI=S["e"] / 1e4, SY=S["fy"]))
steel = DEFI_MATERIAU(ELAS=_F(E=S["e"], NU=S["nu"], RHO=S["rho_steel"]), ECRO_LINE=_F(D_SIGM_EPSI=S["e"] / 1e4, SY=S["fy"]))
mater = AFFE_MATERIAU(MAILLAGE=mesh, AFFE=(_F(GROUP_MA=SHELL, MATER=pipe), _F(GROUP_MA=["GUSSET", "PLATE"], MATER=steel)))
bc = AFFE_CHAR_MECA(MODELE=model, DDL_IMPO=_F(GROUP_NO="BOLTS", DX=0, DY=0, DZ=0),
                    LIAISON_SOLIDE=_F(GROUP_NO=("TOP_RING", "MASTER")))
nb = len(mesh.getNodes("BOTTOM_RING"))
nd = len(mesh.getNodes("DOOR_N"))
f = S["top"][NAME]
load = AFFE_CHAR_MECA(MODELE=model, PESANTEUR=_F(GRAVITE=9810.0 * 1.1, DIRECTION=(0, 0, -1)),
                      FORCE_NODALE=(_F(GROUP_NO="BOTTOM_RING", FZ=-1.1 * S["plate_mass"] * 9.81 / nb),
                                    _F(GROUP_NO="DOOR_N", FZ=-1.1 * S["door_mass"] * 9.81 / nd),
                                    _F(GROUP_NO="MASTER", FX=f[0], FY=f[1], FZ=f[2], MX=f[3], MY=f[4], MZ=f[5])))
ramp = DEFI_FONCTION(NOM_PARA="INST", VALE=(0.0, 0.0, 10.0, 10.0))
times = DEFI_LIST_REEL(DEBUT=0.0, INTERVALLE=_F(JUSQU_A=6.0, PAS=0.1))
steps = DEFI_LIST_INST(DEFI_LIST=_F(LIST_INST=times),
                       ECHEC=_F(EVENEMENT="ERREUR", ACTION="DECOUPE", SUBD_METHODE="MANUEL", SUBD_PAS=4, SUBD_NIVEAU=4))
res = None
history = []
for target in [0.5 * k for k in range(1, 13)]:
    kw = dict(MODELE=model, CHAM_MATER=mater, CARA_ELEM=cara, EXCIT=(_F(CHARGE=bc), _F(CHARGE=load, FONC_MULT=ramp)),
              COMPORTEMENT=(_F(GROUP_MA=SHELL + ["GUSSET", "PLATE"], RELATION="VMIS_ISOT_LINE", DEFORMATION="PETIT"),
                            _F(GROUP_MA="MASTER", RELATION="ELAS")),
              NEWTON=_F(MATRICE="TANGENTE", REAC_ITER=1), CONVERGENCE=_F(RESI_GLOB_RELA=1e-6, ITER_GLOB_MAXI=30),
              INCREMENT=_F(LIST_INST=steps, INST_FIN=target))
    try:
        res = STAT_NON_LINE(**kw) if res is None else STAT_NON_LINE(reuse=res, ETAT_INIT=_F(EVOL_NOLI=res), **kw)
    except Exception as exc:
        history.append({"stop": target, "reason": str(exc)[:300]})
        break
out = {"case": NAME, "steps": [], "history": history}
if res is not None:
    for i in res.getIndexes():
        d = res.getField("DEPL", i).getValuesWithDescription(["DX", "DY", "DZ"], ["MASTER"])[0]
        out["steps"].append([res.getTime(i), max(abs(x) for x in d)])
json.dump(out, open(os.environ["ASTER_RUN_RESULTS"], "w"))
FIN()
