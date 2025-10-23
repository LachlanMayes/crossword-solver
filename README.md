# Crossword Puzzle Solver

A Python implementation of a Constraint Satisfaction Problem (CSP) solver for generating crossword puzzles. This project uses classical AI techniques including backtracking search, arc consistency (AC-3), and intelligent heuristics to efficiently solve crossword puzzles.

## Features

- **CSP-Based Solving**: Models crossword generation as a constraint satisfaction problem
- **Arc Consistency (AC-3)**: Pre-processing technique to reduce search space
- **Intelligent Heuristics**:
  - Minimum Remaining Values (MRV) for variable selection
  - Degree Heuristic for tie-breaking
  - Least Constraining Value (LCV) for value ordering
- **Visual Output**: Generates PNG images of completed crosswords
- **Flexible Input**: Accepts custom puzzle structures and word lists

## Requirements

```
Python 3.x
PIL (Pillow)
```

Install dependencies:
```bash
pip install Pillow
```

## Usage

### Basic Usage

```bash
python generate.py structure.txt words.txt
```

### With Image Output

```bash
python generate.py structure.txt words.txt output.png
```

### Input File Formats

#### Structure File
Define the crossword grid structure using:
- `_` = Empty cell (where letters go)
- Any other character = Block/wall (no letter)

Example (`structure.txt`):
```
___
___
___
```

This creates a 3x3 grid where words can be placed.

#### Words File
One word per line, any length:

Example (`words.txt`):
```
CAT
DOG
CAR
BAT
RAT
TAR
```

## How It Works

### 1. Problem Setup
The solver converts the crossword into a CSP where:
- **Variables**: Each word slot (horizontal or vertical)
- **Domains**: Possible words that fit each slot
- **Constraints**: Letters must match at intersection points

### 2. Pre-processing

**Node Consistency**
- Removes words that don't match variable length requirements

**Arc Consistency (AC-3)**
- Eliminates word choices that have no valid matching words at intersections
- Significantly reduces the search space before backtracking begins

### 3. Backtracking Search

The solver uses intelligent heuristics to efficiently explore possibilities:

**Variable Selection (MRV + Degree Heuristic)**
- Chooses variables with fewest remaining values first
- Breaks ties by selecting variables with most constraints (neighbors)
- Fails fast on impossible assignments

**Value Ordering (LCV)**
- Tries values that eliminate fewest options for neighboring variables
- Maximizes chances of finding a solution quickly

**Consistency Checking**
- Validates that assignments satisfy all constraints:
  - Correct word lengths
  - No duplicate words
  - Matching letters at intersections

## Algorithm Components

### Core Methods

#### `enforce_node_consistency()`
Removes words from domains that don't match the required length for each variable.

#### `revise(x, y)`
Makes variable `x` arc-consistent with respect to variable `y` by removing values from `x`'s domain that don't have a matching value in `y`'s domain at their overlap point.

#### `ac3(arcs=None)`
Implements the AC-3 algorithm to enforce arc consistency across all variable pairs. Returns `False` if any domain becomes empty (no solution possible).

#### `select_unassigned_variable(assignment)`
Chooses the next variable to assign using:
1. MRV: Pick variable with smallest domain
2. Degree Heuristic: Break ties by choosing variable with most neighbors

#### `order_domain_values(var, assignment)`
Orders values for a variable using LCV: values that rule out fewer choices for neighboring variables are tried first.

#### `backtrack(assignment)`
Recursive backtracking search that builds up a complete, consistent assignment by:
1. Selecting an unassigned variable
2. Trying values in LCV order
3. Recursively solving the remaining problem
4. Backtracking if no solution is found

## Example Output

### Terminal Output
```
$ python generate.py data/structure1.txt data/words1.txt

C A T
O   A
D O G
```

### Generated Image
Creates a professional crossword grid with:
- White cells for letters
- Black cells for blocks
- Centered letter placement
- Clean grid lines

## Project Structure

```
.
├── generate.py           # Main solver implementation (CSP logic)
├── crossword.py          # Crossword data structures and parsing
├── data/
│   ├── structure1.txt    # Example puzzle structure
│   ├── structure2.txt    # Another structure
│   ├── words1.txt        # Word list 1
│   └── words2.txt        # Word list 2
├── assets/
│   └── fonts/
│       └── OpenSans-Regular.ttf  # Font for image generation
└── output.png            # Generated crossword image
```

## Technical Details

### Data Structures

**Variable Class**
- Represents a word slot with position `(i, j)`, direction, and length
- Stores cells occupied by the variable
- Supports hashing for use in dictionaries

**Crossword Class**
- Parses structure and word files
- Identifies all variables (word slots)
- Computes overlaps between variable pairs
- Provides neighbor lookup functionality

**CrosswordCreator Class**
- Maintains domains (possible words) for each variable
- Implements CSP solving algorithms
- Handles visualization and output

### Constraint Types

1. **Unary Constraints**: Word length must match variable length
2. **Binary Constraints**: Overlapping letters must match
3. **Global Constraints**: All words must be unique

## Complexity

- **Worst Case**: O(d^n) where d is domain size and n is number of variables
- **With Heuristics**: Dramatically reduced in practice
- **AC-3 Pre-processing**: Reduces domains before search begins

## Educational Context

This project demonstrates:
- Constraint Satisfaction Problems (CSP)
- Backtracking search algorithms
- Arc consistency algorithms
- Heuristic design for search optimization
- Problem modeling in AI

## Troubleshooting

**No solution found**
- Word list may not contain valid combinations
- Puzzle structure may be over-constrained
- Try a larger word list or simpler structure

**Font errors**
- Ensure OpenSans-Regular.ttf is in `assets/fonts/`
- Or modify the code to use a system font
