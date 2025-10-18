# grammar_tools/first_follow.py
# -----------------------------
# Grammar format: dict[str, list[list[str]]]
# Example:
#   G = {
#     "E": [["E", "+", "T"], ["T"]],
#     "T": [["T", "*", "F"], ["F"]],
#     "F": [["(", "E", ")"], ["id"]],
#   }
# Use 'ε' (Greek epsilon) for epsilon-productions.

from collections import defaultdict

EPS = "ε"

def is_terminal(sym: str, grammar: dict) -> bool:
    return sym not in grammar or sym == EPS

def compute_first(grammar: dict[str, list[list[str]]]) -> dict[str, set[str]]:
    FIRST = {A: set() for A in grammar}
    # terminals that appear on RHS only
    for A, prods in grammar.items():
        for prod in prods:
            for X in prod:
                if is_terminal(X, grammar) and X != EPS:
                    FIRST.setdefault(X, set()).add(X)

    changed = True
    while changed:
        changed = False
        for A, prods in grammar.items():
            before = len(FIRST[A])
            for alpha in prods:
                # alpha = X1 X2 ... Xk
                if len(alpha) == 0:
                    FIRST[A].add(EPS)
                    continue
                nullable_prefix = True
                for X in alpha:
                    FIRST.setdefault(X, set())
                    FIRST[A].update(FIRST[X] - {EPS})
                    if EPS not in FIRST[X]:
                        nullable_prefix = False
                        break
                if nullable_prefix:
                    FIRST[A].add(EPS)
            if len(FIRST[A]) > before:
                changed = True
    return FIRST

def first_of_string(seq: list[str], FIRST: dict[str, set[str]], grammar: dict) -> set[str]:
    out = set()
    nullable = True
    for X in seq:
        s = FIRST.get(X, {X} if is_terminal(X, grammar) else set())
        out.update(s - {EPS})
        if EPS not in s:
            nullable = False
            break
    if nullable:
        out.add(EPS)
    return out

def compute_follow(grammar: dict[str, list[list[str]]], start: str) -> dict[str, set[str]]:
    FIRST = compute_first(grammar)
    FOLLOW = {A: set() for A in grammar}
    FOLLOW[start].add("$")

    changed = True
    while changed:
        changed = False
        for A, prods in grammar.items():
            for alpha in prods:
                for i, B in enumerate(alpha):
                    if B in grammar:  # B is nonterminal
                        beta = alpha[i+1:]
                        first_beta = first_of_string(beta, FIRST, grammar)
                        before = len(FOLLOW[B])
                        FOLLOW[B].update(first_beta - {EPS})
                        if EPS in first_beta or len(beta) == 0:
                            FOLLOW[B].update(FOLLOW[A])
                        if len(FOLLOW[B]) > before:
                            changed = True
    return FOLLOW

def pretty_print_grammar(G: dict[str, list[list[str]]]):
    for A, prods in G.items():
        rhs = " | ".join([" ".join(p) if p else EPS for p in prods])
        print(f"{A} → {rhs}")

def demo():
    G = {
        "E": [["E", "+", "T"], ["T"]],
        "T": [["T", "*", "F"], ["F"]],
        "F": [["(", "E", ")"], ["id"]],
    }
    print("=== Grammar ===")
    pretty_print_grammar(G)
    FIRST = compute_first(G)
    FOLLOW = compute_follow(G, "E")
    print("\n=== FIRST sets ===")
    for A in G:
        print(f"FIRST({A}) = {{{', '.join(sorted(FIRST[A]))}}}")
    print("\n=== FOLLOW sets ===")
    for A in G:
        print(f"FOLLOW({A}) = {{{', '.join(sorted(FOLLOW[A]))}}}")

if __name__ == "__main__":
    demo()
