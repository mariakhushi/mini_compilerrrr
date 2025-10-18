# grammar_demo.py
from grammar_tools.first_follow import compute_first, compute_follow, pretty_print_grammar
from grammar_tools.left_recursion import eliminate_left_recursion

def main():
    print("Enter grammar rules in the format: NonTerminal -> Production1 | Production2 ...")
    print("Example: E -> E + T | T")
    print("Enter multiple rules, separated by line breaks.")
    print("Press Ctrl+D (or Ctrl+Z in Windows) when you're finished.")
    
    grammar = {}

    # Read the whole grammar input till EOF (Ctrl+D)
    grammar_input = []
    try:
        while True:
            line = input()
            grammar_input.append(line.strip())
    except EOFError:  # EOF (Ctrl+D) pressed to end input
        pass

    # Parse the input and convert to the grammar structure
    for rule in grammar_input:
        if "->" in rule:
            left, right = rule.split("->")
            left = left.strip()
            right = right.strip()
            prods = [r.strip().split() for r in right.split("|")]
            grammar[left] = prods

    print("\n=== Your Input Grammar ===")
    pretty_print_grammar(grammar)

    # Compute FIRST and FOLLOW sets
    FIRST = compute_first(grammar)
    FOLLOW = compute_follow(grammar, list(grammar.keys())[0])  # Assume the first non-terminal as the start symbol

    print("\n=== FIRST Sets ===")
    for A in grammar:
        print(f"FIRST({A}) = {{{', '.join(sorted(FIRST[A]))}}}")

    print("\n=== FOLLOW Sets ===")
    for A in grammar:
        print(f"FOLLOW({A}) = {{{', '.join(sorted(FOLLOW[A]))}}}")

    print("\n=== Left Recursion Elimination ===")
    grammar_no_left_recursion = eliminate_left_recursion(grammar)
    pretty_print_grammar(grammar_no_left_recursion)

if __name__ == "__main__":
    main()
