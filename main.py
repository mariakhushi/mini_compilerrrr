# main.py
import os, sys
from lexer import tokenize_summary
from syntax_analyzer import parse_to_ast
from semantic_analyzer import SymbolTable, first_pass_decls  # Make sure this import is correct
from ir_generation import gen_program
from optimizer import peephole_const_move
from codegen import tac_to_assembly

def read_source_from_cli() -> str:
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            return f.read()
    print("Enter your program (finish with an empty line, or press Enter for default):")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "":
            break
        lines.append(line)
    if lines:
        return "\n".join(lines)
    return """int main(){
  int a = 5;
  int b = 3;
  if (a > b) { print(a - b); } else { print(b - a); }
  int i = 0;
  while (i < 3) { print(i); i = i + 1; }
}"""

def main():
    # 👉 ফাংশনের একদম শুরুতে এই ব্লকটা রাখো
    if "--grammar" in sys.argv:
        from grammar_tools.grammar_demo import main as gmain
        gmain()
        return
    
    os.makedirs("out", exist_ok=True)
    src = read_source_from_cli()

    print("=== Source Code ===\n")
    print(src)

    # Phase-1: Lexical
    print("\n=== Phase-1: Lexical Tokens (summary) ===")
    cats = tokenize_summary(src)
    for k in ["Keyword", "Identifier", "Constant", "Operator", "Punctuation", "Comment"]:
        print(f"{k} ({len(cats[k])}): {', '.join(cats[k]) if cats[k] else '-'}")
    with open("out/tokens.txt", "w") as f:
        for k in cats:
            f.write(f"{k} ({len(cats[k])}): {', '.join(cats[k])}\n")

    # Phase-2: Syntax → AST
    print("\n=== Phase-2: Syntax (AST statements) ===")
    ast = parse_to_ast(src)
    for i, n in enumerate(ast, 1):
        print(i, n)

    # Phase-3: Semantic (Symbol Table)
    print("\n=== Phase-3: Semantic (Symbol Table after declarations) ===")
    st = SymbolTable()
    first_pass_decls(ast, st)  # Register declarations
    for row in st.dump():
        print(f"ID: {row[0]}, Name: {row[1]}, Type: {row[2]}, Size: {row[3]} bytes, Declared at: {row[5]}")
    with open("out/symtab.txt", "w") as f:
        for row in st.dump():
            f.write(str(row) + "\n")

    # Phase-4: IR (TAC)
    print("\n=== Phase-4: IR (Three Address Code) ===")
    tac = gen_program(ast, st)
    for line in tac:
        print(line)
    with open("out/ir_raw.tac", "w") as f:
        f.write("\n".join(tac))

    # Phase-5: Optimization
    print("\n=== Phase-5: Optimized TAC (peephole) ===")
    opt_tac = peephole_const_move(tac)
    for line in opt_tac:
        print(line)
    with open("out/ir_optimized.tac", "w") as f:
        f.write("\n".join(opt_tac))

    # Phase-6: Target Code (Assembly-like)
    print("\n=== Phase-6: Assembly-like Code ===")
    asm = tac_to_assembly(opt_tac)
    for line in asm:
        print(line)
    with open("out/assembly.txt", "w") as f:
        f.write("\n".join(asm))

    print("\nSaved: out/tokens.txt, out/symtab.txt, out/ir_raw.tac, out/ir_optimized.tac, out/assembly.txt")

if __name__ == "__main__":
    main()
