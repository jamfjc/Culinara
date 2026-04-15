# Culinara(Project/Stage Name)
A Python command-line kitchen assistant for managing recipes and pantry inventory. Browse and cook recipes, track ingredients, generate shopping lists for missing items, and process batch pantry updates from a file — all from the terminal.

# Culinara — Smart Kitchen Assistant(Project Design)

A Python command-line application for managing your kitchen.
Load recipes and pantry inventory from JSON files, check what
you can cook, track missing ingredients, and process bulk
pantry updates through a batch file.

---

## How to Run

```bash
# Interactive mode
python main.py manage

# Single command mode
python main.py <command> [arguments]
```
<img width="401" height="62" alt="image" src="https://github.com/user-attachments/assets/b2b8ccce-214c-442a-a705-06dc6e75cb14" />

<img width="216" height="140" alt="Screenshot 2026-04-15 at 21 36 24" src="https://github.com/user-attachments/assets/c473c147-dc22-4fa3-9ed1-6e1821e2838b" />

---

**Project Structure**
PY01/
├── main.py                   # Entry point
├── config.json               # File path configuration
├── shopping_list.txt         # Example batch command file
├── data/
│   ├── recipes.json          # Recipe definitions
│   └── pantry.json           # Current pantry inventory
├── reports/
│   └── report.txt            # Output from batch processing
└── culinara/
    ├── __init__.py
    ├── manager.py            # CulinaraManager — command handler
    ├── pantry.py             # Pantry — inventory management
    └── recipe.py             # Recipe and RecipeBook

---

**Configuration**
config.json defines the file paths used by the application:    
{
  "recipe_file": "data/recipes.json",
  "pantry_file": "data/pantry.json",
  "report_file": "reports/report.txt"
}

## Commands

### Recipe Commands

| Command | Description |
|---------|-------------|
| `recipe list` | List all available recipes |
| `recipe view "<name>"` | View a recipe's ingredients |
| `recipe gap "<name>"` | Show missing ingredients needed to cook it |
| `recipe cook "<name>"` | Cook the recipe and deduct ingredients from pantry |

---

### Pantry Commands

| Command | Description |
|---------|-------------|
| `pantry add "<ingredient>" <qty>` | Add quantity of an ingredient |
| `pantry use "<ingredient>" <qty>` | Use quantity of an ingredient |
| `pantry process <filepath>` | Process a batch file of ADD/USE commands |

---

### Plan Command

| Command | Description |
|---------|-------------|
| `plan` | List all recipes cookable with current pantry |

---

## Batch Processing

The `pantry process` command reads a plain text file where each line is an `ADD` or `USE` command:
ADD flour 800
ADD sugar 400
USE eggs 2

After processing, a report is written to `reports/report.txt` showing success or error for each line:
Line 1: SUCCESS - ADD flour 800
Line 2: SUCCESS - ADD sugar 400
Line 3: ERROR - Cannot use 8 of 'eggs', only 6 available


---

## Classes

### `Pantry`

Manages the kitchen inventory stored as a dictionary of ingredient names to quantities.

- `load_from_file(filename)` — loads inventory from a JSON file

- `save_to_file(filename)` — saves current inventory to a JSON file

- `add_ingredient(name, quantity)` — adds quantity to an ingredient, creates it if new. Raises `ValueError` if quantity ≤ 0

- `use_ingredient(name, quantity)` — deducts quantity from an ingredient. Raises `ValueError` if not found or insufficient. Removes ingredient if quantity reaches 0

- `get_quantity(ingredient_name)` — returns current quantity, 0 if not in pantry

- `get_inventory()` — returns a copy of the full inventory dictionary

---

### `Recipe`

Represents a single recipe with a name and a dictionary of required ingredients.

- `get_ingredients()` — returns the ingredients dictionary

- `is_cookable(pantry)` — returns `True` if all ingredients are available in sufficient quantities

- `get_missing_ingredients(pantry)` — returns a dictionary of ingredients and the shortfall amount needed

- `__str__()` — formatted string showing recipe name and all ingredients

---

### `RecipeBook`

Manages a collection of `Recipe` objects loaded from a JSON file.

- `load_from_file(filename)` — loads all recipes from a JSON file

- `get_recipe_names()` — returns a list of all recipe names

- `find_recipe(name)` — finds a recipe by name (case-insensitive), returns `None` if not found

- `get_cookable_recipes(pantry)` — returns a list of all recipes that can be cooked with the current pantry

---

### `CulinaraManager`

The main controller that ties everything together. Loads config, initialises `RecipeBook` and `Pantry`, and routes all commands.

- `execute_command(command_parts)` — parses and executes a command from a list of strings

- `interactive_mode()` — starts an interactive REPL loop accepting commands from the user

- `_recipe_list()` — returns formatted list of all recipes

- `_recipe_view(name)` — returns formatted recipe details

- `_recipe_gap(name)` — returns shopping list of missing ingredients

- `_recipe_cook(name)` — cooks a recipe if possible, deducts from pantry and saves

- `_handle_pantry_command(args)` — routes pantry subcommands

- `_pantry_process(filepath)` — processes a batch file and writes a report

- `_handle_plan_command()` — returns list of currently cookable recipes

---

## Data Format

### `recipes.json`

```json
[
  {
    "name": "Pancakes",
    "ingredients": {
      "flour": 200,
      "eggs": 1,
      "milk": 300
    }
  }
]
```
### **pantry.json**
```json
{
  "flour": 1500,
  "eggs": 6,
  "milk": 500
}
```

### **Built With**

Python 3

JSON — data storage for recipes and pantry

Standard library only (json, os, sys) — no external dependencies
