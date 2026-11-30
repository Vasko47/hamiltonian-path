import random,sys
with open("instances/random_n22.txt", "w") as f:
    edges = []
    f.write("22\n")
    for _ in range(random.randrange(45,90)):
        in_edge = random.randint(0,20)
        out_edge = random.randint(in_edge+1,21)
        if (in_edge,out_edge) in edges:
            continue
        else:
            edges.append((in_edge,out_edge))
            f.write(f"{in_edge} {out_edge}\n")
sys.stdout.write("Random n22 graph generated.")
sys.exit(0)