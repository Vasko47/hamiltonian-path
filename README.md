# Hamiltonovská cesta pomocou SAT solvera

Tento projekt implementuje riešenie problému nájdenia hamiltonovskej cesty v grafe pomocou redukcie na problém splniteľnosti booleovských formúl (SAT). Skript zakóduje graf a podmienky existencie cesty do formátu DIMACS CNF, ktorý následne rieši pomocou SAT solvera Glucose 4.2.

## Matematický popis problému

Hamiltonovská cesta v neorientovanom grafe $G = (V, E)$ je cesta, ktorá navštívi každý vrchol z $V$ práve raz.

### Parametre
- $V$: množina vrcholov, $|V| = n$.
- $E$: množina hrán.

### Rozhodovacie premenné
- $x_{v,i}$: booleovská premenná, ktorá je pravdivá, ak je vrchol $v \in V$ na pozícii $i \in \{0, \dots, n-1\}$ v hamiltonovskej ceste. Spolu $n^2$ premenných.

### Obmedzenia  v CNF
1. **Každý vrchol sa v ceste objaví aspoň raz:**
   $\forall v \in V: \bigvee_{i=0}^{n-1} x_{v,i}$
2. **Každý vrchol sa v ceste objaví najviac raz:**
   $\forall v \in V, \forall i, j \in \{0, \dots, n-1\}, i < j: \neg x_{v,i} \vee \neg x_{v,j}$
3. **Na každej pozícii v ceste je aspoň jeden vrchol:**
   $\forall i \in \{0, \dots, n-1\}: \bigvee_{v \in V} x_{v,i}$
4. **Na každej pozícii v ceste je najviac jeden vrchol:**
   $\forall i \in \{0, \dots, n-1\}, \forall u, v \in V, u < v: \neg x_{u,i} \vee \neg x_{v,i}$
5. **Nasledujúce vrcholy v ceste musia byť spojené hranou:**
   Ak $(u, v) \notin E$, potom $u$ a $v$ nemôžu v ceste susediť:
   $\forall i \in \{0, \dots, n-2\}, \forall (u, v) \notin E: \neg x_{u,i} \vee \neg x_{v,i+1}$

## Používateľská dokumentácia

### Formát vstupu
Skript prijíma textový súbor, kde:
- Na prvom riadku je celé číslo $n$ (počet vrcholov, vrcholy sú indexované od $0$ do $n-1$).
- Na každom ďalšom riadku je dvojica čísel $u$ $v$ oddelená medzerou, ktorá predstavuje hranu medzi vrcholmi $u$ a $v$.

Príklad:
```
3
0 1
1 2
```
### Spustenie skriptu
Na beh je potrebný **Python 3** a binárny súbor SAT solvera **Glucose 4.2**.

```bash
python hamilton_path.py -i <input_file> -s <path_to_glucose> 
```
 očakáva sa že používateľ bude mať glucose 4.2 nainštalovaný. Ak tak tomu nie je potom Glucose je na [audemard/glucose: The glucose SAT solver](https://github.com/audemard/glucose/)

**Parametre:**
- `-i`, `--input`: Cesta ku vstupnému súboru (povinné).
- `-s`, `--solver`: Cesta k binárke Glucose (predvolené: `glucose/simp/glucose_static`).
- `-o`, `--output`: Cesta na uloženie vygenerovanej CNF formuly (predvolené: `formula.cnf`).
- `-v`, `--verb`: Podrobnosť výpisu (0 alebo 1). Pri 1 vypíše aj štatistiky solvera.
- `-p`, `--print-cnf`: Vypíše CNF formulu na štandardný výstup.

### Formát výstupu
Skript vypíše, či bola cesta nájdená (SAT), alebo nie (UNSAT). Ak je výsledok SAT, vypíše cestu ako postupnosť vrcholov oddelených šípkou.

## Popis priložených inštancií
- `instances/small_sat.in`: Jednoduchá cesta s 3 vrcholmi. Splniteľná.
- `instances/small_unsat.in`: Hviezda so stredom 0 a 3 listami. Má 4 vrcholy, ale maximálna dĺžka cesty je 3 (nie je možné navštíviť všetky listy bez návratu). Nesplniteľná.
- `instances/grid_5x5.in`: Mriežka 5x5. Splniteľná.
- `instances/random_n22.in`: Náhodný graf s 22 vrcholmi. Slúži na experimenty s výpočtovou náročnosťou.

## Experimenty
Experimenty boli zamerané na škálovateľnosť riešenia v závislosti od počtu vrcholov $n$.

| Inštancia  | Počet vrcholov | Počet premenných | Čas (s) | Výsledok  |
| ---------- | -------------- | ---------------- | ------- | --------- |
| small_sat  | 3              | 9                | <0.01   | SAT       |
| grid_5x5   | 25             | 625              | ~0.1    | SAT       |
| random_n22 | 22             | 484              | ~12.5*  | SAT/UNSAT |

*\*Čas na inštancii random_n22 sa môže líšiť v závislosti od hustoty hrán. Pri riedkych grafoch blízko prahu hamiltonovskosti trvá výpočet najdlhšie.*

Pri testovaní na väčších grafoch ($n > 30$) začína počet klauzúl rásť s $O(n^3)$, čo zvyšuje nároky na pamäť a čas solvera. Najnáročnejšie sú inštancie, ktoré sú „tesne“ nesplniteľné.