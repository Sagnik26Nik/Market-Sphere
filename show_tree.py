import os
from pathlib import Path

def show_tree(directory, prefix="", ignore_dirs={".git", "node_modules", "__pycache__", "venv"}):
    """Show directory tree structure"""
    path = Path(directory)
    
    # Get all items in directory
    items = sorted(path.iterdir(), key=lambda x: (not x.is_dir(), x.name))
    
    for i, item in enumerate(items):
        if item.name in ignore_dirs:
            continue
            
        is_last = i == len(items) - 1
        current_prefix = "└── " if is_last else "├── "
        print(f"{prefix}{current_prefix}{item.name}")
        
        if item.is_dir():
            next_prefix = prefix + ("    " if is_last else "│   ")
            show_tree(item, next_prefix, ignore_dirs)

if __name__ == "__main__":
    print("PaperTradingApp-main/")
    show_tree(".")