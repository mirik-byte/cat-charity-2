import os
import sys

root_dir = os.getcwd()
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)
