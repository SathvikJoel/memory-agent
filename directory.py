from importlib import import_module
import sys, os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]  # .../Lumen2Lumen
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

AGENTS = {
    "litp://yuva.lumen.glo": "YuvaLumen.yuvaLumen",
    "litp://manohar.lumen.glo": "ManoharLumen.manoharLumen",
    "litp://MSR.orbit.glo": None,
}

