# 🍳 Pantry Chef: Inventory-Driven Recipe Recommender

**MAT496 Capstone Project**

## 🎥 Demo Video

[Watch Demo Video](https://youtu.be/B8hC0Bxl06g)

An intelligent agent that generates recipes based on available ingredients using LangGraph, RAG, and Tool Calling.

## 🎯 Project Overview

Pantry Chef solves the common problem of food waste and meal planning by recommending recipes based solely on ingredients you have at home. Simply input your pantry items, and the agent will:

1. Search a local recipe database (RAG)
2. Evaluate the match quality
3. Fall back to external search if needed
4. Return a structured recipe with instructions

## 🏗️ Architecture

### LangGraph Workflow

```
User Input → Parser → RAG Matcher → Match Checker
                                         ↓
                           High Match ↙     ↘ Low Match
                                     ↓         ↓
                              Synthesizer ← External Search
                                     ↓
                              Structured Recipe
```

### Components

- **Parser Node**: Extracts ingredient list from natural language
- **RAG Matcher**: Queries vector store for best recipe match
- **Match Checker**: Evaluates match quality (0.0-1.0 score)
- **External Search**: Uses Tavily API for web recipe search
- **Synthesizer**: Formats output into structured JSON

## 📋 Requirements Met

| Requirement | Implementation |
|-------------|----------------|
| LangGraph | Multi-node workflow with conditional edges |
| Tool Calling | Tavily search integration |
| RAG | ChromaDB vector store with 8 recipes |
| Structured Output | Pydantic RecipeOutput model |

## 🚀 Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Create a `.env` file:

```
GOOGLE_API_KEY=your_gemini_key
TAVILY_API_KEY=your_tavily_key
```

Get keys from:
- [Google AI Studio](https://aistudio.google.com/app/apikey)
- [Tavily](https://tavily.com/)

### 3. Run the Application

**Interactive Mode:**
```bash
python main.py
```

**Automated Test:**
```bash
python test_pantry.py
```

## 📝 Example Usage

```
Enter your ingredients: eggs, bread, butter

🍽️  RECIPE: Simple French Toast

🛒 INGREDIENTS:
 - bread
 - egg
 - milk
 - sugar
 - cinnamon
 - butter

🍳 INSTRUCTIONS:
 1. Whisk egg, milk, sugar, and cinnamon.
 2. Dip bread.
 3. Fry in butter until golden.

⚠️  MISSING INGREDIENTS:
 - milk
 - sugar
 - cinnamon
```

## 🗄️ Recipe Database

The RAG system includes 8 seed recipes:
- Bread Omelet
- Tomato Scrambled Eggs
- Simple French Toast
- Onion Salad
- Vegetable Pasta
- Grilled Cheese Sandwich
- Egg Fried Rice
- Pancakes

**To add more recipes**, edit `SEED_RECIPES` in `rag.py`.

## 🔧 Troubleshooting

### API Quota Errors

If you see "quota limit: 0", your Gemini API has hit the free tier limit.

**Solutions:**
1. Wait 24 hours for quota reset
2. Use a new API key
3. Switch to OpenAI (modify `nodes.py` line 11)

### Slow First Run

The first execution downloads the embedding model (~80MB). Subsequent runs are faster.

## 📂 Project Structure

```
capstone prjct/
├── main.py              # Entry point
├── nodes.py             # LangGraph nodes
├── rag.py               # Vector store setup
├── tools.py             # External search tool
├── state.py             # State definition
├── models.py            # Pydantic models
├── test_pantry.py       # Automated tests
├── requirements.txt     # Dependencies
└── .env                 # API keys (not in repo)
```

## 🎓 Academic Context

This project demonstrates:
- **Multi-agent workflows** using LangGraph
- **Retrieval-Augmented Generation** for knowledge grounding
- **Tool integration** for external data access
- **Structured output** for reliable parsing
- **Conditional logic** for intelligent routing

## 📄 License

MIT License - Created for MAT496 Capstone Project

