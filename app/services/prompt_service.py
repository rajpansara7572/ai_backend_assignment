from pydantic import BaseModel, Field, ValidationError
from typing import List
from app.services.gemini_service import generate_text

# 1. Output Format: Define Pydantic models for the exact structure required
class TestCase(BaseModel):
    title: str = Field(..., description="Title of the test case")
    preconditions: str = Field(..., description="Preconditions required before executing the test case")
    steps: List[str] = Field(..., description="Step-by-step instructions to execute the test")
    expected_result: str = Field(..., description="Expected outcome of the test case")
    requirement_reference: str = Field(..., description="Reference to the medical device documentation requirement")

class TestCaseList(BaseModel):
    # Ensure there are 3 to 5 test cases
    test_cases: List[TestCase] = Field(..., min_length=3, max_length=5, description="List of generated QA test cases")

# 2. Prompt Engineering
def build_qa_test_cases_prompt(documentation_text: str) -> str:
    """
    Constructs the prompt for the LLM to generate Medical Device QA Test Cases.
    """
    return f"""You are an expert Medical Device QA Engineer.
Your task is to analyze the following selected medical device documentation and generate exactly 3 to 5 comprehensive QA test cases based on the requirements described.

Documentation:
-------------------
{documentation_text}
-------------------

You must format your response STRICTLY as a JSON object matching this schema:
{{
  "test_cases": [
    {{
      "title": "string",
      "preconditions": "string",
      "steps": ["string", "string"],
      "expected_result": "string",
      "requirement_reference": "string"
    }}
  ]
}}

Do NOT wrap the JSON in Markdown formatting blocks (e.g. ```json). Output ONLY the raw JSON string so it can be parsed programmatically.
"""

# 3. Validation and Execution
def generate_qa_test_cases(documentation_text: str) -> TestCaseList:
    """
    Calls the Gemini service with the prompt and validates the JSON output using Pydantic.
    """
    prompt = build_qa_test_cases_prompt(documentation_text)
    raw_response = generate_text(prompt)
    
    # Strip potential markdown block formatting just in case the LLM ignores instructions
    clean_json = raw_response.strip()
    if clean_json.startswith("```json"):
        clean_json = clean_json[7:]
    if clean_json.endswith("```"):
        clean_json = clean_json[:-3]
    
    try:
        # Pydantic will automatically validate the JSON structure and constraints (e.g. min_length=3)
        validated_output = TestCaseList.model_validate_json(clean_json)
        return validated_output
    except ValidationError as e:
        raise ValueError(f"Failed to validate LLM output against the expected schema: {e}\nRaw Output: {raw_response}")
