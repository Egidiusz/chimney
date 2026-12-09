"""Code_Aster command file for M3 (guide lug, C1-R5b). Copied next to its settings by chimney.lug.

Units N, mm, MPa. Writes, per load case and shell surface, the largest von Mises stress in each named group.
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
ALL = ["PIPE", "SHELL_ROOT", "LUG", "LUG_ROOT", "HEAD"] + (["PAD"] if S.get("t_pad") else [])
model = AFFE_MODELE(MAILLAGE=mesh, AFFE=_F(GROUP_MA=ALL, PHENOMENE="MECANIQUE", MODELISATION="DKT"))
cara = AFFE_CARA_ELEM(MODELE=model, COQUE=(
    *([_F(GROUP_MA="PIPE", EPAIS=S["t_pipe"], VECTEUR=(0, 0, 1)),
      _F(GROUP_MA=("PAD", "SHELL_ROOT"), EPAIS=S["t_pad"], VECTEUR=(0, 0, 1))] if S.get("t_pad") else
     [_F(GROUP_MA=("PIPE", "SHELL_ROOT"), EPAIS=S["t_pipe"], VECTEUR=(0, 0, 1))]),
    _F(GROUP_MA=("LUG", "LUG_ROOT"), EPAIS=S["t_lug"], VECTEUR=(0, 0, 1)),
    _F(GROUP_MA="HEAD", EPAIS=S["t_head"], VECTEUR=(0, 0, 1))))
steel = DEFI_MATERIAU(ELAS=_F(E=S["e"], NU=S["nu"]))
mater = AFFE_MATERIAU(MAILLAGE=mesh, AFFE=_F(TOUT="OUI", MATER=steel))
bc = AFFE_CHAR_MECA(MODELE=model, DDL_IMPO=_F(GROUP_NO="ENDS", DX=0, DY=0, DZ=0, DRX=0, DRY=0, DRZ=0))

F, mu = S["F"], S["mu"]
nP = len(mesh.getNodes("HEAD_EDGE_P"))
nM = len(mesh.getNodes("HEAD_EDGE_M"))
cases = {
    # tangential: the head edge bears on the spacer pos 25
    "T": [_F(GROUP_NO="HEAD_EDGE_P", FY=-F / nP, FZ=mu * F / nP)],
    # radial: the two head edges bear on the lips pos 26 (pull) or the spacers (push); sign does not change VMIS
    "R": [_F(GROUP_NO="HEAD_EDGE_P", FX=F / 2 / nP, FZ=mu * F / 2 / nP),
          _F(GROUP_NO="HEAD_EDGE_M", FX=F / 2 / nM, FZ=mu * F / 2 / nM)],
}
out = {"F": F, "h": S["h"], "fy": S["fy"], "cases": {}}
for name, forces in cases.items():
    load = AFFE_CHAR_MECA(MODELE=model, FORCE_NODALE=forces)
    res = MECA_STATIQUE(MODELE=model, CHAM_MATER=mater, CARA_ELEM=cara, EXCIT=(_F(CHARGE=bc), _F(CHARGE=load)))
    res = CALC_CHAMP(reuse=res, RESULTAT=res, CONTRAINTE="SIGM_ELNO")
    row = {}
    for level in ("SUP", "INF", "MOY"):
        lay = POST_CHAMP(RESULTAT=res, EXTR_COQUE=_F(NOM_CHAM="SIGM_ELNO", NUME_COUCHE=1, NIVE_COUCHE=level))
        lay = CALC_CHAMP(reuse=lay, RESULTAT=lay, CRITERES="SIEQ_ELNO")
        for g in ("PIPE", "SHELL_ROOT", "LUG_ROOT", "LUG", "HEAD") + (("PAD",) if S.get("t_pad") else ()):
            tab = CREA_TABLE(RESU=_F(RESULTAT=lay, NOM_CHAM="SIEQ_ELNO", GROUP_MA=g, NOM_CMP="VMIS")).EXTR_TABLE()
            vals = tab.values()
            k = max(range(len(vals["VMIS"])), key=lambda i: vals["VMIS"][i])
            row.setdefault(g, {})[level] = vals["VMIS"][k]
            row[g][level + "_at"] = [vals[c][k] for c in ("COOR_X", "COOR_Y", "COOR_Z") if c in vals]
    disp = res.getField("DEPL", 1).getValuesWithDescription(["DX", "DY"], ["HEAD_EDGE_P"])[0]
    row["head_disp_max"] = max(abs(x) for x in disp)
    out["cases"][name] = row
json.dump(out, open(os.environ["ASTER_RUN_RESULTS"], "w"))
FIN()
