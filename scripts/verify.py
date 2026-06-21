import os
from pathlib import Path
import subprocess
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    subprocess.run(args, cwd=PROJECT_ROOT, check=True, env=os.environ.copy())


def main():
    run(sys.executable, '-m', 'compileall', '-q', 'src', 'tests/unit', 'benchmark')
    run(sys.executable, '-m', 'pytest', '-q')


if __name__ == '__main__':
    main()
