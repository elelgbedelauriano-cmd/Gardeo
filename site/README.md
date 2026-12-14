# Gardéo · maquette du site

Site en ligne : https://gardeo-v1.vercel.app

Une seule page (`index.html`), sans installation : ouvrir le fichier dans un navigateur suffit.
Le site s'installe comme une application (`manifest.webmanifest`, `sw.js`, icônes).

## Ce que fait la maquette
- Pharmacies ouvertes maintenant à Porto-Novo, de la plus proche à la plus loin (liste + carte).
- Bouton « Itinéraire » vers Google Maps, « Appeler » quand le numéro est connu.
- Recherche de médicaments : où ils sont disponibles et la somme à prévoir.
- Position réelle du téléphone, ou choix du quartier (23 quartiers de Porto-Novo), avec aide si la position est bloquée et ouverture dans Chrome depuis WhatsApp.

## Données
- Pharmacies et positions : réelles, tirées d'OpenStreetMap (`../donnees/pharmacies-porto-novo-osm.json`).
- Quartiers et positions : OpenStreetMap (`../donnees/quartiers-porto-novo-osm.json`).
- Tours de garde, stocks et prix : exemples, à remplacer par les vraies données.
