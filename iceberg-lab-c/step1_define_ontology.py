"""Print the Mini Ontology registry."""
from __future__ import annotations

import json
from pathlib import Path


ONTOLOGY_PATH = Path(__file__).parent / "ontology" / "mini_ontology.json"


def main() -> None:
    ontology = json.loads(ONTOLOGY_PATH.read_text(encoding="utf-8"))

    print("=== Mini Ontology Objects ===")
    for name, spec in ontology["objects"].items():
        print(f"- {name}")
        print(f"  source: {spec['source']}")
        print(f"  primary_key: {spec['primary_key']}")
        print(f"  properties: {', '.join(spec['properties'])}")

    print("\n=== Relations ===")
    for relation in ontology["relations"]:
        print(f"- {relation['name']}: {relation['join']}")

    print("\n=== Actions ===")
    for name, spec in ontology["actions"].items():
        print(f"- {name}")
        print(f"  input_object: {spec['input_object']}")
        print(f"  writes_to: {spec['writes_to']}")
        print(f"  description: {spec['description']}")


if __name__ == "__main__":
    main()

