"""C3: are helical strakes needed? Runs the self-supporting R3 (scripts/selfsupporting.py) on C3 without strakes for
the variants that bound the answer: thickness new (10) or corroded (8.5, inside), structural damping 0.030 (D29) or
0.012 (unlined bound), and the lining mass read as 450 kg/m3 or as 450 kg/m (Jan's "450 kg/m").

python scripts/c3_strakes.py cases/C3.toml
"""
import io
import contextlib
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import selfsupporting  # noqa: E402


def variant(text, t, delta, lining):
    text = re.sub(r"(?m)^t = 10\.0", f"t = {t}", text)
    text = re.sub(r"(?m)^d_outer = 1800\.0", "d_outer = 1800.0", text)
    text = re.sub(r"(?m)^delta_s = [0-9.]+", f"delta_s = {delta}", text)
    if lining == "kg/m":
        text = text.replace("thickness = 80.0\ndensity = 450.0", "mass_per_m = 450.0")
    return text


def main(path):
    base = Path(path).read_text()
    for t in (10.0, 8.5):
        for lining in ("kg/m3", "kg/m"):
            for delta in (0.030, 0.012):
                with tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False) as f:
                    f.write(variant(base, t, delta, lining))
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    selfsupporting.main(f.name, f"runs/C3-strakes-t{t:g}-{lining.replace('/', '')}-d{delta}.json")
                print(f"\n===== t {t} mm, lining 450 {lining}, delta_s {delta}")
                print(buf.getvalue())


if __name__ == "__main__":
    main(sys.argv[1])
