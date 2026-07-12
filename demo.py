import os
from app.db.database import SessionLocal, engine, Base
from app.models.models import DocumentNode, Selection, SelectionNode
from app.services.markdown_parser import parse_markdown_file
from app.services.document_service import save_markdown_tree
from app.services.prompt_service import generate_qa_test_cases
from app.db.nosql import save_test_cases

def run_demo():
    print("1. Initializing SQLite Database Tables...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    print("2. Creating a sample Medical Device Markdown file...")
    sample_md_path = "sample_device.md"
    with open(sample_md_path, "w", encoding="utf-8") as f:
        f.write("""# Heart Rate Monitor v2.0
This document outlines the safety and functional requirements for the new Heart Rate Monitor.

## Electrical Safety
The device must operate on a maximum of 5V DC power.
If power surges exceed 5.5V, the internal fuse must blow to protect the patient.

## Connectivity
The device must transmit live heart rate data over Bluetooth Low Energy (BLE) at 1Hz frequency.
If the BLE connection drops, the device should store up to 24 hours of data locally.
""")

    print("3. Parsing Markdown Document...")
    parsed_nodes = parse_markdown_file(sample_md_path)
    
    print("4. Saving Hierarchical Nodes to SQLite...")
    save_markdown_tree(db, parsed_nodes)
    
    # Retrieve the nodes we just saved
    db_nodes = db.query(DocumentNode).all()
    print(f"   Saved {len(db_nodes)} nodes to SQLite.")
    
    print("5. Creating a User Selection of 'Electrical Safety' & 'Connectivity'...")
    # Find the child nodes (## headings)
    target_nodes = [n for n in db_nodes if n.node_type == "header_2"]
    target_ids = [n.id for n in target_nodes]
    
    selection = Selection(name="Demo Hardware Requirements")
    db.add(selection)
    db.commit()
    db.refresh(selection)
    
    for idx, node_id in enumerate(target_ids):
        sel_node = SelectionNode(selection_id=selection.id, node_id=node_id, order_index=idx)
        db.add(sel_node)
    db.commit()
    print(f"   Created Selection ID: {selection.id} with Nodes {target_ids}")

    print("6. Triggering Gemini AI to generate QA Test Cases...")
    print("   (This might take a few seconds...)")
    
    # Combine text for the LLM prompt
    combined_text = "\n\n".join([n.content for n in target_nodes])
    
    try:
        # Calls the prompt_service which engineers the prompt and validates JSON with Pydantic
        test_cases_output = generate_qa_test_cases(combined_text)
        
        # Serialize Pydantic model to a standard dictionary for TinyDB
        output_dict = test_cases_output.model_dump()
        
        print("7. Saving AI Results to TinyDB...")
        doc_id = save_test_cases(
            selection_id=selection.id,
            node_ids=target_ids,
            prompt=combined_text,
            generated_output=output_dict
        )
        print(f"   Successfully saved Test Cases to TinyDB! (Document ID: {doc_id})")
        
    except Exception as e:
        print("\nLLM Generation Failed!")
        print("Did you replace 'your_api_key_here' with a REAL Google Gemini API Key in the .env file?")
        print(f"Error Details: {e}")
        return

    print("\nDEMO COMPLETE! Database is now populated.")
    print("==================================================")
    print("You can now start the server and view the outputs:")
    print("1. Start Server:  .\\venv\\Scripts\\python.exe -m uvicorn app.main:app --reload")
    print("2. Open Browser:  http://localhost:8000/docs")
    print(f"3. Try executing: GET /documents")
    print(f"4. Try executing: GET /testcases/{selection.id}")
    print("==================================================")

if __name__ == "__main__":
    run_demo()
