import os
import sys

def path_resource(rel):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)

def path_data(rel=""):
    base = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "SistemKJA")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, rel)