# Gardéo · maquette du site

Site en ligne : https://gardeo-v1.vercel.app

Une seule page (`index.html`), sans installation : ouvrir le fichier dans un navigateur suffit.
Le site s'installe comme une application (`manifest.webmanifest`, `sw.js`, icônes).

## Ce que fait la maquette
- Pharmacies ouvertes maintenant à Porto-Novo, Sèmè-Podji et Akpro-Missérété, de la plus proche à la plus loin (liste + carte).
- « De garde » : les 3 plus proches, puis « Voir les autres » quand la position est connue.
- Bouton « Itinéraire » vers Google Maps, « Appeler » quand le numéro est connu.
- Recherche de médicaments : où ils sont disponibles et la somme à prévoir.
- Position réelle du téléphone, ou choix du quartier (205 quartiers et villages officiels des 3 communes, rangés par commune, avec recherche), avec aide si la position est bloquée et ouverture dans Chrome depuis WhatsApp.

## Données
- 62 pharmacies (Porto-Novo 43, Sèmè-Podji 15, Akpro-Missérété 4) : registre officiel des officines autorisées de l'ABMed croisé avec OpenStreetMap (`../donnees/pharmacies-zone.json`). 18 n'ont pas d'adresse précise au registre : distance « ≈ » et itinéraire cherché par leur nom.
- 205 quartiers et villages (liste officielle) placés avec OpenStreetMap, Wikidata et Nominatim (`../donnees/quartiers-zone.json`). 39 n'ont qu'une position approximative (centre de leur arrondissement).
- Scripts qui refont ces fichiers : `../donnees/scripts/`.
- Tours de garde, stocks et prix : exemples, à remplacer par les vraies données.
