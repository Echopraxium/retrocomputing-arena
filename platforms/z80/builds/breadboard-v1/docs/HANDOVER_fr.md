# HANDOVER — Ordinateur Z80 « from scratch » (au 03/12/2026)

> Document de reprise pour un projet Claude dédié. À joindre aux connaissances du projet, avec les fichiers listés en §9.
> Interlocuteur : **Michel**, en français. Il débute en électronique numérique mais il est développeur expérimenté (JS, Python, F#). Il vaut mieux avancer **une étape validée à la fois**, avec des listes de câblage broche par broche, une vérification hors tension, puis un test simple.

---

## 0. Règles de travail pour la suite
1. **Respecter la feuille de route validée.** Ne pas sauter d'étape (erreur commise le 28/11 : j'ai proposé le panneau MAX7219 avant que le compteur 74HC595 + 1 afficheur soit câblé).
2. **Vérifier avant de livrer** : assembler tout programme Z80 (`z80asm`), puis l'exécuter dans le mini-émulateur Python (§8) avec le modèle du matériel. Toute modification KiCad est contrôlée par la netliste exportée par `kicad-cli`.
3. **Pas de RAM pour l'instant** : aucun CALL, PUSH ni RET. Les astuces sont en §5.
4. Les binaires livrés font **32 768 octets**, complétés par des FF, et se gravent avec le XGecu T48 / Xgpro (« AT28C256 », binaire, offset 0, puce en haut du ZIF40).
5. **Sécurité et débogage** : toujours vérifier hors tension (continuité, pas de court-circuit +5 V/GND) et mesurer avec la sonde noire sur un GND sûr.

---

## 1. Matériel validé
- **Alimentation** : module MB102 sur USB, environ 5,2 V. Les rails de la breadboard sont coupés au milieu, avec des cavaliers rouge et bleu pour relier les deux moitiés.
- **Horloge** : NE555 astable (R1 = 1 kΩ, potentiomètre 10 kΩ, 104 sur la broche 5).
  - C = **10 µF** : ~7–150 Hz (valeur actuelle). **100 µF** : ~0,7–15 Hz (pas à pas). **100 nF** : ~0,7–15 kHz (nécessaire pour le test MAX7219).
  - Sortie 555 (broche 3) → 74HC14 (entrée 1, sortie 2) → **CLK du Z80 (broche 6)**, plus une LED bleue avec 1 kΩ. Les entrées inutilisées du 74HC14 sont à GND.
- **Z80** : Zilog **Z84C0008PEG** (CMOS statique, 8 MHz maximum, fonctionne à 0 Hz).
  - 11 → +5 V, 29 → GND, 104 de découplage.
  - Rappels de 10 kΩ au +5 V : 16 (/INT), 17 (/NMI), 24 (/WAIT), 25 (/BUSREQ).
  - 26 (/RESET) : 10 kΩ vers +5 V, plus un bouton vers GND (pattes en diagonale). Maintenir ≥ 3 cycles d'horloge.
  - LED témoins sur A0–A3 (broches 30–33), 1 kΩ, patte longue côté Z80.
  - /HALT (18) sert de témoin : 5 V = programme en cours, 0 V = HALT (signe que de mauvais octets sont lus).
  - Libres : A15 (5), /WR (22), /BUSACK (23), /M1 (27), /RFSH (28).
- **EEPROM AT28C256-15PU**, validée (programme exécuté, /HALT à 5 V, LED A0–A3 actives) :
  - Adresses EEPROM ← Z80 : A0 10←30, A1 9←31, A2 8←32, A3 7←33, A4 6←34, A5 5←35, A6 4←36, A7 3←37, A8 25←38, A9 24←39, A10 21←40, A11 23←1, A12 2←2, A13 26←3, A14 1←4.
  - Données EEPROM ↔ Z80 : D0 11↔14, D1 12↔15, D2 13↔12, D3 15↔8, D4 16↔7, D5 17↔9, D6 18↔10, D7 19↔13.
  - /CE (20) ← /MREQ (19) ; /OE (22) ← /RD (21) ; /WE (27) → +5 V ; 28 → +5 V ; 14 → GND ; 104.
- **Contenu actuel de l'EEPROM** : `compteur_hex_595.bin` (§4.1).

---

## 2. Étape EN COURS : port de sortie avec 74HC595 et un seul afficheur
**Statut au 28/11 : à câbler. À confirmer auprès de Michel en début de session : câblé ? testé ?**
Il reste environ 17 à 19 fils et 10 résistances. Rien à regraver : `compteur_hex_595.bin` est déjà en EEPROM.

**Principe** : `OUT (00h),A` = un front sur SRCLK (décale D0 dans le 595). `OUT (01h),A` = un front sur RCLK (verrouille l'octet).
Le 74AHC125 avec un rappel de 10 kΩ fait office de porte OU : Y = /IORQ seulement quand /OE = 0. Sinon la sortie reste à haut via le rappel, donc aucun faux front.

**74AHC125** (104 entre 14 et 7) :
1. Z80 20 (/IORQ) → 125 broche 2, et pont 2 → 5
2. Z80 30 (A0) → 125 broche 1
3. Z80 30 (A0) → 74HC14 broche 3. **Retirer d'abord le fil qui relie cette entrée à GND.**
4. 74HC14 broche 4 (/A0) → 125 broche 4
5. 125 broche 3 → 595 broche 11 (SRCLK), plus 10 kΩ vers +5 V
6. 125 broche 6 → 595 broche 12 (RCLK), plus 10 kΩ vers +5 V
7. 125 : 14 → +5 V ; 7 → GND ; 10 et 13 → +5 V ; 9 et 12 → GND

**74HC595** (104 entre 16 et 8) : SER 14 ← Z80 14 (D0) ; /OE 13 → GND ; /SRCLR 10 → +5 V ; 16 → +5 V ; 8 → GND. QH' (9) reste libre pour l'instant.

**Kingbright SA03-11EWA**, anode commune, à cheval sur la rainure centrale. Anode 14 → +5 V. Chaque sortie passe par 1 kΩ vers son segment :
QH(7)→A(1), QG(6)→B(13), QF(5)→C(10), QE(4)→D(8), QD(3)→E(7), QC(2)→F(2), QB(1)→G(11), QA(15)→DP(9).

**Résultat attendu** (avec le 10 µF) : 0 → F en boucle, environ 1,7 s par chiffre au plus rapide (266 cycles par chiffre).

---

## 3. Étape suivante : panneau MAX7219 (adresse sur 4 chiffres, donnée sur 2)
- **Plaque soudée** : 6 Kingbright (4 pour l'adresse, 2 pour la donnée), MAX7219CNG (broche 1 en bas à gauche), connecteur 5 broches GND, +5 V, DIN, CLK, LOAD.
  - Déjà câblé : GND (broches 4 et 9), +5 V (broche 19).
  - **Reste à faire** : ISET 33 kΩ entre 18 et 19 (~20 mA crête par segment), 10 µF + 100 nF près de la broche 19, et le bus.
- **Mode transposé** (anode commune) :
  - Anodes → sorties SEG : aff.1→14, 2→16, 3→20, 4→23, 5→21, 6→15.
  - Bus de segments → sorties DIG : A→2 (DIG0), B→11 (DIG1), C→6 (DIG2), D→7 (DIG3), E→3 (DIG4), F→10 (DIG5), G→5 (DIG6), DP→8 (DIG7).
  - Donc le registre k (de 1 à 8) correspond au segment k−1. Dans l'octet, le bit 6 commande l'afficheur 1, …, le bit 1 l'afficheur 6.
- **Raccordement sans puce supplémentaire** : chaîner le MAX7219 derrière le 595. Le MAX7219 décale ses données à chaque front de CLK, quel que soit l'état de LOAD.
  - 595 QH' (9) → DIN (1) ; 125 broche 3 → CLK (13) ; 125 broche 6 → LOAD (12).
  - Une écriture = 24 bits : 16 bits pour le MAX (bit de poids fort d'abord), puis 8 bits pour le 595 (bit de poids faible d'abord).
- **Programme prêt et vérifié en simulation** : `panneau_max7219.bin` / `.asm` (§4.2). Il impose de passer **C = 100 nF** sur le 555.
- **Séquence de validation** :
  1. Environ 2 s de « display test » : tout est allumé. Cela valide l'alimentation, ISET et les 3 fils.
  2. Puis le visualiseur mémoire `0000 31`, `0001 00`, `0002 00`, `0003 D9`…
- **Diagnostic** :
  - Rien ne s'allume pendant le test : alimentation, ISET ou fils DIN/CLK/LOAD.
  - Un même segment est faux partout : une ligne DIG est en cause.
  - Un afficheur entier reste éteint : sa ligne SEG (anode) est en cause.
- Le panneau affiche ce que le logiciel lui envoie, **pas le bus en direct**. Un vrai moniteur de bus demanderait un microcontrôleur externe.
- Alternative possible : 5 afficheurs à cathode commune SM420361K (mode normal, pas de transposition).

---

## 4. Logiciels Z80
### 4.1 `compteur_hex_595.bin` (dans l'EEPROM)
```
0000: 21 20 00  LD HL,0020h
0003: 0E 10     LD C,16
0005: 7E        LD A,(HL)
0006: 06 08     LD B,8
0008: D3 00     OUT (00h),A   ; décale 1 bit (D0) dans le 595
000A: 0F        RRCA
000B: 10 FB     DJNZ 0008h
000D: D3 01     OUT (01h),A   ; verrouille l'octet
000F: 23        INC HL
0010: 0D        DEC C
0011: 20 F2     JR NZ,0005h
0013: C3 00 00  JP 0000h
0020: C0 F9 A4 B0 99 92 82 F8 80 90 88 83 C6 A1 86 8E   ; 0..F, anode commune (0 = allumé)
```
Ordre des bits : le bit 0 est envoyé en premier et finit sur QH, qui commande le segment A. Codage : bit0 = a … bit6 = g, bit7 = dp, actif bas.

### 4.2 `panneau_max7219.bin` / `.asm` (prêt, pas encore gravé)
- Écrit en syntaxe z80asm. Démarre par le display test, puis l'initialisation `0F 00, 0C 01, 0B 07, 09 00, 0A 08`, puis le visualiseur mémoire.
- Organisation : routine SEND à 00A7h, table d'initialisation à 00C6h, motifs 7 segments **actifs hauts** à **0100h** (alignés sur une page).
- Environ 15 000 cycles par adresse, soit à peu près 1 s à 15 kHz.

---

## 5. Astuces de programmation sans RAM (validées)
- **« Appel » sans pile** : `LD IY,retour` / `JP routine`, et la routine se termine par `JP (IY)`.
- **SP comme compteur 16 bits libre** : `LD SP,nn`, `INC SP`, lecture par `LD HL,0` / `ADD HL,SP`.
- **Jeu de registres alternatif (EXX)** comme espace de travail : A n'est pas échangé, il sert de passerelle entre les deux jeux.
- **Table alignée sur une page** (H' fixe, L' = index) : `EXX / LD L,A / LD A,(HL) / EXX`.
- Bit de poids fort d'abord : `RLCA` puis `OUT (00h),A`. Bit de poids faible d'abord : `OUT (00h),A` puis `RRCA`. Dans les deux cas, A retrouve sa valeur après 8 tours.

---

## 6. Schéma KiCad (livré le 29/11)
- `z80_breadboard.zip` : projet **KiCad 7** (`z80_breadboard.kicad_pro`), schéma A3 et PDF.
- Contenu : alimentation, 555 et 74HC14, reset et rappels, Z80, EEPROM, LED A0–A3, port de sortie de la section 3, portes inutilisées, découplage.
- Les liaisons passent par des **étiquettes de réseau**, pas par des fils tracés.
- Symbole maison **SA03-11EWA** dans `z80.kicad_sym` (avec `sym-lib-table`). Le 74AHC125 utilise le symbole 74LS125 (brochage identique).
- Empreintes DIP et traversantes assignées, sauf pour l'afficheur.
- **`gen.py`** régénère le schéma depuis une table de connexions : `part(ref, lib_id, x, y, {broche: réseau}, …)`. Conventions :
  - `'NC'` : drapeau de non-connexion.
  - `'=net'` : liaison directe, dessinée avec `wire()`.
  - `(net, longueur)` : longueur du fil de sortie.
- Vérifié : la netliste `kicad-cli` correspond à la table, soit 203 broches, 63 réseaux, 0 erreur. À étendre pour la RAM, puis le panneau MAX7219 (feuille séparée possible).

---

## 7. Feuille de route
1. ⏳ Compteur 0→F (§2).
2. ⏳ Panneau MAX7219 (§3).
3. **RAM HM62256** (32 Ko) en 8000h–FFFFh, décodage par A15. Débloque la pile, CALL/RET et les variables.
4. Décodage d'E/S propre avec **74HC138, 74HC574, 74HC32** (à commander).
5. **Moniteur en ROM**, façon MPF-1/KIM-1 : panneau plus clavier hexadécimal.
6. **Console série** : ACIA 68B50 ou Z80 SIO, plus un adaptateur USB-série 5 V TTL. Permet de charger des programmes en Intel HEX sans regraver l'EEPROM.
7. **Stockage puis amorçage façon BIOS/CP/M** (idée de Michel, jugée pertinente) :
   - La ROM contient un **moniteur et un chargeur d'amorçage**. Sous CP/M, le « BIOS » est la couche d'abstraction matérielle chargée en RAM.
   - Prérequis : **RAM à 0000h** pour CP/M 2.2, donc une ROM désactivable par un bit de port (74HC574/74HC32), et **64 Ko de RAM** (2 × 62256 ou une 628128).
   - Stockage : **CompactFlash en mode IDE 8 bits** (5 V, la plus simple, comme le RC2014), ou **carte SD en SPI** piloté par logiciel (3,3 V : le 74AHC125 alimenté en 3,3 V sert d'adaptateur de niveaux).
   - Séquence : lire le secteur 0, le charger en RAM et lui passer la main, puis charger l'OS et désactiver la ROM.
8. Plus tard : ESP32 avec écran TFT ST7789, idée « Transputer » multi-Z80, figer sur plaque à souder ou PCB (approche modulaire avec bus de type RC2014).

---

## 8. Outils (environnement Claude)
- **Assembleur** : `sudo apt-get install z80asm`, puis `z80asm -i prog.asm -o raw.bin -Llabels.txt`.
  - z80asm **ne comble pas** les trous laissés par `org` : utiliser `ds ADRESSE-$,0FFh`.
  - Compléter ensuite à 32 768 octets avec FF, en Python.
- **Mini-émulateur** `sim.py` (maison, sous-ensemble d'instructions) : il modélise la chaîne D0 → 595 → QH' → MAX7219 (CLK et SRCLK sur le même front, le MAX voit l'ancien QH') et reconstitue les chiffres du panneau transposé. **Ajouter les opcodes manquants au besoin.**
  - Usage : `python3 -I sim.py prog.bin 200000`
  - L'installation du paquet pip `z80` a été refusée dans l'environnement : rester sur l'émulateur maison.
- **KiCad** : `sudo apt-get install kicad kicad-symbols` (version 7.0.11).
  - `kicad-cli sch export netlist --format kicadxml` et `kicad-cli sch export pdf` fonctionnent.
  - **Pas d'ERC en ligne de commande** en v7.
  - PDF vers PNG avec `pdftoppm` pour vérifier la lisibilité.
  - À savoir : les champs d'un symbole pivoté pivotent avec lui (mettre l'angle 90 pour qu'ils restent lisibles).

---

## 9. Fichiers à joindre au projet
| Fichier | Rôle |
|---|---|
| `recap_projet_z80.md` | Récapitulatif du 27/11 (source de vérité du matériel) |
| `compteur_hex_595.bin` | Programme actuellement en EEPROM |
| `panneau_max7219.asm` / `.bin` | Test du panneau MAX7219 |
| `z80_breadboard.zip` (+ `.pdf`) | Projet KiCad avec `gen.py` et `symq.py` |
| `sim.py` | Mini-émulateur Z80 et modèle 595/MAX7219 |
| `HANDOVER_ordinateur_z80.md` | Ce document |

---

## 10. Autres composants disponibles
- 74HC595 (×2), 74AHC125, 74HC14 (porte libre), Kingbright SA03-11EWA, MAX7219CNG, SM420361K (×5, cathode commune).
- HM62256 (RAM 32 Ko), MCM6064P (RAM 8 Ko).
- KM28C64A-25 : EEPROM 8 Ko du Micro-KIM. **Sauvegarder son contenu avant toute réutilisation.**
- 6532 RIOT, PIC16F630 (programmable par le T48), 74HC164, 74HC165, 74HC4016, ULN2803A, PCF8574P.
- Prévus : oscilloscope FNIRSI DSO-510 (10 MHz), analyseur logique USB 8 voies (~10 €, conseillé).

---

## 11. Leçons apprises
- Vérifier hors tension avant d'alimenter. Sonde noire toujours sur un GND sûr.
- Rails coupés au milieu. Bouton 4 pattes : utiliser les pattes en diagonale.
- Repère Z80 : la broche n fait face à la broche 41 − n.
- Un composant décalé d'un trou suffit à tout fausser (LED décalée, résistance hors rangée, afficheur qui ne chevauche pas la rainure et voit ses broches court-circuitées).
- Sans sa broche VCC, un circuit s'alimente « par la bande » via ses diodes de protection, et fonctionne mal.
- Si le condensateur de temporisation est débranché, le 555 oscille très vite et les LED paraissent fixes.
- Une LED montée à l'envers, c'est fréquent : la patte longue va côté signal.
