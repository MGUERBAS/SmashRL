# Ce que l'IA sait faire

**Français** | [English](CAPABILITIES.md)

État au 26 décembre 2026, après environ 46 900 épisodes (un épisode = une vie).

**En bref :** l'IA joue Captain Falcon toute seule et gagne un peu plus d'une vie
sur deux contre un CPU de niveau 3. C'est un niveau débutant : elle se bat, mais
elle tombe encore trop souvent dans le vide.

Aucun modèle entraîné n'est fourni avec le code. Ces résultats sont ceux de
l'entraînement d'origine : une nouvelle installation repart de zéro.

## Résultats mesurés

Part des vies gagnées par l'IA contre un CPU de niveau 3 :

| Date | Vies gagnées | Vies jouées |
|---|---|---|
| Nuit du 22 au 23 décembre | 43 % | 2 596 |
| 25 décembre, 8 h | 45,7 % | 2 976 |
| 26 décembre, 2 h 37 | **53,8 %** | 3 152 |

Entre ces mesures, des réglages ont changé et des bugs ont été corrigés. La
progression ne vient donc pas uniquement de l'apprentissage. Le dernier score
était stable : il ne montait plus.

## Ce qu'elle sait faire

- **Jouer sans aide** : elle enchaîne les vies et les matchs seule, une fois le
  match lancé.
- **Attaquer efficacement** : lors d'une mesure en jeu le 25 décembre, elle
  infligeait plus de dégâts au CPU 3 qu'elle n'en recevait.
- **Utiliser toute sa palette** : ne rien faire, attaque, spécial, saut, petit
  saut, bouclier et saisie, avec 17 positions de stick.

## Ce qu'elle voit

À chaque décision, elle reçoit 597 valeurs lues dans le jeu, pas l'image :

- positions, vitesses, dégâts et état des deux joueurs ;
- hitbox et hurtbox, y compris les hitbox sur le point d'apparaître ;
- frame data du coup en cours : quand chacun pourra agir, avantage sur bouclier ;
- projectiles et objets, jusqu'à 5 à la fois ;
- personnages en jeu, avec leurs caractéristiques physiques ;
- habitudes de l'adversaire : bouclier, agressivité, passage au rebord.

Voir une information ne veut pas dire que l'IA a appris à bien s'en servir.

## Ce qu'elle ne sait pas encore faire

- **Revenir sur le terrain de façon fiable.** C'est son plus gros défaut :
  environ trois morts sur quatre sont des chutes (58 sur 76 lors d'une mesure).
  Le plus souvent, elle lance une action longue au-dessus du vide, comme une
  esquive aérienne ou un Falcon Punch. Parfois, elle utilise son up-B trop tard.
- **Battre un CPU plus fort.** Le niveau 3 n'est pas encore maîtrisé. L'objectif
  fixé pour passer au niveau 4 est de 60 % de vies gagnées.
- **Battre un humain.** Aucun résultat n'a été mesuré contre un joueur.
- **Jouer d'autres personnages.** Le code est prévu pour tout le roster, mais les
  résultats ci-dessus concernent uniquement Captain Falcon.
- **Placer de vrais combos.** Des combos sont décrits pour 17 personnages, dont
  17 pour Falcon, et récompensés pendant l'entraînement. Rien ne prouve que l'IA
  les ait appris.
- **Charger un coup.** Les attaques et les spéciaux sont relâchés après quelques
  frames : pas de smash chargé ni de spécial maintenu.
- **Reconnaître tous les projectiles.** Certains ne sont pas détectés, comme le
  boomerang de Link ou les missiles de Samus. Elle ne sait pas non plus à qui
  appartient un projectile.

## Outils présents, sans gain prouvé

- **Self-play** : l'IA peut affronter d'anciennes versions d'elle-même. Cela
  fonctionne en jeu, mais c'est désactivé par défaut.
- **Imitation** : elle peut apprendre à partir de parties jouées par un humain.
- **Replays** : la conversion marche sur un replay récent, mais beaucoup de
  replays se désynchronisent à la lecture. Cette piste est à l'arrêt.

## Pistes pour la suite

1. Réduire les chutes : empêcher les actions longues au-dessus du vide et
   déclencher l'up-B plus tôt.
2. Dépasser 60 % contre le CPU 3, puis monter niveau par niveau.
3. Ajouter un bouton « spécial maintenu ».
4. Entraîner d'autres personnages.
