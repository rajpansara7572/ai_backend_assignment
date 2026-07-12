from fastapi import APIRouter
from typing import List

from app.db.nosql import query_by_selection_id, query_by_node_id
from app.schemas.schemas import GeneratedOutputResponse

router = APIRouter()

@router.get("/testcases/{selection_id}", response_model=List[GeneratedOutputResponse])
def get_testcases_by_selection(selection_id: int):
    """
    Retrieve generated QA test cases by Selection ID from TinyDB.
    """
    return query_by_selection_id(selection_id)

@router.get("/testcases/node/{node_id}", response_model=List[GeneratedOutputResponse])
def get_testcases_by_node(node_id: int):
    """
    Retrieve generated QA test cases that involve a specific Node ID from TinyDB.
    """
    return query_by_node_id(node_id)
