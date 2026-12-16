"""Check native project registrations using the catalog schema that hk evaluates."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

CATALOG = Path(__file__).parent / "project-catalog"


def render(path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["pkl", "eval", "-f", "json", path], capture_output=True, text=True
    )


def test_project_and_group_roles() -> None:
    result = render(CATALOG / "example.pkl")
    assert result.returncode == 0, result.stderr
    catalog = json.loads(result.stdout)
    checkout = catalog["groups"]["Checkout"]
    orders = checkout["projects"]["Orders"]
    assert orders["entry"] == "src/Orders.csproj"
    assert orders["helpers"] == ["Rules/Orders.Rules.csproj"]
    assert orders["testProjects"] == [
        "tests/Orders.UnitTests/Orders.UnitTests.csproj",
        "tests/Orders.IntegrationTests/Orders.IntegrationTests.csproj",
    ]
    assert checkout["testProjects"] == [
        "tests/Checkout.EndToEndTests/Checkout.EndToEndTests.csproj"
    ]
    assert "entry" not in checkout
    assert catalog["projects"]["eng"]["helpers"] == []
    assert catalog["projects"]["eng"]["testProjects"] == []


def orders(registrations: str, *, entry: str = "Orders.csproj") -> str:
    return f'projects {{ ["Orders"] {{ entry = "{entry}"\n{registrations}\n}} }}'


@pytest.mark.parametrize(
    "declaration",
    [
        orders("", entry="tests/Orders.csproj"),
        orders('helpers { "Orders.csproj" }'),
        orders('helpers { "Rules.csproj"; "Rules.csproj" }'),
        orders('helpers { "../Rules.csproj" }'),
        orders('testProjects { "src/Unit.csproj" }'),
        orders('testProjects { "tests/Unit.csproj"; "tests/Unit.csproj" }'),
        orders('helpers { "tests/Unit.csproj" }\ntestProjects { "tests/Unit.csproj" }'),
        'groups { ["Checkout"] { testProjects { "Orders/tests/Unit.csproj" } } }',
    ],
)
def test_invalid_native_registration(tmp_path: Path, declaration: str) -> None:
    shutil.copyfile(CATALOG / "Catalog.pkl", tmp_path / "Catalog.pkl")
    path = tmp_path / "invalid.pkl"
    path.write_text(f'amends "Catalog.pkl"\n{declaration}\n', encoding="utf-8")
    result = render(path)
    assert result.returncode != 0
    assert "type constraint" in result.stderr.lower(), result.stderr
