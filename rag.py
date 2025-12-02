import os
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document

# Seed Recipes
SEED_RECIPES = [
    {
        "name": "Bread Omelet",
        "ingredients": ["egg", "bread", "onion", "chili", "salt", "oil"],
        "instructions": "1. Beat eggs with chopped onions, chili, and salt. 2. Dip bread slices in the mixture. 3. Cook on a pan with oil until golden brown."
    },
    {
        "name": "Tomato Scrambled Eggs",
        "ingredients": ["egg", "tomato", "onion", "salt", "pepper", "oil"],
        "instructions": "1. Sauté chopped onions and tomatoes. 2. Pour in beaten eggs. 3. Scramble until cooked. Season with salt and pepper."
    },
    {
        "name": "Simple French Toast",
        "ingredients": ["bread", "egg", "milk", "sugar", "cinnamon", "butter"],
        "instructions": "1. Whisk egg, milk, sugar, and cinnamon. 2. Dip bread. 3. Fry in butter until golden."
    },
    {
        "name": "Onion Salad",
        "ingredients": ["onion", "tomato", "cucumber", "lemon", "salt", "pepper"],
        "instructions": "1. Chop all vegetables. 2. Toss with lemon juice, salt, and pepper."
    },
    {
        "name": "Vegetable Pasta",
        "ingredients": ["pasta", "tomato", "onion", "garlic", "olive oil", "basil"],
        "instructions": "1. Boil pasta. 2. Sauté onion and garlic in olive oil. 3. Add chopped tomatoes and cook until soft. 4. Mix with pasta and basil."
    },
    {
        "name": "Grilled Cheese Sandwich",
        "ingredients": ["bread", "cheese", "butter"],
        "instructions": "1. Butter bread slices. 2. Place cheese between slices. 3. Grill on pan until golden and cheese melts."
    },
    {
        "name": "Egg Fried Rice",
        "ingredients": ["rice", "egg", "onion", "soy sauce", "oil", "peas"],
        "instructions": "1. Scramble eggs. 2. Sauté onion and peas. 3. Add cooked rice and soy sauce. 4. Mix in eggs."
    },
    {
        "name": "Pancakes",
        "ingredients": ["flour", "milk", "egg", "sugar", "baking powder", "butter"],
        "instructions": "1. Mix dry ingredients. 2. Whisk wet ingredients. 3. Combine. 4. Cook on griddle."
    }
]

def get_recipe_text(recipe):
    return f"Recipe: {recipe['name']}\nIngredients: {', '.join(recipe['ingredients'])}\nInstructions: {recipe['instructions']}"

def initialize_rag():
    """Initializes the vector store with seed recipes."""
    
    documents = [Document(page_content=get_recipe_text(r), metadata={"name": r["name"]}) for r in SEED_RECIPES]
    
    # Using a local directory for persistence
    persist_directory = "./chroma_db"
    
    # Use local embeddings to avoid API limits
    # Requires: pip install sentence-transformers langchain-huggingface
    from langchain_huggingface import HuggingFaceEmbeddings
    embedding_function = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embedding_function,
        persist_directory=persist_directory
    )
    return vectorstore

def query_rag(vectorstore, query, k=1):
    """Queries the RAG database."""
    docs = vectorstore.similarity_search(query, k=k)
    return docs
