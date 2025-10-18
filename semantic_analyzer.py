# semantic_analyzer.py

class Symbol:
    def __init__(self, name, typ="int"):
        self.name = name
        self.typ = typ
        self.value = None
        self.lines_decl = []  # Store the line numbers of the declarations
        self.lines_use = []   # Store the line numbers of the usages
        self.size = self.get_size()  # Get the size of the type

    def get_size(self):
        # Data type size mapping
        type_size = {
            "int": 4,    # 4 bytes for int
            "float": 4,  # 4 bytes for float
            "double": 8, # 8 bytes for double
            "char": 1    # 1 byte for char
        }
        return type_size.get(self.typ, 0)  # Default to 0 if type is unknown


class SymbolTable:
    def __init__(self):
        # name -> Symbol
        self.table = {}

    def insert(self, name, typ="int", line=0):
        if name in self.table:
            raise RuntimeError(f"Duplicate declaration of '{name}' (line {line})")
        s = Symbol(name, typ)
        s.lines_decl.append(line)
        self.table[name] = s
        return s

    def lookup(self, name, line=0):
        s = self.table.get(name)
        if s and line:
            s.lines_use.append(line)
        return s

    def dump(self):
        rows = []
        for i, (name, s) in enumerate(self.table.items()):
            rows.append((i, name, s.typ, s.size, s.value, s.lines_decl, s.lines_use))
        return rows


# Register declarations before full codegen
def first_pass_decls(ast, symtab: SymbolTable):
    """register only declarations before full codegen"""
    for i, st in enumerate(ast, 1):
        if st[0] == "decl":
            name = st[1]
            if not symtab.lookup(name):
                symtab.insert(name, "int", line=i)
