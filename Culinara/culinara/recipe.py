import json

class Recipe:
    def __init__(self, name, ingredients):
        self.name = name
        self.ingredients = ingredients  
    
    def __str__(self):
        return f"Recipe: {self.name}\nIngredients:\n" + \
               "\n".join([f"  - {ingredient}: {quantity}" 
                         for ingredient, quantity in self.ingredients.items()])
    
    def get_ingredients(self):
        return self.ingredients
    
    def is_cookable(self, pantry):
        """Check if all ingredients are available in sufficient quantities"""
        for ingredient, required in self.ingredients.items():
            if pantry.get_quantity(ingredient) < required:
                return False
        return True
    
    def get_missing_ingredients(self, pantry):
        """Calculate missing ingredients for this recipe"""
        missing = {}
        for ingredient, required in self.ingredients.items():
            available = pantry.get_quantity(ingredient)
            if available < required:
                missing[ingredient] = required - available
        return missing

class RecipeBook:
    def __init__(self):
        self.recipes = []
    
    def load_from_file(self, filename):
        """Load recipes from JSON file"""
        try:
            with open(filename, 'r') as file:
                recipes_data = json.load(file)
                self.recipes = [Recipe(recipe['name'], recipe['ingredients']) 
                               for recipe in recipes_data]
        except FileNotFoundError:
            raise FileNotFoundError(f"Recipe file not found: {filename}")
        except json.JSONDecodeError:
            raise ValueError(f"Invalid JSON format in recipe file: {filename}")
    
    def get_recipe_names(self):
        return [recipe.name for recipe in self.recipes]
    
    def find_recipe(self, name):
        """Find recipe by name (case-insensitive)"""
        for recipe in self.recipes:
            if recipe.name.lower() == name.lower():
                return recipe
        return None
    
    def get_cookable_recipes(self, pantry):
        """Get list of recipes that can be cooked with current pantry"""
        return [recipe for recipe in self.recipes if recipe.is_cookable(pantry)]