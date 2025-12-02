import os
from dotenv import load_dotenv
load_dotenv()

from langgraph.graph import StateGraph, END
from state import PantryState
from nodes import (
    parser_node,
    recipe_matcher_node,
    match_checker_node,
    external_search_node,
    synthesizer_node
)

def route_based_on_match(state: PantryState):
    """
    Conditional edge function to determine the next step.
    """
    score = state.get("match_score", 0.0)
    if score >= 0.7:
        print("--- DECISION: HIGH MATCH (RAG) ---")
        return "synthesizer"
    else:
        print("--- DECISION: LOW MATCH (EXTERNAL SEARCH) ---")
        return "external_search"

def build_graph():
    """Constructs the LangGraph."""
    workflow = StateGraph(PantryState)
    
    # Add Nodes
    workflow.add_node("parser", parser_node)
    workflow.add_node("recipe_matcher", recipe_matcher_node)
    workflow.add_node("match_checker", match_checker_node)
    workflow.add_node("external_search", external_search_node)
    workflow.add_node("synthesizer", synthesizer_node)
    
    # Add Edges
    workflow.set_entry_point("parser")
    workflow.add_edge("parser", "recipe_matcher")
    workflow.add_edge("recipe_matcher", "match_checker")
    
    # Conditional Edge
    workflow.add_conditional_edges(
        "match_checker",
        route_based_on_match,
        {
            "synthesizer": "synthesizer",
            "external_search": "external_search"
        }
    )
    
    workflow.add_edge("external_search", "synthesizer")
    workflow.add_edge("synthesizer", END)
    
    return workflow.compile()

def main():
    print("--- PANTRY CHEF INITIALIZED ---")
    
    # Ensure API keys are present (User must set these)
    if not os.environ.get("GOOGLE_API_KEY"):
        print("WARNING: GOOGLE_API_KEY not found in environment variables.")
    if not os.environ.get("TAVILY_API_KEY"):
        print("WARNING: TAVILY_API_KEY not found in environment variables.")

    app = build_graph()
    
    # Example Interaction Loop
    while True:
        user_input = input("\nEnter your ingredients (or 'q' to quit): ")
        if user_input.lower() in ['q', 'quit', 'exit']:
            break
            
        initial_state = {"pantry_input": user_input}
        
        print(f"\nProcessing: {user_input}...\n")
        
        try:
            result = app.invoke(initial_state)
            
            final_recipe = result.get("final_recipe_object")
            if final_recipe:
                print("\n" + "="*40)
                print(f"🍽️  RECIPE: {final_recipe.recipe_name}")
                print("="*40)
                print("\n🛒 INGREDIENTS:")
                for ing in final_recipe.ingredients_required:
                    print(f" - {ing}")
                
                print("\n🍳 INSTRUCTIONS:")
                for step in final_recipe.instructions:
                    print(f" {step}")
                    
                if final_recipe.missing_ingredients:
                    print("\n⚠️  MISSING INGREDIENTS:")
                    for missing in final_recipe.missing_ingredients:
                        print(f" - {missing}")
            else:
                print("Sorry, could not generate a recipe.")
                
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
