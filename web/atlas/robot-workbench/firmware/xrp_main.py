import asyncio
from XRPLib.differential_drive import DifferentialDrive
from bridge import serve

drive = DifferentialDrive.get_default_differential_drive()
asyncio.run(serve("xrp", lambda l,r: drive.set_effort(l/100,r/100), drive.stop))
