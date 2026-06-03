def entity_names(er_json):
    return {item["name"] for item in er_json["entities"]}


def relationship_map(er_json):
    return {
        (item["source"], item["target"], item["name"]): item
        for item in er_json["relationships"]
    }


def attribute_pairs(er_json):
    return {
        (item["entity"], item["name"])
        for item in er_json["attributes"]
    }
