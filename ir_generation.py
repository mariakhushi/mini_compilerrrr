# ir_generation.py
from typing import List, Tuple
from semantic_analyzer import SymbolTable

_tmp = 0
_lbl = 0
def _new_tmp():
    global _tmp; t = f"t{_tmp}"; _tmp += 1; return t
def _new_lbl():
    global _lbl; L = f"L{_lbl}"; _lbl += 1; return L
def _reset():
    global _tmp, _lbl; _tmp = 0; _lbl = 0

def gen_expr(n, st: SymbolTable) -> Tuple[List[str], str]:
    k = n[0]
    if k == "num":
        t = _new_tmp(); return [f"{t} = {n[1]}"], t
    if k == "var":
        name = n[1]
        if not st.lookup(name): raise RuntimeError(f"Undeclared variable '{name}'")
        t = _new_tmp(); return [f"{t} = {name}"], t
    if k in ("add","sub","mul","div","eq","ne","gt","lt","ge","le"):
        op = {"add":"+","sub":"-","mul":"*","div":"/","eq":"==","ne":"!=",
              "gt":">","lt":"<","ge":">=","le":"<="}[k]
        c1,t1 = gen_expr(n[1], st); c2,t2 = gen_expr(n[2], st)
        t = _new_tmp(); return c1+c2+[f"{t} = {t1} {op} {t2}"], t
    raise RuntimeError(f"Unknown expr: {n}")

def gen_stmt(n, st: SymbolTable, line=0) -> List[str]:
    k = n[0]
    if k == "decl":
        name, init = n[1], n[2]
        if not st.lookup(name): st.insert(name, "int", line=line)
        if init is None: return [f"{name} = 0"]
        c,t = gen_expr(init, st); return c+[f"{name} = {t}"]
    if k == "assign":
        name, e = n[1], n[2]
        if not st.lookup(name): raise RuntimeError(f"Undeclared variable '{name}'")
        # compile-time div-by-zero
        if e[0]=="div" and isinstance(e[2], tuple) and e[2][0]=="num" and e[2][1]==0:
            raise RuntimeError("Division by zero detected at compile-time")
        c,t = gen_expr(e, st); return c+[f"{name} = {t}"]
    if k == "print":
        c,t = gen_expr(n[1], st); return c+[f"print {t}"]
    if k == "block":
        out: List[str] = []
        for s in n[1]: out += gen_stmt(s, st, line=line)
        return out
    if k == "if":
        cond, then, els = n[1], n[2], n[3]
        c,t = gen_expr(cond, st)
        L_else, L_end = _new_lbl(), _new_lbl()
        out = c + [f"ifFalse {t} goto {L_else}"]
        out += gen_stmt(then, st, line=line)
        out += [f"goto {L_end}", f"label {L_else}"]
        if els: out += gen_stmt(els, st, line=line)
        out += [f"label {L_end}"]
        return out
    if k == "while":
        cond, body = n[1], n[2]
        L_s, L_e = _new_lbl(), _new_lbl()
        c,t = gen_expr(cond, st)
        out = [f"label {L_s}"] + c + [f"ifFalse {t} goto {L_e}"]
        out += gen_stmt(body, st, line=line)
        out += [f"goto {L_s}", f"label {L_e}"]
        return out
    raise RuntimeError(f"Unknown stmt: {n}")

def gen_program(ast, st: SymbolTable) -> List[str]:
    _reset()
    code: List[str] = []
    for i, s in enumerate(ast, 1):
        code += gen_stmt(s, st, line=i)
    return code
