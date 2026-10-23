"""Phase J: preregistered experiments on the reliability of the audit pipeline.

Every setting is fixed in settings.py and in docs/preregistration_phase_j.md
(a test checks that the two agree). Run from the project root with src on the
path:

    python -m phase_j --all          # every experiment, then every table and figure
    python -m phase_j --j4           # one experiment (see --help for the others)
    python -m phase_j --dry-run      # cost estimate only, no API calls

New output goes only to results/phase_j/, reports/phase_j/, docs/phase_j/ and
data/phase_j/. Nothing under results/, reports/ or results/v1/ is changed.
"""
