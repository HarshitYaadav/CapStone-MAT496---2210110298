from typing import TypedDict, List, Optional
from models import RecipeOutput

class PantryState(TypedDict):
    """
    State for the Pantry Chef agent.
    """
    pantry_input: str
    parsed_ingredients: List[str]
    recipe_match_text: Optional[str]
    match_score: Optional[float] # To store the quality of the match
    final_recipe_object: Optional[RecipeOutput]
    search_query: Optional[str] # For external search tool
