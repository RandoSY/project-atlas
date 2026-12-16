"""Read an idle full rotation from captured serial output. Print candidate calibration."""
import re,sys
from pathlib import Path
if len(sys.argv)!=2:
    sys.exit("Usage: python tools/compass.py rotation.txt")
data=Path(sys.argv[1]).read_text(encoding="utf-8",errors="ignore")
pairs=[(int(x)/10,int(z)/10) for x,z in re.findall(r'mag_uT_x10=(-?\d+),-?\d+,(-?\d+) valid=1',data)]
if len(pairs)<30:
    sys.exit("Need at least 30 valid samples. Rotate slowly over 30 seconds.")
x,z=zip(*pairs)
dx,dz=max(x)-min(x),max(z)-min(z)
if min(dx,dz)<6 or max(dx,dz)>170 or not 0.5<dx/dz<2:
    sys.exit("Poor field span. Check upright mounting, interference and full rotation.")
print("Candidate settings, verify with a known clockwise turn before enabling correction")
print(f"#define MAG_X_OFFSET {(max(x)+min(x))/2:.3f}f")
print(f"#define MAG_Z_OFFSET {(max(z)+min(z))/2:.3f}f")
print(f"#define MAG_Z_SCALE {dx/dz:.4f}f")
print("Set MAG_SIGN to +1 if corrected X_start*Z_end - Z_start*X_end is positive for a right quarter-turn, otherwise -1.")
