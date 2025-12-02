from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from state import PantryState
from models import RecipeOutput
from rag import query_rag, initialize_rag
from tools import get_search_tool
import json

# Initialize LLM
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

# Initialize RAG (Global for now, or passed in config)
# In a real production app, this should be handled better, but for this scope it's fine.
vectorstore = initialize_rag()

def parser_node(state: PantryState):
    """Parses user input into a list of ingredients."""
    print("--- PARSER NODE ---")
    pantry_input = state["pantry_input"]
    
    prompt = PromptTemplate(
        template="Extract a list of ingredients from the following text. Return ONLY a comma-separated list of ingredients, nothing else.\n\nText: {text}",
        input_variables=["text"]
    )
    chain = prompt | llm
    result = chain.invoke({"text": pantry_input})
    
    # Simple string parsing
    ingredients = [i.strip() for i in result.content.split(',')]
    print(f"Parsed Ingredients: {ingredients}")
    return {"parsed_ingredients": ingredients}

def recipe_matcher_node(state: PantryState):
    """Queries RAG for the best matching recipe."""
    print("--- RECIPE MATCHER NODE ---")
    ingredients = state["parsed_ingredients"]
    query = f"Recipe with {', '.join(ingredients)}"
    
    docs = query_rag(vectorstore, query)
    
    if docs:
        best_match = docs[0].page_content
        print(f"Best RAG Match: {best_match[:50]}...")
        return {"recipe_match_text": best_match}
    else:
        return {"recipe_match_text": None}

def match_checker_node(state: PantryState):
    """
    Evaluates the quality of the match.
    This is actually a conditional edge logic, but we can compute a score here if we want.
    For this simple implementation, we'll ask the LLM to score it or just check overlap.
    Let's use the LLM to evaluate if the recipe is a good match for the ingredients.
    """
    print("--- MATCH CHECKER NODE ---")
    ingredients = state["parsed_ingredients"]
    recipe_text = state.get("recipe_match_text")
    
    if not recipe_text:
        return {"match_score": 0.0}

    prompt = PromptTemplate(
        template="""
        You are a chef. 
        User has these ingredients: {ingredients}
        Proposed recipe: {recipe}
        
        Does this recipe use MOST of the user's main ingredients? 
        Return a score from 0.0 to 1.0, where 1.0 is a perfect match.
        Return ONLY the number.
        """,
        input_variables=["ingredients", "recipe"]
    )
    chain = prompt | llm
    try:
        score = float(chain.invoke({"ingredients": ", ".join(ingredients), "recipe": recipe_text}).content.strip())
    except:
        score = 0.5 # Default fallback
        
    print(f"Match Score: {score}")
    return {"match_score": score}

def external_search_node(state: PantryState):
    """Searches externally if RAG match is poor."""
    print("--- EXTERNAL SEARCH NODE ---")
    ingredients = state["parsed_ingredients"]
    query = f"simple recipe using {', '.join(ingredients)}"
    
    tool = get_search_tool()
    results = tool.invoke(query)
    
    # Naively take the first result's content or snippet
    # Tavily returns a list of dicts with 'content'
    if results:
        # Combine top 2 results for context
        search_context = "\n\n".join([r['content'] for r in results[:2]])
        print("External search found results.")
        return {"recipe_match_text": search_context}
    else:
        return {"recipe_match_text": "No recipe found."}

def synthesizer_node(state: PantryState):
    """Formats the final output."""
    print("--- SYNTHESIZER NODE ---")
    recipe_text = state["recipe_match_text"]
    ingredients = state["parsed_ingredients"]
    
    parser = PydanticOutputParser(pydantic_object=RecipeOutput)
    
    prompt = PromptTemplate(
        template="""
        You are a helpful chef assistant.
        Based on the following recipe text, create a structured recipe output.
        
        User's available ingredients: {ingredients}
        
        Recipe Text:
        {recipe_text}
        
        {format_instructions}
        """,
        input_variables=["ingredients", "recipe_text"],
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )
    
    chain = prompt | llm
    try:
        result = chain.invoke({"ingredients": ", ".join(ingredients), "recipe_text": recipe_text})
        parsed_result = parser.parse(result.content)
        return {"final_recipe_object": parsed_result}
    except Exception as e:
        print(f"Error parsing output: {e}")
        # Fallback empty object
        return {"final_recipe_object": RecipeOutput(recipe_name="Error", ingredients_required=[], instructions=["Could not generate recipe."])}
