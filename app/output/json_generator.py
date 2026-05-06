import json


class JSONGenerator:
    def generate(self, entities=None, relationships=None, attributes=None, warnings=None):
        return {
            "entities": entities or [],
            "relationships": relationships or [],
            "attributes": attributes or [],
            "warnings": warnings or [],
        }

    def dumps(self, er_json: dict):
        return json.dumps(er_json, indent=2)
