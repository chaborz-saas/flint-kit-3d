#!/bin/zsh
# Le film de Noël en entier : BLENDER=/chemin/vers/Blender ./film.sh            (environ 15 minutes sur un Mac M, une étape à la fois)
# Essai léger de quelques plans : ESSAI=1 ./film.sh
set -e; cd "$(dirname "$0")/scripts"; BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
if [[ -n $ESSAI ]]; then
  python3 film_noel.py 60,200,500; PLANS=pose3,ouverte,coeur ECH=40 $BLENDER -b --factory-startup -P fin_rendu.py < /dev/null | grep -E "^IMG|^FILM|rror"; python3 fin_compo.py pose3,ouverte,coeur; echo "ESSAI OK : regarde noel/rendus/film/fin_pose/"; exit
fi
python3 film_noel.py; $BLENDER -b --factory-startup -P fin_rendu.py < /dev/null | grep -E "^IMG|^FILM|rror"; python3 fin_compo.py; python3 montage.py; python3 controle_son.py
python3 ../../outils/video.py ../rendus/film/montage ../noel.mp4 24 ../rendus/film/noel.wav
