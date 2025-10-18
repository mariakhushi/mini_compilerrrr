# lexer.py
import re

KEYWORDS = {"int", "print", "if", "else", "while", "main"}
OPERATORS = {"==","!=",">=","<=","+","-","*","/","=","<",">"}
PUNCTS = {";", ",", "(", ")", "{", "}"}

_token_spec = [
    ("COMMENT",  r"//[^\n]*"),
    ("NUMBER",   r"\d+"),
    ("ID",       r"[A-Za-z_][A-Za-z0-9_]*"),
    ("OP",       r"==|!=|>=|<=|[+\-*/=<>]"),
    ("PUNCT",    r"[;,(){}]"),
    ("SKIP",     r"[ \t\r\n]+"),
    ("MISMATCH", r"."),
]
_tok_re = re.compile("|".join(f"(?P<{n}>{p})" for n, p in _token_spec))

def tokenize_summary(code: str):
    cats = {"Keyword":[], "Identifier":[], "Constant":[], "Operator":[], "Punctuation":[], "Comment":[]}
    for m in _tok_re.finditer(code):
        k = m.lastgroup; v = m.group()
        if k == "COMMENT": cats["Comment"].append(v); continue
        if k == "SKIP":    continue
        if k == "NUMBER":  cats["Constant"].append(v); continue
        if k == "ID":
            (cats["Keyword"] if v in KEYWORDS else cats["Identifier"]).append(v); continue
        if k == "OP":      cats["Operator"].append(v); continue
        if k == "PUNCT":   cats["Punctuation"].append(v); continue
        if k == "MISMATCH": raise ValueError(f"Unexpected char: {v}")
    return cats
