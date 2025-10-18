# optimizer.py
# খুব সিম্পল peephole:  (t = CONST ; x = t)  ==> (x = CONST) এবং t-assign drop
def peephole_const_move(tac_lines):
    out = []
    i = 0
    while i < len(tac_lines):
        line = tac_lines[i].strip()
        if i+1 < len(tac_lines):
            nxt = tac_lines[i+1].strip()
            # pattern: tK = <const>   AND   x = tK
            parts1 = line.split()
            parts2 = nxt.split()
            if len(parts1)==3 and parts1[1]=="=" and parts1[2].isdigit() and \
               len(parts2)==3 and parts2[1]=="=" and parts2[2]==parts1[0]:
                # replace with: x = CONST
                out.append(f"{parts2[0]} = {parts1[2]}")
                i += 2
                continue
        out.append(line)
        i += 1
    return out
