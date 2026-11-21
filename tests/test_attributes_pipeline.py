import pytest

from tests.helpers import attribute_pairs, entity_names, relationship_map


def test_has_phrase_extracts_attributes(run_pipeline):
    result = run_pipeline("A student has name, roll number, and email")
    er_json = result["er_json"]

    assert {"student"} <= entity_names(er_json)
    assert {
        ("student", "name"),
        ("student", "roll number"),
        ("student", "email"),
    } <= attribute_pairs(er_json)

    relationships = relationship_map(er_json)
    assert ("student", "name", "have") not in relationships


def test_described_by_phrase_extracts_attributes(run_pipeline):
    result = run_pipeline("Books are described by title and pages.")
    er_json = result["er_json"]

    assert {"book"} <= entity_names(er_json)
    assert {
        ("book", "title"),
        ("book", "pages"),
    } <= attribute_pairs(er_json)

    relationships = relationship_map(er_json)
    assert ("book", "title", "describe") not in relationships
    assert ("book", "pages", "describe") not in relationships


@pytest.mark.parametrize(
    ("text", "expected_entity", "expected_attributes"),
    [
        ("A product has name, price, and description", "product", {"name", "price", "description"}),
        ("A user has username, email, and password", "user", {"username", "email", "password"}),
        ("An order has order id, date, and total amount", "order", {"order id", "date", "total amount"}),
        ("A patient has name, age, and medical history", "patient", {"name", "age", "medical history"}),
        ("An employee has id, salary, and position", "employee", {"id", "salary", "position"}),
        ("A vehicle has model, color, and registration number", "vehicle", {"model", "color", "registration number"}),
        ("An invoice has invoice number, amount, and due date", "invoice", {"invoice number", "amount", "due date"}),
        ("An appointment has date, time, and status", "appointment", {"date", "time", "status"}),
    ],
)
def test_has_attribute_cases(run_pipeline, text, expected_entity, expected_attributes):
    result = run_pipeline(text)
    er_json = result["er_json"]
    attributes = attribute_pairs(er_json)

    assert result["success"] is True
    assert expected_entity in entity_names(er_json)
    assert {
        (expected_entity, attribute)
        for attribute in expected_attributes
    } <= attributes


@pytest.mark.parametrize(
    ("text", "expected_entity", "expected_attributes"),
    [
        ("Students are described by name and roll number.", "student", {"name", "roll number"}),
        ("Products are described by name, price and category.", "product", {"name", "price", "category"}),
        ("Customers are described by customer name and phone.", "customer", {"customer name", "phone"}),
        ("Invoices are described by invoice number and amount.", "invoice", {"invoice number", "amount"}),
        ("Vehicles are described by model and color.", "vehicle", {"model", "color"}),
        ("Departments are described by department name and location.", "department", {"department name", "location"}),
    ],
)
def test_described_by_attribute_cases(run_pipeline, text, expected_entity, expected_attributes):
    result = run_pipeline(text)
    er_json = result["er_json"]

    assert result["success"] is True
    assert expected_entity in entity_names(er_json)
    assert {
        (expected_entity, attribute)
        for attribute in expected_attributes
    } <= attribute_pairs(er_json)
