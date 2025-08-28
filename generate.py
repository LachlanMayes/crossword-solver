import sys

from crossword import *


class CrosswordCreator():

    def __init__(self, crossword):
        """
        Create new CSP crossword generate.
        """
        self.crossword = crossword
        self.domains = {
            var: self.crossword.words.copy()
            for var in self.crossword.variables
        }

    def letter_grid(self, assignment):
        """
        Return 2D array representing a given assignment.
        """
        letters = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            direction = variable.direction
            for k in range(len(word)):
                i = variable.i + (k if direction == Variable.DOWN else 0)
                j = variable.j + (k if direction == Variable.ACROSS else 0)
                letters[i][j] = word[k]
        return letters

    def print(self, assignment):
        """
        Print crossword assignment to the terminal.
        """
        letters = self.letter_grid(assignment)
        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                if self.crossword.structure[i][j]:
                    print(letters[i][j] or " ", end="")
                else:
                    print("█", end="")
            print()

    def save(self, assignment, filename):
        """
        Save crossword assignment to an image file.
        """
        from PIL import Image, ImageDraw, ImageFont
        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        letters = self.letter_grid(assignment)

        # Create a blank canvas
        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size,
             self.crossword.height * cell_size),
            "black"
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):

                rect = [
                    (j * cell_size + cell_border,
                     i * cell_size + cell_border),
                    ((j + 1) * cell_size - cell_border,
                     (i + 1) * cell_size - cell_border)
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if letters[i][j]:
                        _, _, w, h = draw.textbbox((0, 0), letters[i][j], font=font)
                        draw.text(
                            (rect[0][0] + ((interior_size - w) / 2),
                             rect[0][1] + ((interior_size - h) / 2) - 10),
                            letters[i][j], fill="black", font=font
                        )

        img.save(filename)

    def solve(self):
        """
        Enforce node and arc consistency, and then solve the CSP.
        """
        self.enforce_node_consistency()
        self.ac3()
        return self.backtrack(dict())

# pre-processing step to ensure there are no words that do not much varaible length
    def enforce_node_consistency(self):
        for var in self.domains:
            words_to_remove = set()
            for word in self.domains[var]:
                if len(word) != var.length:
                    words_to_remove.add(word)
                
            for word in words_to_remove:
                self.domains[var].remove(word)

# checks at overlap with x and y word if not del word in x domain
    def revise(self, x, y):
        revised =  False
        overlap = self.crossword.overlaps.get((x,y))

        if overlap == None:
            return revised
        
        i,j = overlap
        for word_x in self.domains[x].copy():
            match = False
            for word_y in self.domains[y]:
                if word_x[i] == word_y[j]:
                    match = True
                    break

            if not match:
                self.domains[x].remove(word_x)
                revised = True
                
        return revised

#queue to repeatedly call `revise` on all pairs of neighboring variables until no more words can be removed
    def ac3(self, arcs=None):
        if arcs == None:
            queue = []
            for var1 in self.crossword.variables:
                for var2 in self.crossword.neighbors(var1):
                    queue.append((var1,var2))

        else: 
            queue =list(arcs)

        while queue:
            x, y = queue.pop(0)
            if self.revise(x,y):
                if not self.domains[x]:
                    return False
                
                for neighbor in self.crossword.neighbors(x):
                    if neighbor != y:
                        queue.append((neighbor,x))
                
        return True
    
# check to see if assignment is complete by comparing lengths of assignment and crossword varables 
    def assignment_complete(self, assignment):
        return len(assignment) == len(self.crossword.variables)
        
                
#partial check assignment agints three factors: word lengths, all used words are unique,  no character conflicts at overlap points
    def consistent(self, assignment):
        for var,word in assignment.items():
            if len(word) != var.length:
                return False 
                
        words = list(assignment.values())
        if len(set(words)) != len(words):
            return False
        
        for var in assignment:
            for neighbor in self.crossword.neighbors(var):
                if neighbor in assignment:
                    overlap = self.crossword.overlaps[var, neighbor]
                    i, j = overlap

                    if assignment[var][i] != assignment[neighbor][j]:
                        return False
        return True

#value ordering heuristic using LCV strategy given variable, it sorts its possible words starting words that have fewest optinkis tried first 
    def order_domain_values(self, var, assignment):
        elimination_counts = {}

        words_in_domain = self.domains[var]

        unassigned_neighbors = [
        neighbor for neighbor in self.crossword.neighbors(var)
        if neighbor not in assignment
        ]

        for word in words_in_domain:
            count = 0
            for neighbor in unassigned_neighbors:
                var_index, neighbor_index = self.crossword.overlaps[var, neighbor]
            
                for neighbor_word in self.domains[neighbor]:
                    if word[var_index] != neighbor_word[neighbor_index]:
                        count += 1
        
            elimination_counts[word] = count

        sorted_words = sorted(words_in_domain, key=lambda w: elimination_counts[w])

        return sorted_words

# variable ordering heuristic chooses the next variable to assign by picking the one with the  MRV, for tie-breakers uses Degree Heuristic
    def select_unassigned_variable(self, assignment):
        best_var = None
        min_domain_size = float('inf')
        max_degree = -1

        for var in self.crossword.variables:
            if var in assignment:
                continue
            current_domain_size = len(self.domains[var])
            current_degree = len(self.crossword.neighbors(var))

            if current_domain_size < min_domain_size:
                min_domain_size = current_domain_size
                max_degree = current_degree
                best_var = var

            elif current_domain_size == min_domain_size:
                if current_degree > max_degree:
                    max_degree = current_degree
                    best_var = var

        return best_var

        raise NotImplementedError

# recursive search engine  selects a variable (`select_unassigned_variable`), orders its values 
# (`order_domain_values`), and then recursively tries each valid assignment (`consistent`)
    def backtrack(self, assignment):
        if self.assignment_complete(assignment):
            return assignment
        
        var = self.select_unassigned_variable(assignment)

        for value in self.order_domain_values(var, assignment):
            new_assignment = assignment.copy()
            new_assignment[var] = value
            if self.consistent(new_assignment):
                 result = self.backtrack(new_assignment)

                 if result is not None:
                    return result
        return None
        


def main():

    # Check usage
    if len(sys.argv) not in [3, 4]:
        sys.exit("Usage: python generate.py structure words [output]")

    # Parse command-line arguments
    structure = sys.argv[1]
    words = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) == 4 else None

    # Generate crossword
    crossword = Crossword(structure, words)
    creator = CrosswordCreator(crossword)
    assignment = creator.solve()

    # Print result
    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)


if __name__ == "__main__":
    main()
