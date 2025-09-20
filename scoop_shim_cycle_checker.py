import os
import re
from collections import defaultdict

# Directory to scan
SHIMS_DIR = r'C:\Users\EC\scoop\shims'

# ANSI color codes
RED = '\033[91m'
GREEN = '\033[92m'
RESET = '\033[0m'

def parse_shim_path(shim_file):
    """Parse the 'path =' line from a .shim file."""
    try:
        with open(shim_file, 'r', encoding='utf-8') as f:
            content = f.read()
        match = re.search(r'path\s*=\s*"([^"]+)"', content)
        if match:
            return match.group(1).strip()
        return None
    except Exception as e:
        print(f"{RED}Error reading {shim_file}: {e}{RESET}")
        return None

def build_graph(shim_files):
    """Build a graph of shim dependencies."""
    graph = defaultdict(list)
    shim_targets = {}
    
    for shim_file in shim_files:
        shim_name = os.path.splitext(os.path.basename(shim_file))[0]
        target_path = parse_shim_path(shim_file)
        if target_path:
            shim_targets[shim_name] = target_path
            # Check if target is in shims dir
            target_norm = os.path.normpath(target_path)
            shims_norm = os.path.normpath(SHIMS_DIR)
            if target_norm.startswith(shims_norm):
                # Extract the target shim name (assuming it's like other.exe in shims)
                target_base = os.path.basename(target_norm)
                target_shim = os.path.splitext(target_base)[0]
                if target_shim:  # Avoid empty
                    graph[shim_name].append(target_shim)
    
    return graph, shim_targets

def detect_cycles(graph):
    """Detect cycles in the graph using DFS."""
    visited = set()
    rec_stack = set()
    cycles = []

    def dfs(node, path):
        visited.add(node)
        rec_stack.add(node)
        path.append(node)
        
        for neighbor in graph[node]:
            if neighbor not in visited:
                if dfs(neighbor, path):
                    return True
            elif neighbor in rec_stack:
                # Cycle found
                cycle_start = path.index(neighbor)
                cycles.append(path[cycle_start:] + [neighbor])
                return True
        
        path.pop()
        rec_stack.remove(node)
        return False
    
    for node in list(graph.keys()):
        if node not in visited:
            path = []
            dfs(node, path)
    
    return cycles

def main():
    if not os.path.exists(SHIMS_DIR):
        print(f"{RED}Directory {SHIMS_DIR} does not exist.{RESET}")
        return
    
    shim_files = [os.path.join(SHIMS_DIR, f) for f in os.listdir(SHIMS_DIR) if f.endswith('.shim')]
    
    if not shim_files:
        print(f"{GREEN}No .shim files found in {SHIMS_DIR}.{RESET}")
        return
    
    graph, shim_targets = build_graph(shim_files)
    
    # Detect self-references (direct)
    self_refs = []
    for shim_name, target_path in shim_targets.items():
        target_base = os.path.splitext(os.path.basename(target_path))[0]
        target_dir = os.path.dirname(os.path.normpath(target_path))
        if target_dir == os.path.normpath(SHIMS_DIR) and target_base == shim_name:
            self_refs.append(shim_name)
    
    # Detect cycles
    cycles = detect_cycles(graph)
    
    # Report
    print("Scanning .shim files for self-references and cycles...\n")
    
    has_issues = False
    
    # Report self-references
    if self_refs:
        has_issues = True
        print(f"{RED}Direct self-references found:{RESET}")
        for ref in self_refs:
            print(f"  - {ref}")
        print()
    
    # Report cycles
    if cycles:
        has_issues = True
        print(f"{RED}Cycles found:{RESET}")
        for cycle in cycles:
            print(f"  - {' -> '.join(cycle)}")
        print()
    
    # Report individual shims
    print("Individual shim status:")
    for shim_file in sorted(shim_files):
        shim_name = os.path.splitext(os.path.basename(shim_file))[0]
        target_path = shim_targets.get(shim_name, "N/A")
        is_issue = shim_name in self_refs or any(shim_name in c for c in cycles)
        color = RED if is_issue else GREEN
        print(f"{color}{shim_name}: targets {target_path}{RESET}")
    
    if not has_issues:
        print(f"\n{GREEN}No issues found.{RESET}")
    
    # Wait for user input
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()