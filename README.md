# Scoop Shim Cycle Checker

A Python script to scan Scoop shim files for self-references and cyclic dependencies. It checks the `C:\Users\<YourUser>\scoop\shims` directory (configurable) for `.shim` files that point back to the same directory, identifying potential loops that could cause issues.

## Features
- Scans all `.shim` files in the specified directory.
- Detects direct self-references (e.g., a shim pointing to itself).
- Detects mutual/cyclic references (e.g., A points to B, B points to A).
- Color-coded output: Red for issues, Green for normal.
- Waits for user confirmation before exiting.
- Handles errors gracefully (e.g., file reading issues).

## Requirements
- Python 3.x (tested on 3.12+).
- No external dependencies—uses only standard libraries (`os`, `re`, `collections`).

## Installation
1. Clone the repository:
   ```
   git clone https://github.com/your-username/scoop-shim-cycle-checker.git
   ```
2. Navigate to the directory:
   ```
   cd scoop-shim-cycle-checker
   ```

## Usage
Run the script directly:
```
python shim_checker.py
```
- The script scans `C:\Users\EC\scoop\shims` by default (hardcoded; edit `SHIMS_DIR` in the script to change).
- Output includes:
  - List of self-references and cycles (if any).
  - Status of each shim file.
- Press Enter to exit after execution.

Example output:
```
Scanning .shim files for self-references and cycles...

Direct self-references found:
  - example_shim

Cycles found:
  - shimA -> shimB -> shimA

Individual shim status:
example_shim: targets C:\Users\EC\scoop\shims\example_shim.exe (red)
another_shim: targets C:\path\to\external.exe (green)

No issues found. (green)
```

## Customization
- Change the directory: Edit `SHIMS_DIR` in the script.
- For advanced users: The script builds a graph for cycle detection using DFS. Modify the `build_graph` or `detect_cycles` functions if needed.

## License
MIT License. See [LICENSE](LICENSE) file for details.

## Contributing
Feel free to open issues or pull requests for improvements, such as adding command-line arguments for the directory path.
