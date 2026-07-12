import os
from datetime import datetime
from tinydb import TinyDB, Query
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

# Configure TinyDB to save to a local JSON file in the project root
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "qa_database.json")
db = TinyDB(DB_PATH)
qa_table = db.table('generated_qa')


def save_test_cases(selection_id: int, node_ids: List[int], prompt: str, generated_output: Dict[str, Any]) -> int:
    """
    Saves the generated test cases to the NoSQL TinyDB.
    
    :param selection_id: The ID of the selection used to generate these cases.
    :param node_ids: The list of Node IDs included in this generation to allow Node-level queries.
    :param prompt: The exact prompt sent to the LLM.
    :param generated_output: The JSON/Dict output containing the test cases.
    :return: The document ID of the inserted record.
    """
    record = {
        "selection_id": selection_id,
        "node_ids": node_ids,
        "timestamp": datetime.utcnow().isoformat(),
        "prompt": prompt,
        "generated_output": generated_output
    }
    doc_id = qa_table.insert(record)
    logger.info(f"Saved generated test cases to TinyDB with Document ID: {doc_id} for Selection ID: {selection_id}")
    return doc_id


def retrieve_all_test_cases() -> List[Dict[str, Any]]:
    """
    Retrieves all generated QA test cases from the database.
    """
    return qa_table.all()


def query_by_selection_id(selection_id: int) -> List[Dict[str, Any]]:
    """
    Queries the database for QA test cases associated with a specific selection ID.
    """
    QAQuery = Query()
    results = qa_table.search(QAQuery.selection_id == selection_id)
    logger.info(f"Queried TinyDB for Selection ID {selection_id}: Found {len(results)} records.")
    return results

def query_by_node_id(node_id: int) -> List[Dict[str, Any]]:
    """
    Queries the database for QA test cases that were generated using a specific node ID.
    """
    QAQuery = Query()
    # test() allows us to safely execute a lambda against the stored list
    results = qa_table.search(QAQuery.node_ids.test(lambda nodes: node_id in nodes))
    logger.info(f"Queried TinyDB for Node ID {node_id}: Found {len(results)} records.")
    return results
