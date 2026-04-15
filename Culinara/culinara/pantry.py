import json

class Pantry:
    def __init__(self):
        self.inventory = {}
    
    def load_from_file(self, filename):
        """Load pantry inventory from JSON file"""
        try:
            with open(filename, 'r') as file:
                self.inventory = json.load(file)
        except FileNotFoundError:
            raise FileNotFoundError(f"Pantry file not found: {filename}")
        except json.JSONDecodeError:
            raise ValueError(f"Invalid JSON format in pantry file: {filename}")
    
    def save_to_file(self, filename):
        """Save pantry inventory to JSON file"""
        try:
            with open(filename, 'w') as file:
                json.dump(self.inventory, file, indent=2)
        except IOError:
            raise IOError(f"Could not save pantry file: {filename}")
    
    def add_ingredient(self, name, quantity):
        """Add ingredient to pantry"""
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        name = name.lower()
        if name in self.inventory:
            self.inventory[name] += quantity
        else:
            self.inventory[name] = quantity
    
    def use_ingredient(self, name, quantity):
        """Use ingredient from pantry"""
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        name = name.lower()
        if name not in self.inventory:
            raise ValueError(f"Ingredient '{name}' not found in pantry")
        
        if self.inventory[name] < quantity:
            raise ValueError(f"Cannot use {quantity} of '{name}', only {self.inventory[name]} available")
        
        self.inventory[name] -= quantity
        
        if self.inventory[name] == 0:
            del self.inventory[name]
    
    def get_quantity(self, ingredient_name):
        """Get quantity of an ingredient"""
        return self.inventory.get(ingredient_name.lower(), 0)
    
    def get_inventory(self):
        return self.inventory.copy()