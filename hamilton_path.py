import sys
import os
from argparse import ArgumentParser


class HamiltonPathSAT:
    def __init__(self):
        self.nodes = []
        self.edges = []
        self.n = 0

    def load_instance(self, input_file):
        """
        načíta graf s súborom.
        Formát:
        Prví riadok: počet vrcholů N
        Následujuce riadky: hrany u v
        """
        if not os.path.exists(input_file):
            print(f"Soubor {input_file} neexistuje.")
            sys.exit(1)

        with open(input_file, 'r') as f:
            lines = f.readlines()
            if not lines:
                return

            try:
                self.n = int(lines[0].strip())
            except (ValueError, IndexError):
                print("Prvý riadok musí obsahovat celé čislo(počet vrcholov)")
                sys.exit(1)

            self.nodes = list(range(self.n))
            self.edges = []
            for line in lines[1:]:
                parts = line.split()
                if len(parts) >= 2:
                    try:
                        u, v = int(parts[0]), int(parts[1])
                        self.edges.append((u, v))
                        self.edges.append((v, u))  # Predpokládáme neorientovaný graf
                    except ValueError:
                        continue
        self.edges = list(set(self.edges))


if __name__ == "__main__":
    parser = ArgumentParser(description="Hamiltonian Path via SAT Solver Reduction")
    parser.add_argument("-i", "--input", required=True, help="Vstupný súbor s grafom")
    args = parser.parse_args()

    hamiltonpath = HamiltonPathSAT()
    hamiltonpath.load_instance(args.input)
    print(f"Načitanych {hamiltonpath.n} vrcholov a {len(hamiltonpath.edges)} hran.")