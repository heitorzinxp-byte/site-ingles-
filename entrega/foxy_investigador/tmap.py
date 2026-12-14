# Reordenação dos relatos: Toy Chica → Freddy → Toy Bonnie/BB → Withered Chica → Mangle
# + v6: relato da Withered Chica ganha áudio novo (L s) no lugar dos 3,5 s originais
BLK=[(19.6,23.1,29.0),(23.1,26.4,19.6),(26.4,32.5,22.9)]   # (início conteúdo, fim conteúdo, início na saída)
WL=7.47+.1+.5; WS=3.5; DELTA=WL-WS      # duração do bloco novo, do original e acréscimo no vídeo
def to_cont(t):
    if 29.0<=t<29.0+WL: return 19.6+(t-29.0)*WS/WL
    if t>=29.0+WL: t=t-DELTA
    for a,b,o in BLK:
        if o<=t<o+(b-a): return a+(t-o)
    return t
def to_out(tc):
    if 19.6<=tc<23.1: return 29.0+(tc-19.6)*WL/WS
    for a,b,o in BLK:
        if a<=tc<b: return o+tc-a
    return tc+DELTA if tc>=32.5 else tc
