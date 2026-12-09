"""Code_Aster command file for M3, MNA (materially nonlinear, small displacements) of the guide lug (C1-R5b).

EN 1993-1-6 8.4 (LS1 by MNA): the plastic reference resistance ratio r_Rpl is the load factor on the design guide
force at which the model stops converging or the head displacement runs away. Elastic-plastic von Mises material
with fy and a near-zero hardening (E/10000), five layers through every shell. Writes the load factor and head
displacement of every converged step.
"""
import json
import os

from code_aster import CA
from code_aster.Commands import *

CA.init()
HERE = os.environ["ASTER_RUN_DIR"]
S = json.load(open(os.path.join(HERE, "settings.json")))
CASE = S.get("mna_case", "T")

mesh = CA.Mesh()
mesh.readAsterFile(os.path.join(HERE, S["mail"]))
ALL = ["PIPE", "SHELL_ROOT", "LUG", "LUG_ROOT", "HEAD"] + (["PAD"] if S.get("t_pad") else [])
model = AFFE_MODELE(MAILLAGE=mesh, AFFE=_F(GROUP_MA=ALL, PHENOMENE="MECANIQUE", MODELISATION="DKT"))
cara = AFFE_CARA_ELEM(MODELE=model, COQUE=(
    *([_F(GROUP_MA="PIPE", EPAIS=S["t_pipe"], VECTEUR=(0, 0, 1), COQUE_NCOU=5),
      _F(GROUP_MA=("PAD", "SHELL_ROOT"), EPAIS=S["t_pad"], VECTEUR=(0, 0, 1), COQUE_NCOU=5)] if S.get("t_pad") else
     [_F(GROUP_MA=("PIPE", "SHELL_ROOT"), EPAIS=S["t_pipe"], VECTEUR=(0, 0, 1), COQUE_NCOU=5)]),
    _F(GROUP_MA=("LUG", "LUG_ROOT"), EPAIS=S["t_lug"], VECTEUR=(0, 0, 1), COQUE_NCOU=5),
    _F(GROUP_MA="HEAD", EPAIS=S["t_head"], VECTEUR=(0, 0, 1), COQUE_NCOU=5)))
steel = DEFI_MATERIAU(ELAS=_F(E=S["e"], NU=S["nu"]),
                      ECRO_LINE=_F(D_SIGM_EPSI=S["e"] / 10000.0, SY=S["fy"]))
mater = AFFE_MATERIAU(MAILLAGE=mesh, AFFE=_F(TOUT="OUI", MATER=steel))
bc = AFFE_CHAR_MECA(MODELE=model, DDL_IMPO=_F(GROUP_NO="ENDS", DX=0, DY=0, DZ=0, DRX=0, DRY=0, DRZ=0))

F, mu = S["F"], S["mu"]
nP = len(mesh.getNodes("HEAD_EDGE_P"))
nM = len(mesh.getNodes("HEAD_EDGE_M"))
if CASE == "T":
    forces = [_F(GROUP_NO="HEAD_EDGE_P", FY=-F / nP, FZ=mu * F / nP)]
else:
    forces = [_F(GROUP_NO="HEAD_EDGE_P", FX=F / 2 / nP, FZ=mu * F / 2 / nP),
              _F(GROUP_NO="HEAD_EDGE_M", FX=F / 2 / nM, FZ=mu * F / 2 / nM)]
load = AFFE_CHAR_MECA(MODELE=model, FORCE_NODALE=forces)
ramp = DEFI_FONCTION(NOM_PARA="INST", VALE=(0.0, 0.0, 10.0, 10.0))
times = DEFI_LIST_REEL(DEBUT=0.0, INTERVALLE=_F(JUSQU_A=4.0, PAS=0.05))
steps = DEFI_LIST_INST(DEFI_LIST=_F(LIST_INST=times),
                       ECHEC=_F(EVENEMENT="ERREUR", ACTION="DECOUPE", SUBD_METHODE="MANUEL", SUBD_PAS=4,
                                SUBD_NIVEAU=4))
history = []
res = None
t_end = 0.0
for target in [0.25 * k for k in range(1, 17)]:
    kw = dict(MODELE=model, CHAM_MATER=mater, CARA_ELEM=cara,
              EXCIT=(_F(CHARGE=bc), _F(CHARGE=load, FONC_MULT=ramp)),
              COMPORTEMENT=_F(RELATION="VMIS_ISOT_LINE", DEFORMATION="PETIT"),
              NEWTON=_F(MATRICE="TANGENTE", REAC_ITER=1),
              CONVERGENCE=_F(RESI_GLOB_RELA=1e-6, ITER_GLOB_MAXI=30),
              INCREMENT=_F(LIST_INST=steps, INST_FIN=target))
    try:
        if res is None:
            res = STAT_NON_LINE(**kw)
        else:
            res = STAT_NON_LINE(reuse=res, ETAT_INIT=_F(EVOL_NOLI=res), **kw)
    except Exception as exc:  # no convergence: the limit load is passed
        history.append({"stop": float(target), "reason": str(exc)[:300]})
        break
    t_end = target
out = {"case": CASE, "F": F, "fy": S["fy"], "steps": [], "history": history}
if res is not None:
    for i in res.getIndexes():
        t = res.getTime(i)
        d = res.getField("DEPL", i).getValuesWithDescription(["DX", "DY"], ["HEAD_EDGE_P"])[0]
        out["steps"].append([t, max(abs(x) for x in d)])
json.dump(out, open(os.environ["ASTER_RUN_RESULTS"], "w"))
FIN()
