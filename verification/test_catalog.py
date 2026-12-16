"""Check project registration with the catalog schema used by hk."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

CATALOG = Path(__file__).parent / "catalog"


def render(path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["pkl", "eval", "-f", "json", path], capture_output=True, text=True
    )


def test_component_and_group_registrations() -> None:
    result = render(CATALOG / "example.pkl")
    assert result.returncode == 0, result.stderr
    catalog = json.loads(result.stdout)
    assert set(catalog["components"]) == {"eng"}
    assert set(catalog["groups"]) == {"Checkout"}
    checkout = catalog["groups"]["Checkout"]
    assert set(checkout["components"]) == {"Orders", "Client", "Parser", "Worker"}
    orders = checkout["components"]["Orders"]
    assert orders == {
        "primaryProject": "src/Orders.csproj",
        "additionalProjects": [
            "Rules/Orders.Rules.csproj",
            "tests/Orders.UnitTests/Orders.UnitTests.csproj",
            "tests/Orders.IntegrationTests/Orders.IntegrationTests.csproj",
            "tests/Orders.TestUtilities/Orders.TestUtilities.csproj",
        ],
        "contracts": {},
    }
    assert checkout["projects"] == [
        "tests/Checkout.EndToEndTests/Checkout.EndToEndTests.csproj"
    ]
    assert set(checkout) == {"components", "projects"}
    assert catalog["components"]["eng"]["additionalProjects"] == []


def orders(registrations: str, *, primary_project: str = "Orders.csproj") -> str:
    return (
        f'components {{ ["Orders"] {{ primaryProject = "{primary_project}"\n'
        f"{registrations}\n}} }}"
    )


def render_declaration(
    directory: Path, declaration: str
) -> subprocess.CompletedProcess[str]:
    shutil.copyfile(CATALOG / "Catalog.pkl", directory / "Catalog.pkl")
    path = directory / "example.pkl"
    path.write_text(f'amends "Catalog.pkl"\n{declaration}\n', encoding="utf-8")
    return render(path)


def test_empty_catalog_is_a_complete_result(tmp_path: Path) -> None:
    result = render_declaration(tmp_path, "")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {"components": {}, "groups": {}}


def test_reading_one_component_can_miss_an_invalid_sibling(tmp_path: Path) -> None:
    result = render_declaration(
        tmp_path,
        """
components {
    ["Orders"] { primaryProject = "src/Orders.csproj" }
    ["Client"] {
        primaryProject = "package.json"
        contracts { ["lib"] = "unknown" }
    }
}
""",
    )
    assert result.returncode != 0
    assert "unknown" in result.stderr, result.stderr
    selected = subprocess.run(
        ["pkl", "eval", "-x", 'components["Orders"].primaryProject', "example.pkl"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert selected.returncode == 0, selected.stderr
    assert selected.stdout.strip() == "src/Orders.csproj"


def test_registration_alone_cannot_supply_a_component_id(tmp_path: Path) -> None:
    missing = render_declaration(
        tmp_path, 'components { ["Client"] { primaryProject = "package.json" } }'
    )
    assert missing.returncode == 0, missing.stderr
    manifest = tmp_path / "Client" / "package.json"
    manifest.parent.mkdir()
    for content in ('{"name":"@example/client"}', '{"name":"renamed"}', "{"):
        manifest.write_text(content, encoding="utf-8")
        result = render(tmp_path / "example.pkl")
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout) == json.loads(missing.stdout)


@pytest.mark.parametrize("path", ["tests/Unit.csproj", "src/Unit.csproj"])
def test_additional_path_does_not_classify_a_suite(tmp_path: Path, path: str) -> None:
    declaration = orders(f'additionalProjects {{ "{path}" }}')
    result = render_declaration(tmp_path, declaration)
    assert result.returncode == 0, result.stderr
    component = json.loads(result.stdout)["components"]["Orders"]
    assert component["primaryProject"] == "Orders.csproj"
    assert component["additionalProjects"] == [path]


@pytest.mark.parametrize(
    "declaration",
    [
        orders("", primary_project="tests/Orders.csproj"),
        orders('additionalProjects { "Orders.csproj" }'),
        orders('additionalProjects { "Rules.csproj"; "Rules.csproj" }'),
        orders('additionalProjects { "tests/Unit.csproj"; "tests/Unit.csproj" }'),
        orders('additionalProjects { "../Rules.csproj" }'),
        orders('additionalProjects { "tests/../Unit.csproj" }'),
        'groups { ["Checkout"] { projects { "Orders/tests/Unit.csproj" } } }',
        'groups { ["Checkout"] { projects { "tests/E2E.csproj"; "tests/E2E.csproj" } } }',
    ],
)
def test_invalid_project_registration(tmp_path: Path, declaration: str) -> None:
    result = render_declaration(tmp_path, declaration)
    assert result.returncode != 0
    assert "type constraint" in result.stderr.lower(), result.stderr


@pytest.mark.parametrize(
    "declaration",
    [
        'projects { ["Orders"] { primaryProject = "Orders.csproj" } }',
        'components { ["Orders"] { entry = "Orders.csproj" } }',
        'groups { ["Checkout"] { projects { ["Orders"] { primaryProject = "Orders.csproj" } } } }',
        'groups { ["Checkout"] { additionalProjects { "tests/E2E.csproj" } } }',
        'groups { ["Checkout"] { primaryProject = "Checkout.csproj" } }',
        'components { ["Orders"] { additionalProjects { "Rules.csproj" } } }',
    ],
)
def test_reject_mixed_or_incomplete_owner_declarations(
    tmp_path: Path, declaration: str
) -> None:
    result = render_declaration(tmp_path, declaration)
    assert result.returncode != 0
