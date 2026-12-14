# Reordenação dos relatos: Toy Chica → Freddy → Toy Bonnie/BB → Withered Chica → Mangle
BLK=[(19.6,23.1,29.0),(23.1,26.4,19.6),(26.4,32.5,22.9)]   # (início conteúdo, fim conteúdo, início na saída)
def to_cont(t):
    for a,b,o in BLK:
        if o<=t<o+(b-a): return a+(t-o)
    return t
def to_out(tc):
    for a,b,o in BLK:
        if a<=tc<b: return o+tc-a
    return tc
