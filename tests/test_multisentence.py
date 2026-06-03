import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.pipeline import ERPipeline
from tests.helpers import attribute_pairs, entity_names, relationship_map


LIBRARY_REQUIREMENT = (
    "A library contains libraries, books, authors and patrons. "
    "Libraries are described by libname and location."
    "Books are described by title and pages. "
    "Authors are described by authname. "
    "Patrons are described by patname and patweight. "
    "A library can hold many books. "
    "The book can appear in many libraries."
)


def test_library_requirement():
    result = ERPipeline(use_slm=False).run(LIBRARY_REQUIREMENT)
    er_json = result["er_json"]

    assert {"library", "book", "author", "patron"} <= entity_names(er_json)

    assert {
        ("library", "libname"),
        ("library", "location"),
        ("book", "title"),
        ("book", "pages"),
        ("author", "authname"),
        ("patron", "patname"),
        ("patron", "patweight"),
    } <= attribute_pairs(er_json)

    relationships = relationship_map(er_json)
    assert ("library", "book", "contain") in relationships
    assert ("library", "author", "contain") in relationships
    assert ("library", "patron", "contain") in relationships
    assert ("library", "book", "hold") in relationships
    assert ("book", "library", "appear") in relationships

    assert relationships[("library", "book", "hold")]["cardinality"] == "M:N"
    assert relationships[("book", "library", "appear")]["cardinality"] == "M:N"


if __name__ == "__main__":
    test_library_requirement()
    print("Multi-sentence regression passed.")
