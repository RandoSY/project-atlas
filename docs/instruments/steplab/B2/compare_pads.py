"""Run from the extracted Pocket folder with the KiCad 10 pcbnew Python module."""
from pathlib import Path
import pcbnew

def pads(footprint):
    return sorted((p.GetNumber(), p.GetPosition().x, p.GetPosition().y,
                   p.GetSize().x, p.GetSize().y, p.GetDrillSize().x, p.GetDrillSize().y,
                   p.GetShape(), p.GetOrientationDegrees() % 180
                   if p.GetSize().x != p.GetSize().y else 0)
                  for p in footprint.Pads())

board = pcbnew.LoadBoard('Pocket.kicad_pcb')
count = 0
for placed in board.GetFootprints():
    model = pcbnew.FootprintLoad(str(Path('Pocket.pretty').resolve()),
                                 str(placed.GetFPID().GetLibItemName()))
    if not model:
        raise SystemExit('Missing library entry for ' + placed.GetReference())
    model.SetOrientation(placed.GetOrientation())
    model.SetPosition(placed.GetPosition())
    if pads(model) != pads(placed):
        raise SystemExit('Pad mismatch on ' + placed.GetReference())
    count += 1
if count != 21:
    raise SystemExit('Expected 21 footprints, found ' + str(count))
print('PASS 21 B2 footprint pad comparisons')
