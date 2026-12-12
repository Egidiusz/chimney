"""Code_Aster command file for M3, the base chair (C2-R4). Copied next to its settings by chimney.chair.

Units N, mm, t, MPa. Two support bounds (ANCHORS, BEDDED) x two unit loads at MASTER (moment My, shear Fx). Writes,
per bound and load, the meridional stress (SIXX, local x along z on the shell) on both shell surfaces at the hot-spot
read nodes, by node with its angle, and the vertical reactions at the anchors.
"""
import json
import math
import os

from code_aster import CA
from code_aster.Commands import *

CA.init()
HERE = os.environ["ASTER_RUN_DIR"]
S = json.load(open(os.path.join(HERE, "settings.json")))
mesh = CA.Mesh()
mesh.readAsterFile(os.path.join(HERE, S["mail"]))
model = AFFE_MODELE(MAILLAGE=mesh, AFFE=(
    _F(GROUP_MA=("SHELL", "PLATE", "RING", "GUSSET"), PHENOMENE="MECANIQUE", MODELISATION="DKT"),
    _F(GROUP_MA="MASTER", PHENOMENE="MECANIQUE", MODELISATION="DIS_TR")))
cara = AFFE_CARA_ELEM(MODELE=model, COQUE=(
    _F(GROUP_MA="SHELL", EPAIS=S["t_shell"], VECTEUR=(0, 0, 1)),
    _F(GROUP_MA="PLATE", EPAIS=S["t_plate"], VECTEUR=(1, 0, 0)),
    _F(GROUP_MA="RING", EPAIS=S["t_ring"], VECTEUR=(1, 0, 0)),
    _F(GROUP_MA="GUSSET", EPAIS=S["t_gusset"], VECTEUR=(0, 0, 1))),
    DISCRET=_F(GROUP_MA="MASTER", CARA="K_TR_D_N", VALE=(0, 0, 0, 0, 0, 0)))
steel = DEFI_MATERIAU(ELAS=_F(E=S["e"], NU=S["nu"]))
mater = AFFE_MATERIAU(MAILLAGE=mesh, AFFE=_F(TOUT="OUI", MATER=steel))
tie = AFFE_CHAR_MECA(MODELE=model, LIAISON_SOLIDE=_F(GROUP_NO=("TOP_EDGE", "MASTER")))
bounds = {
    "ANCHORS": AFFE_CHAR_MECA(MODELE=model, DDL_IMPO=_F(GROUP_NO="ANCHORS", DX=0, DY=0, DZ=0)),
    "BEDDED": AFFE_CHAR_MECA(MODELE=model, DDL_IMPO=(_F(GROUP_NO="PLATE_N", DZ=0), _F(GROUP_NO="ANCHORS", DX=0, DY=0))),
}
loads = {
    "M": AFFE_CHAR_MECA(MODELE=model, FORCE_NODALE=_F(GROUP_NO="MASTER", MY=S["moment"])),
    "V": AFFE_CHAR_MECA(MODELE=model, FORCE_NODALE=_F(GROUP_NO="MASTER", FX=S["shear"])),
}
GROUPS = ["HS_BASE_04", "HS_BASE_10", "HS_RINGB_04", "HS_RINGB_10", "HS_RINGT_04", "HS_RINGT_10"]
out = {}
for bn, bc in bounds.items():
    for ln, ld in loads.items():
        res = MECA_STATIQUE(MODELE=model, CHAM_MATER=mater, CARA_ELEM=cara, EXCIT=(_F(CHARGE=tie), _F(CHARGE=bc), _F(CHARGE=ld)))
        res = CALC_CHAMP(reuse=res, RESULTAT=res, CONTRAINTE="SIGM_ELNO", FORCE="REAC_NODA")
        row = {}
        for level in ("SUP", "INF"):
            lay = POST_CHAMP(RESULTAT=res, GROUP_MA="SHELL",
                             EXTR_COQUE=_F(NOM_CHAM="SIGM_ELNO", NUME_COUCHE=1, NIVE_COUCHE=level))
            v = CREA_TABLE(RESU=_F(RESULTAT=lay, NOM_CHAM="SIGM_ELNO", GROUP_MA="SHELL", NOM_CMP="SIXX")).EXTR_TABLE().values()
            # nodal average of the element-node values at the read levels
            acc = {}
            for x, y, z, sx in zip(v["COOR_X"], v["COOR_Y"], v["COOR_Z"], v["SIXX"]):
                for g, zz in S["levels"].items():
                    if abs(z - zz) < 1e-3:
                        key = (g, round(math.degrees(math.atan2(y, x)), 4))
                        a = acc.setdefault(key, [0.0, 0])
                        a[0] += sx
                        a[1] += 1
            for (g, ang), (tot, n) in acc.items():
                row.setdefault(g, {}).setdefault(level, []).append([ang, tot / n])
        rq = CREA_TABLE(RESU=_F(RESULTAT=res, NOM_CHAM="REAC_NODA", GROUP_NO="ANCHORS", NOM_CMP="DZ")).EXTR_TABLE().values()
        row["anchor_fz"] = [[math.degrees(math.atan2(y, x)), f] for x, y, f in zip(rq["COOR_X"], rq["COOR_Y"], rq["DZ"])]
        out[f"{bn}_{ln}"] = row
json.dump(out, open(os.environ["ASTER_RUN_RESULTS"], "w"))
FIN()
