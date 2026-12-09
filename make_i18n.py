# Generates i18n_fr.json and i18n_en.json (translations keyed by Formbot heading,
# with a hash of the English text so a later Formbot change is detected).
import json, re, hashlib, sys
md = open(sys.argv[1], encoding='utf-8').read()
outdir = sys.argv[2]
DIAG = 'https://drive.google.com/file/d/1w0YmK1xQabI2Orq0_y4zPkoxEhtofWub/view?usp=sharing'
INSTR = 'https://drive.google.com/file/d/1T1pCWad97N0SlEQknry2k6rlXmg9pacp/view?usp=sharing'

def digest(s): return hashlib.sha1(' '.join(s.split()).encode()).hexdigest()[:10]

bodies, intro, cur = {}, [], None
for ln in md.split('\n'):
    if ln.startswith('### '): cur = ln[4:].strip(); bodies[cur] = []
    elif ln.startswith('#### '): bodies['__final__'] = [ln[5:].strip()]; cur = None
    elif ln.startswith('## '): cur = None if bodies else cur
    elif cur: bodies[cur].append(ln)
    elif not bodies: intro.append(ln)
bodies = {k: '\n'.join(v).strip() for k, v in bodies.items()}
bodies['__intro__'] = '\n'.join(l for l in intro if not l.startswith('#')).strip()

FR = {
'__intro__': f"""Ces notes concernent le kit **Voron Trident R2 Ultra**. Par rapport à la Trident d'origine, ce kit utilise :
- un capteur Cartographer au lieu de la sonde inductive (c'est ton endstop Z et il fait le maillage du plateau) ;
- une tête CAN (BTT EBB SB2209 avec la carte SB0000) et un ombilical avec bras articulé métallique au lieu des chaînes X/Y ;
- une Manta M8P V2.0 avec CB1 au lieu d'une Spider et d'un Raspberry Pi ;
- des bandes LED RGB, une caméra USB grand angle et un filtre Nevermore ;
- un écran tactile HDMI 5" au lieu du mini LCD 12864.

Pars du [manuel Voron Trident d'origine](https://github.com/VoronDesign/Voron-Trident/tree/main/Manual). Tous les numéros de page renvoient au manuel Trident version 2026-06-24 (date en couverture), la même que ce manuel interactif.

Le manuel Trident décrit une Trident 250 : certaines cotes semblent fausses sur une 300 ou une 350.

Garde sous la main le [schéma de câblage R2 Ultra]({DIAG}) et la [notice R2 Ultra]({INSTR}).""",
'P. 60-63 Trident manual:': "Monte le boîtier pour microswitch (p. 60-61) : ton endstop Y se place sous le support du moteur A. Saute la butée pour carte endstop XY (p. 62) et utilise la M5x16 BHCS de la p. 63, pas la variante « sensorless homing ».",
'P. 72-75 Trident manual:': "Le manuel ne visse qu'un trou sur deux. Si ton rail a un nombre pair de trous (selon la taille de ta machine), pars des extrémités vers le centre et visse les deux trous du centre, comme l'explique la p. 71.\n\nPetit rappel : les chariots glissent très facilement… y compris hors du rail. Un chariot tombé est probablement fichu. Remets TOUJOURS les petites butées en caoutchouc noir sur le rail (dans les trous sans vis) tant que l'imprimante ne tourne pas !",
'P. 121 & 139 Trident manual:': "Saute le pont de chaîne XY : tu utilises un ombilical, sans chaîne en X et Y. À la p. 139, fixe le joint XY avec des M5x10 BHCS, comme le dit le manuel pour les montages à ombilical.",
'P. 126 Trident manual:': "Utilise la pièce couleur simple. Ton endstop X est sur la tête et ton endstop Y sous le support du moteur A : la version pour carte endstop XY est inutile.",
'P. 135 Trident manual:': "Ici aussi, un trou sur deux. Avec un nombre pair de trous, pars des extrémités vers le centre et visse les deux trous du centre (p. 71).\n\nPetit rappel (encore) : remets TOUJOURS les butées en caoutchouc noir sur le rail (dans les trous sans vis) tant que l'imprimante ne tourne pas ! Un chariot tombé est probablement fichu.",
'P. 146-147 & 155-157 Trident manual:': "Ces pages montent le chariot X d'origine. Ce kit utilise le Cartographer au lieu de la sonde inductive. Monte le chariot X avec le support Cartographer comme dans la [doc Cartographer](https://docs.cartographer3d.com/cartographer-probe/installation-and-setup/probe-installation/stealthburner-cw2-mount/), et pince les courroies A et B dedans aux mêmes endroits que sur le chariot d'origine (p. 147 et p. 155-157). Vérifie que les deux courroies ont exactement la même longueur et le même nombre de dents !",
'P. 162-163 Trident manual:': "À sauter : pas de sonde inductive, le Cartographer la remplace.",
'P. 170-171 & 185 Trident manual:': "À sauter : pas de cet endstop Z, c'est le Cartographer qui sert d'endstop Z.",
'P. 188-189 Trident manual:': "Passe au [manuel Stealthburner](https://github.com/VoronDesign/Voron-Stealthburner/tree/main/Manual) (ou au manuel interactif Stealthburner). La tête terminée se monte sur le chariot X plus tard.",
'P. 13 Stealthburner manual:': "Tu utilises une carte de tête : pose ces deux inserts.",
'P. 14 Stealthburner manual:': "À sauter.",
'P. 30 Stealthburner manual:': "Suis [cette vidéo](https://www.youtube.com/watch?v=ly22qmB3NxE&t=1s) pour régler l'engrènement du CW2.\n\nEt [cette vidéo](https://www.youtube.com/watch?v=L1gxBCiE0pk) pour régler l'anti-écrasement (Anti-Squish).",
'P. 31 Stealthburner manual:': "À sauter pour l'instant : l'ancrage version Formbot se pose plus tard.",
'P. 34 Stealthburner manual:': "Ne visse pas encore le cache-câbles avec la M3x6 BHCS : il faudra y accéder plus tard.",
'P. 36-43 Stealthburner manual:': "Toutes les hotends se montent à peu près pareil ; ton support de hotend et ta hotend auront un autre aspect. Avec la hotend TZ V6 2.0, utilise les pièces de tête V6.",
'P. 46-51 Stealthburner manual:': "Fais très attention aux fils : on les arrache facilement de la carte LED, et cette LED et les suivantes ne marchent plus.",
'P. 53 Stealthburner manual:': "Vérifie le sens du ventilateur (flèches sur le boîtier). L'autocollant est au dos, côté hotend. Le ventilateur doit souffler vers la hotend, pas aspirer : sinon il détruit le ventilateur et tout le support de hotend par remontée de chaleur (heat creep).",
'P. 56 Stealthburner manual:': "Ne visse pas le ventilateur 5015 dans la façade : la carte ventilateur SB0000 s'y installera plus tard.",
'P. 58 Stealthburner manual:': "Les pièces de la Stealthburner sont presque terminées. Il reste à installer la carte CAN et à faire un premier câblage : passe au [manuel SB2209 RP2040](https://github.com/bigtreetech/EBB/tree/master/EBB%20SB2209%20CAN%20%28RP2040%29/Build%20Guide).",
'P. 02 SB2209 manual:': "Visse maintenant le ventilateur 5015 avec la carte SB0000 :)",
'P. 03/04 SB2209 manual:': "Choisis Vin (24 V) pour tous les ventilateurs. GND sur GND et 24 V sur 24 V ! Sinon, fumée magique garantie.",
'P. 05 SB2209 manual:': "À sauter.",
'P. 06 SB2209 manual:': "GND sur GND, signal sur signal et 24 V sur 24 V ! Sinon, fumée magique garantie.",
'P. 13 SB2209 manual:': "Règle les interrupteurs : 1 sur ON, 2 sur ON, 3 sur OFF, 4 sur ON.",
'P. 15 SB2209 manual:': "À sauter.",
'P. 16 SB2209 manual:': "Utilise l'endstop étiqueté « To CAN_Endstop », celui au fil court : c'est ton endstop X.",
'P. 18 SB2209 manual:': "À sauter.",
'P. 19 SB2209 manual:': "À sauter : la Stealthburner sera assemblée plus tard.",
'P. 24 SB2209 manual:': "Dénude un peu plus la gaine pour avoir assez de longueur de fil jusqu'à l'alimentation et jusqu'au port CAN. Le flash de la carte de tête se fait plus tard.\n\nMets la gaine serrée autour du câble.\n\nMonte maintenant la tête terminée sur le chariot X.",
'Cartographer:': f"Branche le câble du Cartographer sur la carte SB0000 comme sur le [schéma de câblage R2 Ultra]({DIAG}). La version CAN du Cartographer fonctionne en **5 V** : en 24 V il est détruit sans réparation possible, vérifie deux fois les broches !\n\nLe dessous du Cartographer doit être 2,6 à 3 mm au-dessus de la pointe de la buse, sans métal juste au-dessus de la bobine (voir la [doc Cartographer](https://docs.cartographer3d.com/cartographer-probe/installation-and-setup/probe-installation/)).\n\nUtilise le brosse-buse en silicone fourni avec le Cartographer, monté sur le portique avec le [Nozzle Clean Mod](https://www.printables.com/model/882364-new-version-adjustable-gantry-mounted-nozzle-seal). En mode « touch », le Cartographer touche le plateau avec la buse : elle doit être propre.\n\nTête et Cartographer sont terminés et montés. Reprends à la p. 190 du manuel Trident.",
'P. 205-209 Trident manual:': "Tourne les rails DIN de 90° par rapport à la disposition d'origine. Le schéma de câblage le dit aussi : les rails DIN doivent être parallèles aux extrusions du plateau, sinon les fils risquent d'être trop courts.",
'P. 214-216 Trident manual:': "À sauter : pas de Raspberry Pi ni d'alimentation 5 V. Monte à la place le CB1 / CM4 sur la Manta.",
'P. 224 Trident manual:': "Tu utilises à la place le répartiteur d'alimentation 3-en-6 (3in6).",
'P. 228 Trident manual:': "Petit rappel : pas d'alimentation 5 V.",
'P. 229 Trident manual:': "Petit rappel : pas de Raspberry Pi.",
'P. 231 Trident manual:': "À sauter : le Cartographer est ton endstop Z, l'endstop X est branché sur la SB2209 (p. 16 du manuel SB2209) et l'endstop Y est sous le support du moteur A (p. 60-61).",
'P. 234-236 Trident manual:': "À sauter ; configure plutôt ta Manta ainsi :\n\n[Cavaliers / pilotes M8P_v2](https://github.com/FORMBOT/Voron-Trident/blob/main/Diagrams/M8P_config.pdf)\n\nPose un cavalier sur toutes les broches marquées en jaune, puis, une fois les cavaliers en place, mets les TMC2209 avec leur radiateur sur tous les emplacements entourés en bleu.",
'P. 238 Trident manual:': "Vérifie le sélecteur 115 V / 230 V de l'alimentation 24 V et règle-le sur la tension de ton secteur (photo dans le schéma de câblage).",
'P. 240-242 & 247 Trident manual:': f"Le secteur passe par le répartiteur 3-en-6 au lieu des Wago : suis le [schéma de câblage R2 Ultra]({DIAG}). Oublie les câbles vers l'alimentation 5 V.",
'P. 243 Trident manual:': "Les câbles de l'endstop Z sont inutiles.",
'P. 244-245 Trident manual:': "Le Nevermore se place sous le plateau et son câble passe aussi par la chaîne Z. Pour l'installer maintenant, voir la note Nevermore.",
'P. 246 Trident manual:': "Sois sûr à **100 %** que les câbles du SSR sont bien branchés, **sinon ton imprimante n'est _pas_ sûre à mettre sous tension**.",
'P. 248 Trident manual:': "À sauter : pas de Raspberry Pi standard.",
'P. 249-252 Trident manual:': f"Ces étapes sont pour une Fysetc Spider et un Raspberry Pi. Suis plutôt le [schéma de câblage R2 Ultra]({DIAG}).\n\nPour l'instant, branche le SSR, le 24 V de l'alimentation 24 V et la thermistance du plateau. Le câble d'endstop Z est inutile.\n\nBranche le moteur B (moteur gauche) sur X Motor.",
'P. 253-263 Trident manual:': f"À sauter : tu utilises un ombilical avec bras articulé métallique en X et Y. Photos p. 7-13 de la [notice R2 Ultra]({INSTR}) :\n\nEnfile le support rouge et le presse-étoupe PG7 sur le câble CAN, en laissant 14 cm de câble entre le connecteur et le support. Passe la gaine annelée sur le câble, attache le bras articulé dessus (13 cm, comme sur la notice) et serre bras et câble ensemble avec des colliers.\n\nFixe le support rouge sur l'extrudeur avec des M3x20 et M3x8 SHCS ([support d'ombilical CAN](https://www.printables.com/model/464735-pg7-cnlinko-lp-12-mount-for-sb2209-sb2240)) et branche le câble sur la carte CAN.\n\nFixe la charnière sur l'extrusion du haut avec une M5x10 FHCS et un écrou en T M5, puis le bras sur la charnière.\n\nPasse le câble par le trou du coin arrière droit vers le compartiment électronique, avec le câble du moteur A et celui de l'endstop Y. Pose les clips sur l'extrusion, gaine les câbles et attache-les à l'extrusion avec des colliers. Fixe la pièce de finition en bas avec une M3x8 SHCS et un écrou en T M3.\n\nBranche le câble CAN sur le port CAN de la M8P (repéré sur le schéma) et les deux fils d'alimentation sur l'alimentation 24 V : rouge sur « + », noir sur « - ». Si les fils te semblent trop courts, tu n'as pas fait [cette étape](https://github.com/FORMBOT/Voron-Trident/tree/main/Build%20Notes#p-24-sb2209-manual) (dénuder davantage, SB2209 p. 24).",
'P. 264 Trident manual:': "L'endstop X est déjà branché sur la SB2209 ; branche l'endstop Y comme sur le schéma de câblage.",
'P. 265 & 267 Trident manual:': "À sauter : moteur d'extrudeur, hotend, ventilateurs et capteur sont tous branchés sur la carte de tête, pas sur la M8P.",
'P. 266 Trident manual:': "Branche le moteur A (moteur droit) sur Y Motor. Les ventilateurs de cette page sont sur la carte de tête.",
'P. 268 Trident manual:': "Branche les trois moteurs Z sur Z0, Z1 et Z2 comme sur le schéma de câblage.",
'P. 271 & 273-275 & 278 Trident manual:': "Saute les étapes de l'écran LCD (à la p. 278, seulement la partie LCD) et monte à la place l'écran tactile avec le [support BTT HDMI5 V1.2](https://www.printables.com/model/926845-btt-hdmi5-v12-display-mount-voron). Branche-le sur la M8P avec les câbles HDMI et USB, comme sur le schéma de câblage.",
'P. 286 & 288 Trident manual:': f"Câble les deux ventilateurs du compartiment électronique d'après le [schéma de câblage R2 Ultra]({DIAG}). Le Nevermore va sur le port ventilateur juste à côté (voir plus bas). Les câbles LCD de la p. 288 sont inutiles.",
'P. 289-290 Trident manual:': "Ne ferme pas encore le compartiment électronique : il faudra y accéder pour flasher les cartes (et pour les LED RGB, la caméra et le Nevermore).",
'RGB LED strips:': f"Les bandes vont sur les extrusions du haut gauche et droite. Photos p. 5-7 de la [notice R2 Ultra]({INSTR}).\n\nRemonte le câble RGB par le coin arrière droit. Fais passer un bout le long de l'arrière vers l'extrusion du haut gauche, l'autre vers l'extrusion du haut droite.\n\nFixe les bandes sur les extrusions du haut avec les colonnes isolantes en bakélite, des écrous en T M3 et des M3x12 SHCS.\n\nBranche le câble sur le port « RGB Strips » de la M8P, comme sur le [schéma de câblage R2 Ultra]({DIAG}). GND sur GND et signal sur signal ! Sinon, fumée magique garantie.\n\nFais-le avant de poser les panneaux (p. 291 et suivantes) : le passage du câble est bien plus simple maintenant.",
'USB camera:': f"La caméra se place sur l'extrusion avant du haut. Photos p. 1-5 de la [notice R2 Ultra]({INSTR}).\n\nMets deux écrous M5 à bille dans l'extrusion avant du haut.\n\nPasse le câble USB par le petit trou du coin avant, depuis le bas, loge-le dans la rainure de l'extrusion verticale et couvre-le avec la bande de finition.\n\nFixe la pièce noire sur l'extrusion avant du haut avec des M5x10 BHCS et branche le câble USB sur la caméra.\n\nVisse la caméra sur la pièce rouge avec des vis autotaraudeuses M2x10, puis emboîte la pièce rouge dans la noire à la main. Couvre le reste du câble avec la bande de finition.\n\nBranche l'autre bout sur un port USB de la M8P (voir schéma). La caméra se configure plus tard dans l'interface web, après le flash.",
'Nevermore air filter:': f"Le Nevermore se place sous le plateau. Photos p. 14-19 de la [notice R2 Ultra]({INSTR}).\n\nEnfonce les écrous M3 en laiton dans les pièces au fer à souder, comme des inserts. Mets le sachet de charbon actif dans la pièce rouge et visse le couvercle.\n\nPose les aimants, range les câbles dans la rainure et mets les soufflantes. Place les connecteurs Wago dans leur logement et fixe le support avec des M3x12 BHCS.\n\nBranche les fils des ventilateurs sur les Wago : rouges sur « + », noirs sur « - ».\n\nMets des écrous en T M5 dans l'extrusion gauche sous le plateau et fixe le boîtier avec des M5x10 BHCS. Assemble ensuite les deux boîtiers : les aimants les tiennent.\n\nPasse le câble par la chaîne Z jusqu'au compartiment électronique et branche-le sur le port ventilateur Nevermore de la M8P, comme sur le schéma.",
'__final__': f"Ne mets pas l'imprimante sous tension si tu n'es pas sûr à 100 % de ton câblage ! Et relis la [notice R2 Ultra]({INSTR}).",
}

UI_FR = {'skip': 'À sauter', 'change': 'Modification', 'info': 'Info', 'warn': 'Attention',
         'remark': 'Remarque (Claude)', 'original': "Texte Formbot d'origine", 'untranslated': 'pas encore traduit',
         'stale': 'note modifiée par Formbot, traduction à revoir', 'title': 'Notes Formbot',
         'lede': "Notes du kit Formbot Trident R2 Ultra (dépôt GitHub FORMBOT/Voron-Trident), rattachées aux étapes de ce manuel. Les étapes concernées portent un point orange dans la barre du bas.",
         'general': 'Général', 'withNote': 'Étapes avec une note', 'unplaced': 'Notes non rattachées', 'button': 'Formbot', 'tick': 'note Formbot'}

MAP_EN = {'src': 'How the notes are placed', 'kind': 'info', 'where': {'tri': ['_general'], 'sb': ['_general']},
  'text': "The notes are read from FORMBOT/Voron-Trident (Build Notes/README.md) each time the manual is built. Trident page numbers are matched to the steps of this manual, which uses the same Trident manual version (2026-06-24). Formbot's Stealthburner page numbers come from an older Stealthburner manual edition, so those notes, and the SB2209, Cartographer, LED, camera and Nevermore notes, are placed by content."}
MAP_FR = dict(MAP_EN, src='Placement des notes', text="Les notes sont lues dans le dépôt FORMBOT/Voron-Trident (Build Notes/README.md) à chaque construction du manuel. Les pages Trident sont rattachées automatiquement aux étapes de ce manuel, qui suit la même version du manuel Trident (2026-06-24). Les pages Stealthburner citées par Formbot viennent d'une ancienne édition du manuel Stealthburner : ces notes, comme celles sur la SB2209, le Cartographer, les LED, la caméra et le Nevermore, sont placées d'après leur contenu.")

FR_REMARKS = [
 {'src': 'Trous des rails (Trident 350)', 'kind': 'info', 'where': {'tri': ['y-rail-l-screws', 'y-rail-r-screws']},
  'text': "Rail Y de 20 trous, règle Voron/Formbot « de l'extérieur vers le centre, les deux trous du centre vissés » : trous 1, 3, 5, 7, 9, 10, 11, 12, 14, 16, 18 et 20, soit **12 vis et 12 écrous en T M3 par rail**."},
 {'src': 'Trous des rails (Trident 350)', 'kind': 'info', 'where': {'tri': ['x-rail']},
  'text': "Rail X MGN12 de 16 trous : trous 1, 3, 5, 7, 8, 9, 10, 12, 14 et 16, soit **10 vis et 10 écrous en T M3**. Avec les rails Y à 12 et les rails Z (15 trous) à 8, le total d'écrous M3 du montage monte à environ 97 sur les 100 du kit."},
 {'src': 'Chariot X Cartographer', 'kind': 'info', 'where': {'tri': ['bt-hooks', 'bt-clamp'], 'sb': ['xc-inserts', 'xc-probe']},
  'text': "Formbot fournit aussi ce chariot en STL : STLs/custom STLs/Cartographer/Cartographer CW2 - 2mm back.3mf (dépôt FORMBOT/Voron-Trident). C'est le « beacon_sb_xcarriage 2mm back », en deux moitiés d'environ 21,6 × 32,4 × 74,6 mm qui remplacent x_carriage_frame_left/right, avec le support du capteur intégré."},
 {'src': 'Hotend TZ V6 2.0', 'kind': 'warn', 'where': {'sb': ['hm-markings']},
  'text': "Formbot dit maintenant d'utiliser les pièces de tête **V6** (stealthburner_printhead_v6_r6_front / _rear_cw2) avec la TZ V6 2.0. Si ta hotend est déjà montée dans les pièces Dragon, vérifie la hauteur de la buse avant de régler le Cartographer."},
 {'src': 'Rails DIN tournés', 'kind': 'info', 'where': {'tri': ['wp-din-tnuts', 'wp-din-rails']},
  'text': "Le dessin montre la disposition d'origine (rails gauche-droite, supports sur les extrusions gauche et droite, 5 + 4 écrous). Tournés de 90°, les supports passent sur les extrusions avant et arrière (4 + 4 écrous M5) ; le 9e écrou sert au stabilisateur de l'alimentation (étape 165). Les 80 mm centrés du manuel ne tiennent plus : écarte les rails de part et d'autre du moteur Z arrière et fais un essai à blanc avant de visser."},
]

for lang, notes, ui, remarks in [('fr', {k: {'text': v, 'hash': digest(bodies[k])} for k, v in FR.items() if k in bodies}, UI_FR, [MAP_FR] + FR_REMARKS),
                                  ('en', {}, {}, [MAP_EN])]:
    json.dump({'notes': notes, 'ui': ui, 'remarks': remarks}, open(f'{outdir}/i18n_{lang}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
missing = [k for k in bodies if k not in FR]
print('headings:', len(bodies), 'translated:', len([k for k in FR if k in bodies]), 'missing:', missing, 'extra:', [k for k in FR if k not in bodies])
