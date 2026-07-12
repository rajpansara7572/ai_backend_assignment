from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.models.models import Selection, SelectionNode, DocumentNode
from app.schemas.schemas import SelectionCreate, SelectionResponse, SelectionDetailResponse

router = APIRouter()

@router.post("/selection", response_model=SelectionResponse)
def create_selection(selection_in: SelectionCreate, db: Session = Depends(get_db)):
    """
    Persists user selections. Accepts multiple node IDs, verifies they exist,
    and stores them in SQLite using the Selection and SelectionNode tables.
    Returns the newly created Selection ID.
    """
    # 1. Verify that all requested node IDs actually exist
    existing_nodes = db.query(DocumentNode).filter(DocumentNode.id.in_(selection_in.node_ids)).all()
    existing_node_ids = {node.id for node in existing_nodes}
    
    missing_ids = [nid for nid in selection_in.node_ids if nid not in existing_node_ids]
    if missing_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"The following node IDs do not exist in the database: {missing_ids}"
        )
        
    # 2. Create the parent Selection record
    new_selection = Selection(name=selection_in.name)
    db.add(new_selection)
    db.flush() # Flush to assign an ID to new_selection before creating children
    
    # 3. Create the many-to-many relationship rows in SelectionNode
    for index, node_id in enumerate(selection_in.node_ids):
        selection_node = SelectionNode(
            selection_id=new_selection.id,
            node_id=node_id,
            order_index=index # Preserve the order they were submitted
        )
        db.add(selection_node)
        
    # 4. Commit everything
    db.commit()
    db.refresh(new_selection)
    
    return new_selection


@router.get("/selection/{selection_id}", response_model=SelectionDetailResponse)
def get_selection(selection_id: int, db: Session = Depends(get_db)):
    """
    Retrieves a persisted selection by ID and returns all the selected DocumentNodes.
    """
    # 1. Fetch selection from DB
    selection = db.query(Selection).filter(Selection.id == selection_id).first()
    
    # 2. Validation / Error Handling
    if not selection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Selection with ID {selection_id} not found."
        )
        
    # 3. Extract the nodes using the many-to-many association, sorted by their original order
    ordered_selection_nodes = sorted(selection.selection_nodes, key=lambda sn: sn.order_index)
    nodes = [sn.node for sn in ordered_selection_nodes]
    
    # Return formatted data that matches the SelectionDetailResponse schema
    return {
        "id": selection.id,
        "name": selection.name,
        "created_at": selection.created_at,
        "nodes": nodes
    }
