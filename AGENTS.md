# Repository automation

Follow the [script rules](docs/01-governance/repository-checks.md#repository-scripts).
Add repository commands to the existing Python 3.15 `argparse` entry point
in `scripts/`. Run them with `mise exec -- uv run --locked -m scripts`.
Use pytest for checks with fixtures. Do not add a second script runner,
another CLI framework, inline shell programs or standalone Pkl checks.
Keep Pkl for configuration, schemas and generation. Project source and
native tests follow their own ecosystem.
