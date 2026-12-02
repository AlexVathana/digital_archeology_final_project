"""Reproduce the separate WTA output using the shared tour analysis."""
from pathlib import Path
import subprocess
import sys
if __name__ == '__main__':
    engine = Path(__file__).resolve().parent.parent / 'tennis_analysis' / 'analyze.py'
    subprocess.run([sys.executable, str(engine), '--tour', 'wta'], check=True)
