from app.db.nosql import save_test_cases, retrieve_all_test_cases, query_by_selection_id, query_by_node_id
import app.db.nosql as nosql

def test_tinydb_operations(monkeypatch, temp_tinydb):
    """
    Unit test to verify TinyDB saving and querying capabilities.
    Monkeypatches the global qa_table to use an isolated temporary JSON file.
    """
    monkeypatch.setattr(nosql, "qa_table", temp_tinydb)
    
    output_payload = {"test_cases": [{"title": "Test QA Case"}]}
    
    # Save
    doc_id = save_test_cases(
        selection_id=100, 
        node_ids=[10, 20], 
        prompt="Generate QA", 
        generated_output=output_payload
    )
    assert doc_id > 0
    
    # Retrieve all
    all_cases = retrieve_all_test_cases()
    assert len(all_cases) == 1
    
    # Query by Selection ID
    selection_cases = query_by_selection_id(100)
    assert len(selection_cases) == 1
    assert selection_cases[0]["prompt"] == "Generate QA"
    
    # Query by Node ID (Match)
    node_cases = query_by_node_id(20)
    assert len(node_cases) == 1
    
    # Query by Node ID (No Match)
    missing_cases = query_by_node_id(30)
    assert len(missing_cases) == 0
