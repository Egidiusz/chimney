"""Code_Aster command file for M1: modal analysis of the pipe beam. Copied next to its settings by chimney.aster.

Units N, mm, tonne. Reads settings.json from its folder and writes the frequencies, effective masses and the DX, DY
mode shapes at the nodes to the file aster_run names.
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
PIPE = [sec["group"] for sec in S["sections"]]
affe = [_F(GROUP_MA=PIPE, PHENOMENE="MECANIQUE", MODELISATION="POU_D_T")]
discrete = [p["group"] for p in S["masses"]] + (["ELBOW"] if "elbow" in S else [])
if discrete:
    affe.append(_F(GROUP_MA=discrete, PHENOMENE="MECANIQUE", MODELISATION="DIS_TR"))
model = AFFE_MODELE(MAILLAGE=mesh, AFFE=affe)

disc = []
for p in S["masses"]:
    disc.append(_F(GROUP_MA=p["group"], CARA="M_TR_D_N", VALE=(p["mass"], 0, 0, 0, 0, 0, 0, 0, 0, 0)))
    disc.append(_F(GROUP_MA=p["group"], CARA="K_TR_D_N", VALE=(0, 0, 0, 0, 0, 0)))
if "elbow" in S:
    e = S["elbow"]
    disc.append(_F(GROUP_MA="ELBOW", CARA="M_TR_D_N", VALE=(e["mass"], 0, 0, 0, 0, 0, 0, e["ex"], e["ey"], e["ez"])))
    disc.append(_F(GROUP_MA="ELBOW", CARA="K_TR_D_N", VALE=(0, 0, 0, 0, 0, 0)))
kw = {"POUTRE": [_F(GROUP_MA=sec["group"], SECTION="CERCLE", CARA=("R", "EP"), VALE=(sec["r"], sec["ep"]))
                  for sec in S["sections"]]}
if disc:
    kw["DISCRET"] = disc
cara = AFFE_CARA_ELEM(MODELE=model, **kw)
mater = AFFE_MATERIAU(MAILLAGE=mesh, AFFE=[
    _F(GROUP_MA=sec["group"], MATER=DEFI_MATERIAU(ELAS=_F(E=S["e"], NU=S["nu"], RHO=sec["rho"])))
    for sec in S["sections"]])

ddl = []
for s in S["supports"]:
    d = {}
    if "lateral" in s["restrains"]:
        d.update(DX=0, DY=0)
    if "vertical" in s["restrains"]:
        d.update(DZ=0, DRZ=0)  # the vertical support also holds the pipe against torsion
    if "rotation" in s["restrains"]:
        d.update(DRX=0, DRY=0)
    ddl.append(_F(GROUP_NO=s["group"], **d))
bc = AFFE_CHAR_MECA(MODELE=model, DDL_IMPO=ddl)

asse = ASSEMBLAGE(MODELE=model, CHAM_MATER=mater, CARA_ELEM=cara, CHARGE=bc, NUME_DDL=CO("nddl"),
                  MATR_ASSE=(_F(MATRICE=CO("K"), OPTION="RIGI_MECA"), _F(MATRICE=CO("M"), OPTION="MASS_MECA")))
modes = CALC_MODES(MATR_RIGI=K, MATR_MASS=M, OPTION="BANDE", CALC_FREQ=_F(FREQ=(0.1, S["fmax"])),
                   VERI_MODE=_F(SEUIL=S.get("veri_mode_seuil", 1e-6)))  # case file [aster]; M0 cross-checks the modes
modes = NORM_MODE(MODE=modes, reuse=modes, NORME="TRAN")
table = RECU_TABLE(CO=modes, NOM_PARA=("FREQ", "MASS_GENE")).EXTR_TABLE().values()
out = {"freq": table["FREQ"], "mass_gene": table["MASS_GENE"], "dx": [], "dy": [], "z": S["z"]}
for i in range(1, len(table["FREQ"]) + 1):
    field = modes.getField("DEPL", i)
    vx, dx_desc = field.getValuesWithDescription(["DX"], ["ALLN"])
    out["dx"].append(vx)
    out.setdefault("nodes", [int(n) for n in dx_desc[0]])
    out["dy"].append(field.getValuesWithDescription(["DY"], ["ALLN"])[0])
json.dump(out, open(os.environ["ASTER_RUN_RESULTS"], "w"))
FIN()
