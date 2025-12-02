from pydantic import BaseModel, Field
from typing import List

class RecipeOutput(BaseModel):
    """Structured output for the final recipe."""
    recipe_name: str = Field(description="The name of the recipe.")
    ingredients_required: List[str] = Field(description="List of ingredients needed for the recipe.")
    instructions: List[str] = Field(description="Step-by-step cooking instructions.")
    missing_ingredients: List[str] = Field(description="List of ingredients the user is missing, if any.", default=[])
