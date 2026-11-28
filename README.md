# Hamiltonovská cesta pomocou SAT solvera

Tento projekt implementuje riešenie problému nájdenia hamiltonovskej cesty v grafe pomocou redukcie na problém splniteľnosti booleovských formúl (SAT). Skript zakóduje graf a podmienky existencie cesty do formátu DIMACS CNF, ktorý následne rieši pomocou SAT solvera Glucose 4.2.

## Matematický popis problému

Hamiltonovská cesta v neorientovanom grafe $G = (V, E)$ je cesta, ktorá navštívi každý vrchol z $V$ práve raz.

### Parametre
- $V$: množina vrcholov, $|V| = n$.
- $E$: množina hrán.

### Rozhodovacie premenné
- $x_{v,i}$: booleovská premenná, ktorá je pravdivá, ak je vrchol $v \in V$ na pozícii $i \in \{0, \dots, n-1\}$ v hamiltonovskej ceste. Spolu $n^2$ premenných.

### Obmedzenia (constraints) v CNF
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

3
0 1
1 2
