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


def test_project_and_group_registrations() -> None:
    result = render(CATALOG / "example.pkl")
    assert result.returncode == 0, result.stderr
    catalog = json.loads(result.stdout)
    checkout = catalog["groups"]["Checkout"]
    orders = checkout["projects"]["Orders"]
    assert orders == {
        "entry": "src/Orders.csproj",
        "additionalProjects": [
            "Rules/Orders.Rules.csproj",
            "tests/Orders.UnitTests/Orders.UnitTests.csproj",
            "tests/Orders.IntegrationTests/Orders.IntegrationTests.csproj",
            "tests/Orders.TestUtilities/Orders.TestUtilities.csproj",
        ],
        "contracts": {},
    }
    assert checkout["additionalProjects"] == [
        "tests/Checkout.EndToEndTests/Checkout.EndToEndTests.csproj"
    ]
    assert set(checkout) == {"projects", "additionalProjects"}
    assert catalog["projects"]["eng"]["additionalProjects"] == []


def orders(registrations: str, *, entry: str = "Orders.csproj") -> str:
    return f'projects {{ ["Orders"] {{ entry = "{entry}"\n{registrations}\n}} }}'


def render_declaration(
    directory: Path, declaration: str
) -> subprocess.CompletedProcess[str]:
    shutil.copyfile(CATALOG / "Catalog.pkl", directory / "Catalog.pkl")
    path = directory / "example.pkl"
    path.write_text(f'amends "Catalog.pkl"\n{declaration}\n', encoding="utf-8")
    return render(path)


@pytest.mark.parametrize("path", ["tests/Unit.csproj", "src/Unit.csproj"])
def test_additional_path_does_not_classify_a_suite(tmp_path: Path, path: str) -> None:
    declaration = orders(f'additionalProjects {{ "{path}" }}')
    result = render_declaration(tmp_path, declaration)
    assert result.returncode == 0, result.stderr
    project = json.loads(result.stdout)["projects"]["Orders"]
    assert project["entry"] == "Orders.csproj"
    assert project["additionalProjects"] == [path]


@pytest.mark.parametrize(
    "declaration",
    [
        orders("", entry="tests/Orders.csproj"),
        orders('additionalProjects { "Orders.csproj" }'),
        orders('additionalProjects { "Rules.csproj"; "Rules.csproj" }'),
        orders('additionalProjects { "tests/Unit.csproj"; "tests/Unit.csproj" }'),
        orders('additionalProjects { "../Rules.csproj" }'),
        orders('additionalProjects { "tests/../Unit.csproj" }'),
        'groups { ["Checkout"] { additionalProjects { "Orders/tests/Unit.csproj" } } }',
        'groups { ["Checkout"] { additionalProjects { "tests/E2E.csproj"; "tests/E2E.csproj" } } }',
    ],
)
def test_invalid_native_registration(tmp_path: Path, declaration: str) -> None:
    result = render_declaration(tmp_path, declaration)
    assert result.returncode != 0
    assert "type constraint" in result.stderr.lower(), result.stderr
