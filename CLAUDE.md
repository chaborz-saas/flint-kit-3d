# Kit 3D FLINT : guide pour Claude

Ce dépôt sert à fabriquer des images et des vidéos FLINT avec les bons objets : le bracelet, la boîte, la carte, le logo.
Tout se fait avec Blender 4.5 et Python (`numpy`, `Pillow`). Aucun service payant.

## Commencer
0. Une fois : `python3 -m pip install numpy pillow`.
1. Trouver Blender 4.5 (Mac : `/Applications/Blender.app/Contents/MacOS/Blender`, à télécharger sur blender.org s'il manque).
2. Essayer : `ECH=50 <Blender> -b --factory-startup -P exemples/boite.py`. Les images arrivent dans `sorties/`.
3. Regarder l'image, puis copier un exemple et le modifier.

Toujours `--factory-startup`, et `< /dev/null` quand la commande tourne en arrière-plan. `ECH=50` rend à moitié taille : essayer petit, regarder, puis passer en grand.

## Ce qu'il y a dedans
| Où | Quoi |
|---|---|
| `modeles/FLINT-studio.blend` | Tout dans une scène : boîte qui s'ouvre (images 1 à 48), bracelet rangé dedans, carte, bracelet fermé à côté |
| `modeles/bracelet-v18.glb` | Le bracelet, le seul bon modèle |
| `modeles/boite-fermee.glb`, `boite-ouverte.glb`, `carte-bienvenue.glb` | Pour tout autre logiciel ou une page web |
| `kit/flint.py` | Le studio : bracelet, boîte, lampes, caméra, images, films. Le mode d'emploi est en haut du fichier |
| `kit/boite.py`, `kit/ranger.py`, `kit/textures/` | La boîte pièce par pièce, le pliage du bracelet dans son logement, les impressions |
| `logo/` | Le logo et le mot FLINT en SVG |
| `exemples/` | Bracelet seul, boîte, petite vidéo |
| `noel/` | Le film de Noël complet : tricot, photos de la boîte, musique, montage |
| `outils/video.py` | Des images à une vidéo, avec ou sans son |
| `outils/exporter.py` | Refait les fichiers de `modeles/` après un changement dans `kit/` |

## Les vraies cotes
- Bracelet : module de 46 × 28,15 × 11,2 mm, 20,8 g avec la sangle. Tissu bouclé noir, cadre en métal poli avec une barre à chaque bout, **pas d'écran**.
- Boîte : 160 × 160 × 40 mm, noir mat. Rabat aimanté devant, puis couvercle.
- Carte « Bienvenue. » : 74 × 105 mm. C'est une carte à part, posée dans la boîte, pas une impression de la boîte. Posée à sa place, elle cache le bracelet : l'enlever ou la mettre à côté.
- Dans Blender : 1 unité = 1 cm, z vers le haut, l'avant de la boîte vers -y. Le dessus du module est à z = 0, le bas de la boucle à z = -5,28.

## Couleurs de la boîte
SLEEP `#8442BE`, EFFORT `#3874EC`, RECOVERY `#70D042`, NUTRITION `#FC6238`. Tout le reste est noir, blanc ou argent.
Pour les couleurs de l'app, prendre celles du code de l'app. Une seule couleur vive par image, sauf quand la boîte elle-même est à l'écran.

## Règles d'image
- Le bracelet vient **toujours** de `bracelet-v18.glb`. Ne jamais le redessiner ni le faire inventer par un générateur d'images.
- Le capteur se montre avec son cadre métal, jamais le boîtier nu.
- Il se porte au poignet.
- L'écran de l'app est une vraie capture, jamais une interface imitée.
- Le logo se pose tel quel. FLINT s'écrit en capitales, et on dit « ta FLINT ».
- Peu d'éléments, texte lisible sur un téléphone, une idée par image.

## Ce qui marche, ce qui ne marche pas
**Penser photo et montage, pas animation 3D.**
- Oui : vue du dessus, une lampe franche, une seule ombre nette, gros plans sur la matière, coupes calées sur le son, léger grain.
- Oui : un objet qui avance image par image, comme si on l'avait déplacé à la main entre deux photos.
- Non : objets qui volent, boîte qui s'ouvre seule en douceur, caméra qui tourne autour, reflet blanc qui balaie. Ça fait « généré ».
- Non : phrase de fin creuse. Si l'image suffit, pas de texte.
- Dans une vidéo, chaque plan bouge vraiment : lumière, cadrage ou objet. Jamais un plan figé.
- Le tissu reste noir : une lampe trop forte le rend gris. C'est le métal qui doit briller.

## Règles de texte
Français parlé, tutoiement, phrases courtes, pas de tiret cadratin. Aucune promesse médicale, aucun chiffre inventé, aucun faux avis.

## Le film de Noël (`noel/`)
`ESSAI=1 BLENDER=<Blender> ./noel/film.sh` pour vérifier que tout marche, sans `ESSAI=1` pour le film entier.
- `scripts/trajet.py` : **tous les temps**, comptés en noires de Jingle Bells. Changer un temps ici déplace l'image et le son ensemble.
- `scripts/film_noel.py` : le pull tricoté maille par maille et tout le son (bips, cœur, carton). `--son` ne refait que le son.
- `scripts/fin_rendu.py` : les photos de la boîte. `PLANS=pose1,ouverte` n'en fait que certaines.
- `scripts/fin_compo.py` : les pose sur la laine. `scripts/montage.py` : les coupes, la lumière qui bat, le grain.
- `scripts/planche.py` : une planche des images choisies, pour contrôler sans ouvrir la vidéo.

Pour un nouveau film, garder ce principe : une grille de temps musicale, des photos, une coupe par note.

## Avant de montrer un résultat
1. Regarder les images rendues, pas seulement le code.
2. Comparer le bracelet à `images/bracelet.jpg` et la boîte à `images/boite-ouverte.jpg`.
3. Vérifier le fichier final : durée, son, première et dernière image.

## Ce dépôt est public
Ne jamais y mettre : clés, mots de passe, adresses, prix fournisseurs, données de santé, captures de l'app avec de vraies données, documents d'un fabricant.
