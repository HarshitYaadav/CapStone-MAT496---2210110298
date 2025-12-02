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
    """Conditional edge function to determine the next step."""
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

print("--- PANTRY CHEF TEST ---")
app = build_graph()

# Test 1: Good match (should use RAG)
print("\n=== TEST 1: bread, cheese, butter ===")
result1 = app.invoke({"pantry_input": "bread, cheese, butter"})
recipe1 = result1.get("final_recipe_object")
if recipe1:
    print(f"\n✅ Recipe: {recipe1.recipe_name}")
    print(f"Ingredients: {', '.join(recipe1.ingredients_required)}")
else:
    print("❌ No recipe generated")

# Test 2: Poor match (should use external search)
print("\n\n=== TEST 2: quinoa, kale, avocado ===")
result2 = app.invoke({"pantry_input": "quinoa, kale, avocado"})
recipe2 = result2.get("final_recipe_object")
if recipe2:
    print(f"\n✅ Recipe: {recipe2.recipe_name}")
    print(f"Ingredients: {', '.join(recipe2.ingredients_required)}")
else:
    print("❌ No recipe generated")

print("\n\n=== ALL TESTS COMPLETE ===")
