"""Windows bootloader entry. All paths here point into a temporary directory."""
import sys, os, runpy

# The bootloader extracts Python and the project. Keep writable records under
# Path.home() instead, or every saved observation would vanish at shutdown.
sys.frozen = True
sys.prefix = sys.exec_prefix = sys._MEIPASS
sys.dont_write_bytecode = True
sys.path.insert(0, sys._MEIPASS)
runpy.run_path(os.path.join(sys._MEIPASS, 'main.py'), run_name='__main__')
