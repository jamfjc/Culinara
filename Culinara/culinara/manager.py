import os
import json
from .recipe import RecipeBook
from .pantry import Pantry

class CulinaraManager:
    def __init__(self, config_file="config.json"):
        self.config = self._load_config(config_file)
        self.recipe_book = RecipeBook()
        self.pantry = Pantry()
        self._load_data()
    
    def _load_config(self, config_file):
        """Load configuration from JSON file"""
        try:
            with open(config_file, 'r') as file:
                return json.load(file)
        except FileNotFoundError:
            raise FileNotFoundError(f"Config file not found: {config_file}")
        except json.JSONDecodeError:
            raise ValueError(f"Invalid JSON format in config file: {config_file}")
    
    def _load_data(self):
        """Load recipe and pantry data"""
        self.recipe_book.load_from_file(self.config['recipe_file'])
        self.pantry.load_from_file(self.config['pantry_file'])
    
    def _save_pantry(self):
        """Save pantry data to file"""
        self.pantry.save_to_file(self.config['pantry_file'])
    
    def execute_command(self, command_parts):
        """Execute a single command"""
        if not command_parts:
            return "No command provided"
        
        command = command_parts[0].lower()
        
        try:
            if command == "recipe":
                return self._handle_recipe_command(command_parts[1:])
            elif command == "pantry":
                return self._handle_pantry_command(command_parts[1:])
            elif command == "plan":
                return self._handle_plan_command()
            elif command == "manage":
                return "Already in manage mode" if len(command_parts) == 1 else "Invalid command"
            else:
                return f"Unknown command: {command}"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _handle_recipe_command(self, args):
        """Handle recipe subcommands"""
        if not args:
            return "Recipe command requires subcommand: list, view, gap, cook"
        
        subcommand = args[0].lower()
        
        if subcommand == "list":
            return self._recipe_list()
        elif subcommand == "view":
            if len(args) < 2:
                return "Usage: recipe view \"<recipe_name>\""
            return self._recipe_view(' '.join(args[1:]).strip('"'))
        elif subcommand == "gap":
            if len(args) < 2:
                return "Usage: recipe gap \"<recipe_name>\""
            return self._recipe_gap(' '.join(args[1:]).strip('"'))
        elif subcommand == "cook":
            if len(args) < 2:
                return "Usage: recipe cook \"<recipe_name>\""
            return self._recipe_cook(' '.join(args[1:]).strip('"'))
        else:
            return f"Unknown recipe subcommand: {subcommand}"
    
    def _recipe_list(self):
        """List all available recipes"""
        recipe_names = self.recipe_book.get_recipe_names()
        if not recipe_names:
            return "No recipes available"
        
        result = "Available Recipes:\n"
        for i, name in enumerate(recipe_names, 1):
            result += f"{i}. {name}\n"
        return result.strip()
    
    def _recipe_view(self, recipe_name):
        """View details of a specific recipe"""
        recipe = self.recipe_book.find_recipe(recipe_name)
        if not recipe:
            return f"Recipe not found: {recipe_name}"
        return str(recipe)
    
    def _recipe_gap(self, recipe_name):
        """Generate shopping list for missing ingredients"""
        recipe = self.recipe_book.find_recipe(recipe_name)
        if not recipe:
            return f"Recipe not found: {recipe_name}"
        
        missing = recipe.get_missing_ingredients(self.pantry)
        if not missing:
            return f"No missing ingredients for '{recipe_name}'"
        
        result = f"Shopping List for '{recipe_name}':\n"
        for ingredient, quantity in missing.items():
            result += f"  - {ingredient}: {quantity}\n"
        return result.strip()
    
    def _recipe_cook(self, recipe_name):
        """Cook a recipe if possible"""
        recipe = self.recipe_book.find_recipe(recipe_name)
        if not recipe:
            return f"Recipe not found: {recipe_name}"
        
        if not recipe.is_cookable(self.pantry):
            missing = recipe.get_missing_ingredients(self.pantry)
            return f"Cannot cook '{recipe_name}'. Missing ingredients:\n" + \
                   "\n".join([f"  - {ingredient}: {quantity}" 
                            for ingredient, quantity in missing.items()])
        
        
        for ingredient, quantity in recipe.get_ingredients().items():
            self.pantry.use_ingredient(ingredient, quantity)
        
        self._save_pantry()
        return f"Successfully cooked '{recipe_name}'. Pantry has been updated."
    
    def _handle_pantry_command(self, args):
        """Handle pantry subcommands"""
        if not args:
            return "Pantry command requires subcommand: add, use, process"
        
        subcommand = args[0].lower()
        
        if subcommand == "add":
            if len(args) < 3:
                return "Usage: pantry add \"<ingredient_name>\" <quantity>"
            try:
                quantity = int(args[2])
                self.pantry.add_ingredient(args[1].strip('"'), quantity)
                self._save_pantry()
                return f"Successfully added {quantity} of '{args[1]}'"
            except ValueError as e:
                return f"Error: {str(e)}"
        
        elif subcommand == "use":
            if len(args) < 3:
                return "Usage: pantry use \"<ingredient_name>\" <quantity>"
            try:
                quantity = int(args[2])
                self.pantry.use_ingredient(args[1].strip('"'), quantity)
                self._save_pantry()
                return f"Successfully used {quantity} of '{args[1]}'"
            except ValueError as e:
                return f"Error: {str(e)}"
        
        elif subcommand == "process":
            if len(args) < 2:
                return "Usage: pantry process <filepath>"
            return self._pantry_process(args[1])
        
        else:
            return f"Unknown pantry subcommand: {subcommand}"
    
    def _pantry_process(self, filepath):
        """Process batch commands from file"""
        try:
            with open(filepath, 'r') as file:
                commands = file.readlines()
        except FileNotFoundError:
            return f"Batch file not found: {filepath}"
        
        report = []
        for i, line in enumerate(commands, 1):
            line = line.strip()
            if not line:
                continue
            
            parts = line.split()
            if len(parts) < 2:
                report.append(f"Line {i}: ERROR - Invalid command format")
                continue
            
            command_type = parts[0].upper()
            try:
                if command_type == "ADD":
                    if len(parts) < 3:
                        report.append(f"Line {i}: ERROR - ADD requires ingredient and quantity")
                        continue
                    quantity = int(parts[2])
                    self.pantry.add_ingredient(parts[1], quantity)
                    report.append(f"Line {i}: SUCCESS - ADD {parts[1]} {quantity}")
                
                elif command_type == "USE":
                    if len(parts) < 3:
                        report.append(f"Line {i}: ERROR - USE requires ingredient and quantity")
                        continue
                    quantity = int(parts[2])
                    self.pantry.use_ingredient(parts[1], quantity)
                    report.append(f"Line {i}: SUCCESS - USE {parts[1]} {quantity}")
                
                else:
                    report.append(f"Line {i}: ERROR - Unknown command '{command_type}'")
            
            except Exception as e:
                report.append(f"Line {i}: ERROR - {str(e)}")
        
        
        self._save_pantry()
        
        
        try:
            os.makedirs(os.path.dirname(self.config['report_file']), exist_ok=True)
            with open(self.config['report_file'], 'w') as report_file:
                report_file.write("\n".join(report))
        except IOError:
            return f"Error writing report file: {self.config['report_file']}"
        
        return f"Batch processing complete. See '{self.config['report_file']}' for details."
    
    def _handle_plan_command(self):
        """Show cookable recipes"""
        cookable = self.recipe_book.get_cookable_recipes(self.pantry)
        if not cookable:
            return "No cookable recipes with current pantry"
        
        result = "Cookable Recipes:\n"
        for recipe in cookable:
            result += f"  - {recipe.name}\n"
        return result.strip()
    
    def interactive_mode(self):
        """Run interactive command loop"""
        print("Culinara Kitchen Assistant - Interactive Mode")
        print("Type 'exit' to quit, 'help' for available commands\n")
        
        while True:
            try:
                user_input = input("> ").strip()
                if not user_input:
                    continue
                
                if user_input.lower() == 'exit':
                    print("Pantry saved. Goodbye!")
                    break
                elif user_input.lower() == 'help':
                    self._show_help()
                else:
                    result = self.execute_command(user_input.split())
                    print(result)
                    print()  
            
            except KeyboardInterrupt:
                print("\nPantry saved. Goodbye!")
                break
            except Exception as e:
                print(f"Unexpected error: {str(e)}")
    
    def _show_help(self):
        """Display available commands"""
        help_text = """
Available Commands:
  Recipe Commands:
    recipe list                                    - List all recipes
    recipe view "<recipe_name>"                    - View recipe details
    recipe gap "<recipe_name>"                     - Show missing ingredients
    recipe cook "<recipe_name>"                    - Cook a recipe

  Pantry Commands:
    pantry add "<ingredient_name>" <quantity>      - Add ingredient to pantry
    pantry use "<ingredient_name>" <quantity>      - Use ingredient from pantry
    pantry process <filepath>                      - Process batch commands

  Analysis Commands:
    plan                                           - Show cookable recipes

  Session Commands:
    exit                                           - Exit interactive mode
    help                                           - Show this help message
"""
        print(help_text)