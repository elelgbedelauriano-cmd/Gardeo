# Gardéo · maquette du site

Site en ligne : https://gardeo-v1.vercel.app

Une seule page (`index.html`), sans installation : ouvrir le fichier dans un navigateur suffit.
Le site s'installe comme une application (`manifest.webmanifest`, `sw.js`, icônes).

## Ce que fait la maquette
- Pharmacies ouvertes maintenant autour de la personne, partout au Bénin, de la plus proche à la plus loin (liste + carte) : celles à moins de 15 km, et toujours au moins les 10 plus proches.
- « De garde » : les 3 plus proches, puis « Voir les autres » quand la position est connue.
- Bouton « Itinéraire » vers Google Maps, « Appeler » quand le numéro est connu.
- Recherche de médicaments : où ils sont disponibles et la somme à prévoir.
- Position réelle du téléphone, ou choix du quartier (461 quartiers et villages officiels des 8 communes autour de Porto-Novo, rangés par commune, avec recherche), avec aide si la position est bloquée et ouverture dans Chrome depuis WhatsApp.
- Lieu absent de la liste : bouton « Chercher sur la carte » (Nominatim, Bénin), puis les pharmacies les plus proches de ce lieu.

## Données
- 397 pharmacies du Bénin (`../donnees/pharmacies-benin.json`) : registre officiel des officines autorisées de l'ABMed croisé avec OpenStreetMap. 67 dans la zone autour de Porto-Novo (Porto-Novo 38, Sèmè-Podji 15, Adjarra 4, Akpro-Missérété 3, Avrankou 3, Ifangni 3, Dangbo 1 ; aucune connue aux Aguégués). Celles sans position fiable sont placées au centre de leur commune : distance « ≈ » et itinéraire cherché par leur nom.
- Zone détaillée, en cercle autour de Porto-Novo : Porto-Novo, Sèmè-Podji, Akpro-Missérété, Adjarra, Avrankou, Aguégués, Dangbo, Ifangni.
- 461 quartiers et villages (liste officielle) placés avec OpenStreetMap, Wikidata et Nominatim : 205 des 3 premières communes (`../donnees/quartiers-zone.json`) et 256 des 5 autres (`../donnees/quartiers-cercle.json`). Ceux sans position connue sont au centre de leur arrondissement.
- Scripts qui refont ces fichiers : `../donnees/scripts/` (3 premières communes) et `../donnees/scripts/cercle/` (pharmacies du Bénin et 5 communes ajoutées).
- Tours de garde, stocks et prix : exemples, à remplacer par les vraies données.
