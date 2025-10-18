# grammar_tools/left_recursion.py
# -------------------------------
# Removes indirect + immediate left recursion.
# Input/Output grammar format same as first_follow.py

from copy import deepcopy

EPS = "ε"

def unique_prime(base: str, existing: set[str]) -> str:
    # Generate A', A'' ... safely
    k = 1
    while True:
        cand = base + "'" * k
        if cand not in existing:
            return cand
        k += 1

def eliminate_immediate(A: str, prods: list[list[str]], nonterms: set[str]):
    # A → A α1 | ... | A αm | β1 | ... | βn  ==> 
    # A → β1 A' | ... | βn A'
    # A' → α1 A' | ... | αm A' | ε
    alphas, betas = [], []
    for p in prods:
        if len(p) > 0 and p[0] == A:
            alphas.append(p[1:])
        else:
            betas.append(p)
    if not alphas:
        return {A: prods}  # no change
    A_dash = unique_prime(A, nonterms | set([A]))
    nonterms.add(A_dash)
    new_A = [b + [A_dash] for b in betas] if betas else [[A_dash]]
    new_Ad = [a + [A_dash] for a in alphas] + [[EPS]]
    return {A: new_A, A_dash: new_Ad}

def eliminate_left_recursion(G: dict[str, list[list[str]]]) -> dict[str, list[list[str]]]:
    # Standard algorithm: order nonterminals A1..An,
    # for i=1..n:
    #   for j=1..i-1:
    #     replace Ai -> Aj γ with each production of Aj
    #   eliminate immediate LR on Ai
    nonterms = list(G.keys())
    H = {A: [p[:] for p in G[A]] for A in nonterms}

    for i, Ai in enumerate(nonterms):
        for j in range(i):
            Aj = nonterms[j]
            new_prods = []
            for p in H[Ai]:
                if len(p) > 0 and p[0] == Aj:
                    # replace Aj with each of its productions
                    for q in H[Aj]:
                        new_prods.append(q + p[1:])
                else:
                    new_prods.append(p)
            H[Ai] = new_prods
        # eliminate immediate LR on Ai
        branches = eliminate_immediate(Ai, H[Ai], set(H.keys()))
        # merge returned dict into H
        for k, v in branches.items():
            H[k] = v
    return H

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
    print("=== Original Grammar ===")
    pretty_print_grammar(G)
    H = eliminate_left_recursion(G)
    print("\n=== After Left Recursion Elimination ===")
    pretty_print_grammar(H)

if __name__ == "__main__":
    demo()
