import sys
import os
from argparse import ArgumentParser
import subprocess


class HamiltonPathSAT:
    def __init__(self):
        self.nodes = []
        self.edges = []
        self.n = 0
        self.cnf = []
        self.nr_vars = 0;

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

        def var_to_id(self, node, pos):
            """Mapuje (vrchol, pozice) na unikátní ID proměnné pro DIMACS (od 1)."""
            return node * self.n + pos + 1

        def id_to_var(self, var_id):
            """spätne mapuje ID premennej na (vrchol, pozice)."""
            var_id -= 1
            return (var_id // self.n, var_id % self.n)

        def encode(self):
            self.cnf = []
            self.nr_vars = self.n * self.n

            # 1. Každý vrchol je na aspoň jedné pozici
            for v in range(self.n):
                self.cnf.append([self.var_to_id(v, i) for i in range(self.n)] + [0])

            # 2. Každý vrchol je na nejvýše jedné pozici
            for v in range(self.n):
                for i in range(self.n):
                    for j in range(i + 1, self.n):
                        self.cnf.append([-self.var_to_id(v, i), -self.var_to_id(v, j), 0])
            # 3. Na každej pozicii je aspoň jeden vrchol
            for i in range(self.n):
                self.cnf.append([self.var_to_id(v, i) for v in range(self.n)] + [0])

            # 4. Na každé pozicii je nejviac jeden vrchol
            for i in range(self.n):
                for u in range(self.n):
                    for v in range(u + 1, self.n):
                        self.cnf.append([-self.var_to_id(u, i), -self.var_to_id(v, i), 0])

            # 5. Následníci v cestě musí být spojeni hranou

            adj = [[False for _ in range(self.n)] for _ in range(self.n)]
            for u, v in self.edges:
                if u < self.n and v < self.n:
                    adj[u][v] = True

            for i in range(self.n - 1):
                for u in range(self.n):
                    for v in range(self.n):
                        if u == v: continue
                        if not adj[u][v]:
                            self.cnf.append([-self.var_to_id(u, i), -self.var_to_id(v, i + 1), 0])
    def solve(self, solver_path, cnf_path, verbosity):
        # Uložení do DIMACS
        with open(cnf_path, 'w') as f:
            f.write(f"p cnf {self.nr_vars} {len(self.cnf)}\n")
            for clause in self.cnf:
                f.write(" ".join(map(str, clause)) + "\n")

        # Volání solveru
        try:
            cmd = [solver_path, "-model", f"-verb={verbosity}", cnf_path]
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result
        except FileNotFoundError:
            print(f"Solver nebyl nalezen na cestě: {solver_path}")
            return None

    def decode_and_print(self, result):
        if result is None:
            return

        output = result.stdout
        # Glucose obvykle vrací SATISFIABLE/UNSATISFIABLE na stdout
        if "UNSATISFIABLE" in output or result.returncode == 20:
            print("Hamiltonovská cesta neexistuje (UNSAT).")
        elif "SATISFIABLE" in output or result.returncode == 10:
            print("Hamiltonovská cesta byla nalezena (SAT):")
            model = []
            for line in output.splitlines():
                if line.startswith('v'):
                    parts = line.split()
                    for p in parts[1:]:
                        val = int(p)
                        if val == 0: break
                        model.append(val)

            if not model:
                # Zkusíme najít model bez prefixu 'v', pokud by solver vypadal jinak
                pass

            # Dekódování cesty
            path = [None] * self.n
            for lit in model:
                if lit > 0:
                    node, pos = self.id_to_var(lit)
                    if pos < self.n:
                        path[pos] = node

            if None in path:
                print("Chyba pri dekódování cesty.")
            else:
                print(" -> ".join(map(str, path)))
        else:
            print("Solver skončil s neznámym výsledkom.")
            # Zkusíme skontrolovat stderr pro chyby
            if result.stderr:
                print(f"Chyba solveru: {result.stderr}")

if __name__ == "__main__":
    parser = ArgumentParser(description="Hamiltonian Path via SAT Solver Reduction")
    parser.add_argument("-i", "--input", required=True, help="Vstupný súbor s grafom")
    parser.add_argument("-o", "--output", default="formula.cnf", help="Soubor pro CNF formuli")
    parser.add_argument("-s", "--solver", default="glucose", help="Cesta k SAT solveru Glucose")
    parser.add_argument("-v", "--verb", type=int, default=1, choices=[0, 1], help="Upovídanost solveru")
    parser.add_argument("-p", "--print-cnf", action="store_true", help="Vypíše CNF na standardní výstup")

    args = parser.parse_args()

    hamiltonpath = HamiltonPathSAT()
    hamiltonpath.load_instance(args.input)
    hamiltonpath.encode()
    if args.print_cnf:
        print(f"p cnf {hamiltonpath.nr_vars} {len(hamiltonpath.cnf)}")
        for clause in hamiltonpath.cnf:
            print(" ".join(map(str, clause)))

    res = hamiltonpath.solve(args.solver, args.output, args.verb)
    if res:
        if args.verb > 0:
            print("--- Štatistiky solveru ---")
            for line in res.stdout.splitlines():
                if line.startswith('c'):
                    print(line)
            print("--------------------------")
        hamiltonpath.decode_and_print(res)