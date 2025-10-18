# codegen.py
from typing import List

def tac_to_assembly(tac: List[str]) -> List[str]:
    asm: List[str] = []
    for line in tac:
        parts = line.split()
        if not parts: continue
        if parts[0] == "print":
            asm.append(f"PRINT {parts[1]}"); continue
        if parts[0] == "label":
            asm.append(f"LABEL {parts[1]}"); continue
        if parts[0] == "goto":
            asm.append(f"JMP {parts[1]}"); continue
        if parts[0] == "ifFalse":
            asm.append(f"JZ {parts[1]} {parts[3]}"); continue
        if "=" in parts:
            dst = parts[0]
            if len(parts)==5:   # x = y op z
                _,_,a,op,b = parts
                asm += [f"LOAD {a}", f"LOAD {b}",
                        {"+" :"ADD","-":"SUB","*":"MUL","/":"DIV",
                         "==":"CMPEQ","!=":"CMPNE",
                         ">":"CMPGT","<":"CMPLT",
                         ">=":"CMPGE","<=":"CMPLE"}[op],
                        f"STORE {dst}"]
            elif len(parts)==3: # x = y
                _,_,a = parts
                asm += [f"LOAD {a}", f"STORE {dst}"]
            else:
                asm.append(f"# UNHANDLED {line}")
        else:
            asm.append(f"# UNHANDLED {line}")
    return asm
