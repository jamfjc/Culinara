"""
Culinara - Smart Kitchen Assistant
"""

import sys
from culinara.manager import CulinaraManager

def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python main.py manage                    - Interactive mode")
        print("  python main.py <command> [arguments...]  - Single command mode")
        print("\nExamples:")
        print('  python main.py recipe list')
        print('  python main.py recipe view "Pancakes"')
        print('  python main.py plan')
        sys.exit(1)
    
    try:
        manager = CulinaraManager()
        
        if sys.argv[1].lower() == "manage":
            manager.interactive_mode()
        else:
            result = manager.execute_command(sys.argv[1:])
            print(result)
    
    except Exception as e:
        print(f"Application error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()