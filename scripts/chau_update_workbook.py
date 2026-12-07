"""Refresh the technical workbook from retained first-run data and acceptance criteria."""
import sys
from ssis_acceptance import main

if __name__ == '__main__':
    sys.argv = [sys.argv[0], '--finalize']
    main()
