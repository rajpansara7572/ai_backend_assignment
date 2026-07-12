from app.models.models import DocumentNode

def test_search_api(client, db_session):
    """API test for the /documents/search endpoint."""
    # Seed DB
    node1 = DocumentNode(content="Searchable unique_keyword text", node_type="header_1")
    node2 = DocumentNode(content="Other unrelated text", node_type="header_1")
    db_session.add_all([node1, node2])
    db_session.commit()
    
    # Query Search API
    response = client.get("/documents/search/?query=unique_keyword")
    assert response.status_code == 200
    data = response.json()
    
    # Validate
    assert len(data) == 1
    assert data[0]["content"] == "Searchable unique_keyword text"

def test_selection_api(client, db_session):
    """API tests for the /selection POST and GET endpoints."""
    # Seed DB with a node
    node = DocumentNode(content="Node for selection", node_type="header_1")
    db_session.add(node)
    db_session.commit()
    db_session.refresh(node)
    
    # Test POST /selection
    payload = {"name": "Test Selection", "node_ids": [node.id]}
    response_post = client.post("/selection", json=payload)
    assert response_post.status_code == 200
    data_post = response_post.json()
    assert data_post["name"] == "Test Selection"
    selection_id = data_post["id"]
    
    # Test GET /selection/{id}
    response_get = client.get(f"/selection/{selection_id}")
    assert response_get.status_code == 200
    data_get = response_get.json()
    assert len(data_get["nodes"]) == 1
    assert data_get["nodes"][0]["id"] == node.id
