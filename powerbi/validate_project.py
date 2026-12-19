"""Validate PBIP/PBIR contracts and report-to-model bindings."""
import json
from functools import lru_cache
from pathlib import Path
from urllib.request import urlopen

from jsonschema import validators
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

ROOT = Path(__file__).resolve().parent
NAME = "Olist Commerce"


@lru_cache(maxsize=None)
def retrieve(uri):
    prefix = "https://developer.microsoft.com/json-schemas/fabric/"
    if not uri.startswith(prefix):
        raise ValueError(f"Unexpected schema host: {uri}")
    with urlopen(uri, timeout=20) as response:
        return Resource.from_contents(json.load(response), default_specification=DRAFT7)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    entry = ROOT / f"{NAME}.pbip"
    report = ROOT / load(entry)["artifacts"][0]["report"]["path"]
    model = (report / load(report / "definition.pbir")["datasetReference"]["byPath"]["path"]).resolve()
    contracts = [entry, report / "definition.pbir", model / "definition.pbism",
                 *sorted((report / "definition").rglob("*.json"))]
    registry = Registry(retrieve=retrieve)
    failures = []
    for path in contracts:
        item = load(path)
        uri = item["$schema"]
        schema = retrieve(uri).contents
        validator = validators.validator_for(schema)(schema, registry=registry.with_resource(uri, retrieve(uri)))
        for error in validator.iter_errors(item):
            location = "/".join(map(str, error.absolute_path))
            failures.append(f"{path.relative_to(ROOT)}:{location}: {error.message}")
    if failures:
        raise SystemExit("\n".join(failures))

    tables = {table["name"]: table for table in load(model / "model.bim")["model"]["tables"]}
    pages = report / "definition" / "pages"
    metadata = load(pages / "pages.json")
    assert metadata["activePageName"] in metadata["pageOrder"]
    assert set(metadata["pageOrder"]) == {folder.name for folder in pages.iterdir() if folder.is_dir()}
    for key in metadata["pageOrder"]:
        page = load(pages / key / "page.json")
        visuals = {}
        assert page["name"] == key
        for path in (pages / key / "visuals").glob("*/visual.json"):
            visual = load(path)
            name = visual["name"]
            assert name == path.parent.name and name not in visuals
            visuals[name] = visual
            pos = visual["position"]
            assert 0 <= pos["x"] < pos["x"] + pos["width"] <= page["width"]
            assert 0 <= pos["y"] < pos["y"] + pos["height"] <= page["height"]
            query = visual["visual"].get("query", {})
            for role in query.get("queryState", {}).values():
                for projection in role["projections"]:
                    kind, binding = next(iter(projection["field"].items()))
                    entity = binding["Expression"]["SourceRef"]["Entity"]
                    attribute = {"Measure": "measures", "Column": "columns"}[kind]
                    assert binding["Property"] in {prop["name"] for prop in tables[entity][attribute]}
        for interaction in page["visualInteractions"]:
            assert {interaction["source"], interaction["target"]} <= visuals.keys()
    print(f"Validated {len(contracts)} files against Microsoft schemas, plus model bindings and interactions.")


if __name__ == "__main__":
    main()
