<p align="center"><a href="README.md"><img src="docs/images/flags/de.svg" height="14" alt=""> Deutsch</a> · <a href="README.en.md"><img src="docs/images/flags/gb.svg" height="14" alt=""> English</a> · <a href="README.fr.md"><img src="docs/images/flags/fr.svg" height="14" alt=""> Français</a></p>

<p align="center"><img src="custom_components/ha_hmip_thermostate/brand/icon.png" width="96" alt=""></p>

<h1 align="center">HA HMIP Thermostate</h1>

<p align="center"><b>Le chauffage suit le programme hebdomadaire de la CCU, s’adapte au quotidien et dit pourquoi.</b></p>

<p align="center">
<a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=themicro1&repository=HA-HMIP-Thermostate&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Ouvrir dans le Marketplace (HACS)"></a>
</p>

<p align="center">
<img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS Custom">
<img src="https://img.shields.io/badge/Home%20Assistant-2026.10%2B-41BDF5.svg" alt="Home Assistant 2026.10+">
<img src="https://img.shields.io/badge/Langues-DE%20%C2%B7%20EN-F5A03A.svg" alt="Allemand et anglais">
<img src="https://img.shields.io/github/license/themicro1/HA-HMIP-Thermostate" alt="Licence">
</p>

Intégration Home Assistant avec ses propres cartes pour les groupes de chauffage Homematic IP d’une CCU ou OpenCCU.

![Carte de la maison : toutes les pièces avec température actuelle et de consigne, raison et ouverture des vannes](docs/images/hauskarte.png)

> L’interface de l’intégration existe en allemand et en anglais. Les noms d’interrupteurs et de pages ci-dessous sont donnés en anglais, tels qu’ils apparaissent dans Home Assistant.

## À quoi ça sert

**Le programme hebdomadaire ne connaît pas votre quotidien.** La CCU chauffe selon le programme P1. Elle ne sait pas si quelqu’un est là, si une fenêtre est ouverte ou si les panneaux solaires produisent du courant en trop. Et quand une pièce est plus froide que prévu, on ne voit pas pourquoi.

**Avec HA HMIP Thermostate**, le programme reste dans la CCU. L’intégration y ajoute des écarts pour la présence, les fenêtres, le photovoltaïque, les vacances et le rafraîchissement, écrit le résultat sur les thermostats et affiche la raison pour chaque pièce.

**Tout ne doit pas être Homematic.** Le programme vient d’un groupe de chauffage Homematic IP de la CCU. Tout le reste peut venir de n’importe quelle intégration de Home Assistant : sondes de température et d’humidité, contacts de fenêtre, fenêtres motorisées, volets, météo, personnes et le signal du gestionnaire d’énergie. Les thermostats d’autres fabricants peuvent aussi être intégrés, comme organe de commande supplémentaire qui synchronise consigne, mode et boost, voir [Thermostats d’autres fabricants](#thermostats-dautres-fabricants).

## Principe

L’intégration décide et commande uniquement ce qui fait partie du chauffage : consignes, programmes hebdomadaires, chauffage/rafraîchissement et décalage (offset) des thermostats. Pour tout le reste, comme les volets, la ventilation, les déshumidificateurs ou les fenêtres, elle ne donne que des recommandations sous forme d’entités sur l’appareil de la pièce. C’est quelqu’un d’autre qui décide et commande, par exemple votre propre automatisation.

Lors du choix des capteurs, l’intégration ne propose que ceux qui conviennent : température et point de rosée en °C ou °F (les capteurs de différences en K sont refusés), humidité en %, rayonnement en W/m², luminosité en lx ou W/m². Pour le point de rosée et la température extérieurs, les entités météo conviennent aussi.

L’intégration n’écrit sur les thermostats que dans les pièces où vous activez « Write to thermostats » (écrire sur les thermostats). Au départ, c’est désactivé partout et elle se contente d’afficher.

## Ce qu’elle sait faire

**Chauffage**

- **Présence :** abaisser quand tout le monde est parti ou au travail et à l’école, préchauffer sur le chemin du retour
- **Vacances et invités :** température fixe par interrupteur ou calendrier, les invités comptent comme les habitants
- **Jours fériés :** chaque pièce suit son programme du dimanche, ou au choix celui du samedi, ou aucun changement
- **Fenêtres :** les contacts et les fenêtres motorisées abaissent la pièce
- **Photovoltaïque et prix de l’électricité :** quand le gestionnaire d’énergie signale « plus chaud », les pièces préchauffent par paliers de 1 K

**Rafraîchissement et humidité**

- **Rafraîchissement :** programme hebdomadaire propre P4, jamais sous le point de rosée + 3 K, suit le module de chauffage au sol (FALMOT)
- **Protection contre l’humidité :** les pièces trop humides restent chaudes quand l’air extérieur est plus sec

**Affichage et recommandations**

- **Recommandation de volets :** ouvert, fermé ou ombrage, selon le soleil, le vitrage et le bilan thermique
- **Vannes et sondes :** ouverture des vannes par pièce, moyenne de plusieurs sondes
- **Offset et organes de commande :** ajuster l’offset du thermostat de régulation, synchroniser les organes de commande hors du groupe
- **Entité climat par pièce :** la fenêtre de thermostat habituelle de Home Assistant, les thermostats HmIP sont masqués

Toutes les fonctions en détail se trouvent plus bas sous [Toutes les fonctions](#toutes-les-fonctions).

## À quoi ça ressemble

**Carte de pièce avec cadran.** Bleu jusqu’à la température mesurée, orange au-dessus. Le triangle extérieur est la consigne et se déplace au doigt, l’encoche sombre est le programme. Un appui sur « Automatic » choisit le mode, et tout ce qui est limité dans le temps indique la durée restante avec un bouton de retour. Le cadre indique la raison (bleu abaissé, orange relevé, violet manuel, turquoise fenêtre, rouge pointillé panne), le fond et la barre montrent l’intensité du chauffage ou du rafraîchissement. La carte compacte est deux fois moins haute.

![Cartes de pièce avec cadran et cartes compactes](docs/images/raumkarte.png)

**Réglages derrière la roue dentée.** Pour les administrateurs seulement. Les valeurs par défaut apparaissent en pointillé et en italique dans le champ vide, les valeurs propres à la pièce ont un cadre bleu.

![Réglages d’une pièce dans une fenêtre](docs/images/raumkarte-einstellungen.png)

**Tout sur une pièce.** La vue de la pièce montre la chaîne de calcul et le programme hebdomadaire de la CCU. P1 (chauffage) et P4 (rafraîchissement) se modifient directement là et s’enregistrent dans la CCU.

![Vue de la pièce avec chaîne de calcul et programme hebdomadaire P1](docs/images/raumansicht.png)

**Page de l’appareil par pièce.** Chaque pièce est un appareil dans Home Assistant. « Contrôles » réunit le thermostat de la pièce, « Automatique » et le relèvement de température. « Capteurs » réunit la raison, la consigne, l’ouverture des vannes et les recommandations (aérer, déshumidifier, et volets dès que des fenêtres sont saisies). « Configuration » réunit les interrupteurs de la pièce, et « Diagnostic » le point de rosée.

<p align="center"><img src="docs/images/geraeteseite.png" width="560" alt="Page de l’appareil d’une pièce avec contrôles, capteurs, configuration et diagnostic"></p>

<sub>Captures d’une installation de démonstration avec des pièces d’exemple, interface en allemand.</sub>

## Comment elle calcule

| Programme P1 de la CCU | Écart | Résultat sur le thermostat |
|:---:|:---:|:---:|
| **21,0 °C** | tout le monde absent **−1,5 K** | **19,5 °C** |

Chaque pièce affiche cette chaîne. On voit toujours quelle valeur s’applique et pourquoi, même quand un groupe est en manuel sur l’appareil.

Écarts possibles : présence, fenêtre ouverte, gestionnaire d’énergie « plus chaud » (surplus photovoltaïque ou électricité bon marché), vacances, invités, manuel, fête (party), protection contre l’humidité, rafraîchissement.

## Installation

**Prérequis**

- Home Assistant 2026.10 ou plus récent
- [Homematic(IP) Local for OpenCCU](https://github.com/sukramj/homematicip_local) pour le programme hebdomadaire
- Recommandé : [Room Properties](https://github.com/themicro1/HA-Room-Properties) ([ouvrir dans le Marketplace](https://my.home-assistant.io/redirect/hacs_repository/?owner=themicro1&repository=HA-Room-Properties&category=integration)). Les fenêtres et le type de chauffage des pièces sont alors gérés à un seul endroit et restent synchronisés. Si l’intégration n’est pas installée, la configuration le signale avec un lien ; cela fonctionne aussi sans elle.

**Par le Marketplace (anciennement HACS)**

1. Faire d’abord une sauvegarde de Home Assistant.
2. Cliquer sur le bouton, puis **Télécharger** :

   [![Ouvrir dans le Marketplace (HACS)](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=themicro1&repository=HA-HMIP-Thermostate&category=integration)

   Sans le bouton : Marketplace → ⋮ → **Dépôts personnalisés** → `https://github.com/themicro1/HA-HMIP-Thermostate`, type **Intégration**.
3. Redémarrer Home Assistant.

**Versions et préversions**

- Comme mise à jour, Home Assistant ne propose que les versions publiées, par exemple 0.14.0.
- Les états intermédiaires sont publiés comme préversions (pre-release), par exemple 0.14.1b1. Pour les tester, activer dans le Marketplace l’interrupteur **Pre-release** du dépôt. L’entité est d’abord désactivée et doit être activée. Le désactiver à nouveau pour n’avoir que les versions normales.
- Une version précise, y compris pour revenir à une plus ancienne : **Installer une autre version** dans la boîte de dialogue de mise à jour. Faire d’abord une sauvegarde.
- Avec l’ancien HACS (jusqu’à Home Assistant 2026.10) : ouvrir le dépôt → ⋮ → **Retélécharger** → **Afficher les versions bêta**.

**À la main :** copier le dossier `custom_components/ha_hmip_thermostate` dans `/config/custom_components/` et redémarrer Home Assistant.

## Mise en route rapide

1. Ajouter l’intégration :

   [![Ajouter l’intégration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=ha_hmip_thermostate)

   ou **Paramètres → Appareils et services → Ajouter une intégration → HA HMIP Thermostate**.
2. Cocher les personnes et choisir les groupes de chauffage. Chaque groupe devient une pièce ; nom, zone, sondes, sonde de régulation et organes de commande sont renseignés automatiquement.
3. Vérifier et compléter chaque pièce via **Change room** (roue dentée de la pièce) : sondes, personnes, abaissements, fenêtres.

   <img src="docs/images/screenshots/einrichtung-1-global.png" width="49%" alt="Étape 1 : réglages globaux"> <img src="docs/images/screenshots/einrichtung-2-raeume.png" width="49%" alt="Étape 2 : les groupes de chauffage deviennent des pièces">

   <img src="docs/images/screenshots/einrichtung-3-integration.png" width="70%" alt="Les pièces sous Appareils et services, la roue dentée ouvre « Change room »">

   <sub>À gauche les réglages globaux, à droite les groupes de chauffage. En dessous les pièces créées ; la roue dentée de chaque pièce ouvre « Change room ». Captures en allemand.</sub>
4. Placer la carte sur un tableau de bord :

   ```yaml
   type: custom:hmip-thermostate-card
   ```

   Pour une seule pièce : `type: custom:hmip-thermostate-room-card` avec `area: <zone>` et éventuellement `compact: true`.
5. Seulement quand tout est correct, activer **Write to thermostats** dans les pièces (roue dentée de la carte de pièce ou page de l’appareil de la pièce).

En option : configurer le [chien de garde dans la CCU](#chien-de-garde-dans-la-ccu), pour que les thermostats reviennent à leur programme si Home Assistant tombe en panne.

> **Thermostats d’autres fabricants :** désactiver leurs propres minuteries, programmes hebdomadaires ou plannings sur l’appareil ou dans son application. Sinon l’appareil et l’intégration modifient la consigne tour à tour.

## Thermostats d’autres fabricants

Le thermostat d’une pièce est toujours un groupe de chauffage Homematic IP de la CCU : c’est de lui que viennent le programme hebdomadaire et la valeur prévue. Les thermostats d’autres intégrations (par ex. Zigbee, Tado, generic_thermostat) ne peuvent pas rejoindre un groupe Homematic IP, mais fonctionnent comme **organe de commande supplémentaire** d’une pièce :

- La synchronisation (« Panel sync ») transmet consigne, mode et boost dans les deux sens entre le groupe de chauffage et le thermostat.
- Les programmes hebdomadaires, le profil actif et chauffage/rafraîchissement ne sont écrits que sur les appareils Homematic IP ; un organe de commande d’un autre fabricant n’en reçoit aucun.
- Désactiver les minuteries et programmes propres du thermostat, sinon l’appareil et la synchronisation modifient la consigne tour à tour.

## Testé avec

- **OpenCCU** 3.89.14.20261121
- **Homematic(IP) Local for OpenCCU** 2.13.0
- Home Assistant 2026.12.2 (Home Assistant OS 18.4)

**Appareils et passerelles de notre maison** utilisés par l’intégration :

| Appareil | Nombre | Rôle |
|---|---|---|
| OpenCCU sur Raspberry Pi avec module radio RPI-RF-MOD | 1 | centrale, programmes hebdomadaires, liaisons directes |
| HmIPW-DRAP (Wired Access Point) | 2 | passerelle pour les appareils filaires |
| HmIP-HAP2 (Access Point) | 1 | point d’accès radio supplémentaire |
| HmIP-HEATING (groupe de chauffage dans la CCU) | 16 | une pièce par groupe : programme P1, P2/P3 par l’intégration, P4 rafraîchissement, consignes |
| HmIPW-WTH (thermostat mural, filaire) | 16 | thermostat de régulation et organe de commande, température et humidité, offset |
| HmIPW-STHD (thermostat mural avec écran, filaire) | 2 | thermostat de régulation dans les petites pièces |
| HmIP-STHD, HmIP-WTH-2 (radio) | 1 chacun | thermostat de régulation, synchronisation (pièce de test) |
| HmIP-eTRV (tête thermostatique) | 1 | appareil de test pour l’ouverture des vannes et plusieurs sondes |
| HmIPW-FALMOT-C12 (module de chauffage au sol) | 2 | ouverture des vannes par canal, chauffage/rafraîchissement par pièce |
| HmIP-SWDO-I, HmIP-SWDM-B2, HmIP-SWDO (contacts de fenêtre) | 6 | abaissement quand la fenêtre est ouverte, fenêtres pour la recommandation de volets |
| HmIPW-DRBL4 (actionneur de volets, filaire) | 5 | volets des fenêtres pour la recommandation |
| Fenêtres de toit VELUX avec volet extérieur, via passerelle Netatmo (HomeKit) | 2 | recommandation de volets pour fenêtres de toit inclinées à 26° |
| Modules de ventilation (fait maison, ESPHome) | 5 | sondes supplémentaires de température et d’humidité |
| Met.no (météo) | 1 | point de rosée extérieur, nébulosité |

## État

Version 0.16.1. L’intégration calcule, affiche et écrit sur les thermostats. **Le rafraîchissement n’a été vérifié jusqu’ici que par les tests automatiques**, pas sur de vrais thermostats, voir [Rafraîchissement](#rafraîchissement).

---

# Description détaillée

## Toutes les fonctions

- Lire le programme hebdomadaire de la CCU, déterminer la valeur prévue et le prochain changement
- Raison par pièce, même quand un groupe est en manuel
- Présence : abaissement au travail/à l’école et quand tout le monde est parti, température fixe « loin », préchauffage en quittant la zone du travail ou de l’école
- Vacances comme température fixe par interrupteur ou calendrier
- Invités : pendant une entrée du calendrier des invités, les invités comptent comme personnes présentes dans les pièces marquées
- Les jours fériés d’un ou plusieurs calendriers se déroulent comme un dimanche, réglable par pièce, voir [Jours fériés](#jours-fériés)
- Fenêtres d’autres sources : contacts de fenêtre (`binary_sensor`) ou fenêtres motorisées (`cover`, ouvertes dès la position > 0)
- Détecter les changements manuels sur le thermostat, avec une fin au choix, et le mode fête
- Relèvement de température quand le gestionnaire d’énergie signale « plus chaud » (surplus photovoltaïque ou électricité bon marché, un signal commun) : par pièce jamais, toujours ou seulement en journée, comme relèvement fixe ou par paliers de 1 K jusqu’à un maximum. Le palier suivant ne vient que lorsque la moitié des pièces relevées a atteint son objectif.
- Rafraîchissement avec programme propre P4, jamais sous le point de rosée + 3 K, désactivable par pièce (**pas encore testé sur les appareils**, voir [Rafraîchissement](#rafraîchissement))
- Protection contre l’humidité : les pièces humides et fraîches restent au moins à 18 °C quand l’air extérieur est plus sec. Aérer et déshumidifier sont seulement recommandés (capteurs binaires par pièce)
- Écrire l’offset du thermostat de régulation si vous l’activez par pièce
- Recommandation de volets par pièce : ouvert, fermé ou ombrage, avec raison (recommandation seulement)
- Capteur binaire « Heat pump: raise wanted » (pompe à chaleur : relèvement souhaité) tant qu’une pièce relevée n’a pas atteint son objectif
- Calculer les profils P2 (travail/école) et P3 (tout le monde absent) à partir de P1
- Température, humidité et point de rosée le plus défavorable à partir de plusieurs sondes
- Proposition d’offset pour la sonde de régulation (affichage seulement)
- Ouverture des vannes par pièce depuis le groupe de chauffage, le module de chauffage au sol (FALMOT) et les têtes thermostatiques (affichage seulement), voir [Ouverture des vannes](#ouverture-des-vannes)
- Synchronisation des organes de commande (thermostats hors du groupe) dans les deux sens : consigne, mode et boost, désactivée au départ
- Cartes pour toute la maison et pour une pièce, colorées selon l’écart et la puissance de chauffe, voir [Cartes](#cartes)
- Mode directement sur la carte de pièce : automatique, chauffage, rafraîchissement, arrêt, plus chaud, plus froid, absent, fête et vacances avec début et fin, avec la durée restante et un bouton de retour
- Indique quel utilisateur ou quel appareil a fait une modification manuelle
- Modifier les réglages de la pièce directement sur la carte (administrateurs seulement)
- Historique de la consigne, de la température et de l’ouverture de vanne dans une fenêtre, d’un clic sur la carte de pièce
- Modifier les programmes P1 et P4 directement dans la carte de pièce, remplir P4 à partir de P1 avec une différence au choix
- Allemand et anglais

Zones, valeurs et horaires se trouvent sous **Configurer**, les écarts par pièce sous « Change room ».

## Mise en route en détail

1. **Paramètres → Appareils et services → Ajouter une intégration → HA HMIP Thermostate.** Cocher les personnes, choisir les groupes de chauffage. Chaque groupe devient une pièce ; nom, sonde de régulation et organes de commande sont attribués automatiquement. Si plusieurs thermostats d’un groupe mesurent la température (plusieurs têtes thermostatiques, ou un thermostat mural et des têtes thermostatiques), tous sont ajoutés comme sondes de température avec « mean » (moyenne). On peut en retirer sous « Change room ». Pour les pièces créées auparavant, un avis apparaît à la place sous **Paramètres → Réparations**, où l’on peut reprendre les thermostats ou garder la valeur du groupe.

   **Pré-rempli :** zone, sondes de température et d’humidité et contacts de fenêtre sont déjà renseignés à la création. Lors de la modification d’une pièce, les champs vides ne sont remplis que si l’interrupteur **Fill in sensors and contacts automatically** sous « Controller and sensors » est activé (par défaut : désactivé). Les contacts de fenêtre directement liés dans la CCU à un thermostat de la pièce ne sont pas ajoutés, ils abaissent déjà eux-mêmes. La page « Windows » les affiche. Sont ajoutés le groupe de chauffage (ou ses thermostats) et les autres sondes de la zone qui mesurent l’air de la pièce. Ne sont pas proposés : point de rosée, indice de chaleur ou de confort, valeurs de consigne et extérieures, sondes intérieures/extérieures de ventilateurs, différences (K) et capteurs calculés (par ex. Thermal Comfort, Statistiques). Retirer simplement ce qui ne convient pas.

   **Changements** (seulement avec « remplir automatiquement ») : si une sonde ou un contact de fenêtre apparaît dans la zone, ou si un capteur renseigné disparaît, un avis apparaît sous **Paramètres → Réparations**. Vous l’y reprenez ou le retirez. Ce que vous désélectionnez n’est plus proposé.
2. Vérifier l’attribution de chaque pièce via « Change room », compléter sondes et personnes.

   **Change room** (roue dentée de la pièce) ouvre un menu :
   - **Everything, page by page** : toutes les pages suivantes l’une après l’autre. Une nouvelle pièce passe toujours par là.
   - **General** : nom, code, groupe de chauffage ou thermostat, type de chauffage, zone, min/max (repris du thermostat).
   - **Controller and sensors** : sonde de régulation, organes de commande, sondes de température et d’humidité et leur combinaison.
   - **Presence and setback** : personnes, invités, abaissements, loin, vacances, délai (en minutes) et température quand la fenêtre est ouverte.
   - **Raise and comfort** : relèvements et seuils d’humidité.
   - **Windows** : contacts de fenêtre, puis les fenêtres pour la recommandation de volets.
   - **Save** : les changements ne s’appliquent qu’après.

   <details>
   <summary>Images : « Change room » et ses pages (interface en allemand)</summary>

   <img src="docs/images/screenshots/raum-0-menue.png" width="32%" alt="Menu « Change room »"> <img src="docs/images/screenshots/raum-1-allgemeines.png" width="32%" alt="Général"> <img src="docs/images/screenshots/raum-2-fuehler.png" width="32%" alt="Régulateur et sondes">

   <img src="docs/images/screenshots/raum-3-anwesenheit.png" width="32%" alt="Présence et abaissement"> <img src="docs/images/screenshots/raum-4-komfort.png" width="32%" alt="Relèvement et confort"> <img src="docs/images/screenshots/raum-5-kuehlen.png" width="32%" alt="Rafraîchissement">

   <img src="docs/images/screenshots/raum-6-fenster.png" width="32%" alt="Fenêtres">

   </details>

3. Placer la carte sur un tableau de bord :

```yaml
type: custom:hmip-thermostate-card
```

En option : `title: Mon titre`. Si la carte n’est pas trouvée, vider le cache du navigateur.

### Carte pour une pièce

Affiche une pièce avec cadran, mode et réglages, voir [Carte de pièce](#carte-de-pièce). En ajoutant une carte, choisir « HA HMIP Thermostate: room » et régler la zone, ou en YAML :

```yaml
type: custom:hmip-thermostate-room-card
area: e_esszimmer
```

| Option | Signification |
|---|---|
| `area` | Zone. Pour une pièce ouverte, chacune de ses zones convient. |
| `compact: true` | Carte compacte : moitié de la hauteur, sans cadran, le mode seulement en symbole. |
| `room` | Au lieu de `area` : nom ou code de la pièce, si une zone contient plusieurs pièces. |

Les deux cartes sont prévues pour 8 colonnes sur 12 (`grid_options: {columns: 8}`). Dans une section de largeur double (`column_span: 2`), trois cartes tiennent côte à côte.

## Jours fériés

Un jour férié, chaque pièce suit son programme du dimanche, aussi pour les abaissements P2 et P3, et pour P4 en rafraîchissement. La carte indique la raison, p. ex. « Christmas Day, Sunday schedule » (l’interface existe en allemand et en anglais).

1. Dans Home Assistant, ajouter l’intégration **Holiday** (jours fériés) et choisir le pays et la région. Elle crée un calendrier.
2. Dans HA HMIP Thermostate, sous **Configurer**, choisir ce calendrier comme **Holiday calendar**. Plusieurs sont possibles, p. ex. un calendrier personnel pour les ponts.
3. Au besoin, y activer **Treat Christmas Eve and New Year's Eve like public holidays** (24 et 31 décembre, désactivé par défaut). Cela vaut toute la journée, même sans calendrier.

Seuls les événements sur la journée entière comptent, mais tous. Un calendrier d’anniversaires ne convient donc pas.

**Par pièce**, on choisit « like Sunday » (dimanche, par défaut), « like Saturday » (samedi) ou « ignore » (ignorer), sur la carte dans les réglages, section présence et abaissement, ou en modifiant la pièce. Un dimanche reste toujours un dimanche.

Vacances, absence, fenêtres ouvertes et changements manuels restent prioritaires. P1 dans la CCU n’est pas modifié : ce jour-là, l’intégration n’écrit que des consignes, et seulement dans les pièces où l’écriture sur les thermostats est activée. Quand la CCU commute selon le programme de la semaine, l’intégration corrige la valeur quelques secondes plus tard. Si Home Assistant tombe en panne, le programme normal du jour de semaine s’applique.

Les calendriers sont lus pour les 10 prochains jours, toutes les heures et à chaque modification ; le prochain changement est donc juste aussi après minuit. La carte de la maison affiche le prochain jour férié de cette période.

## Relèvement par paliers

Sous « Change room », saisir un maximum à « Raise in 1 K steps up to », par exemple 23 °C. Sans saisie, le relèvement fixe s’applique. Quand le gestionnaire d’énergie signale « plus chaud », toutes les pièces à paliers commencent à +1 K. Quand au moins la moitié de ces pièces a atteint son objectif, +2 K suit, et ainsi de suite, jusqu’à ce que chaque pièce soit à son maximum. Quand le signal « plus chaud » disparaît, on revient à 0. Le palier survit à un redémarrage.

## Rafraîchissement

> ⚠️ **Pas encore testé :** le passage au rafraîchissement et le rafraîchissement lui-même n’ont été vérifiés que par les tests automatiques, pas sur de vrais thermostats. On ne saura qu’à la prochaine saison chaude si les appareils acceptent HEATING_COOLING et ACTIVE_PROFILE comme prévu. D’ici là, surveiller de près le premier rafraîchissement ou désactiver l’interrupteur « Cooling » dans les pièces.

Chauffage ou rafraîchissement se décide par pièce (Change room → Cooling) :

- **FALMOT :** si les thermostats de la pièce sont liés à un module de chauffage au sol (HmIPW-FALMOT), la pièce suit son « mode de fonctionnement ». L’intégration lit l’attribution dans les liaisons directes de la CCU (au démarrage puis toutes les 6 heures, en lecture seule). Deux FALMOT peuvent être dans des modes différents. Ici c’est la CCU elle-même qui passe en rafraîchissement et en P4, l’intégration n’écrit rien pour cela.
- **Sans FALMOT, « groupe » :** comme avant, l’entité sous **Configurer** (« Heating / cooling »).
- **Sans FALMOT, « seule » :** une entité propre à la pièce (l’état cooling, cool, kühlen ou on signifie rafraîchissement).
- **Rafraîchissement désactivé** (sous General) : la pièce ne rafraîchit jamais, la page « Cooling » disparaît.

En rafraîchissement :

- **La valeur de base est P4.** Vous entretenez P4 dans la CCU ou dans la carte de pièce comme P1. Pour commencer, l’action `ha_hmip_thermostate.fill_cooling_profile` (ou « P1 → P4 avec différence … » dans la carte) remplit P4 avec P1 plus une différence (2 K par défaut), dans le groupe et les organes de commande. Ensuite P4 n’est plus touché, seuls les organes de commande reçoivent les changements du groupe.
- **Basculement (sans FALMOT) :** dans les pièces avec « Write to thermostats », l’intégration met le groupe et les organes de commande en rafraîchissement (paramètre HEATING_COOLING) et active P4. Retour au chauffage de même.
- **Limite basse :** point de rosée de la pièce + 3 K (modifiable sous **Configurer**).
- **En miroir :** l’absence relève des valeurs d’abaissement, le signal du gestionnaire d’énergie abaisse (fixe ou par paliers, jusqu’à la limite du point de rosée). Fenêtre ouverte, vacances et « loin » coupent pratiquement le rafraîchissement (aussi chaud que permis).
- Les pièces dont l’interrupteur « Cooling » est désactivé restent en chauffage et affichent « Cooling off ».

## Humidité

À partir de quelle humidité relative une pièce est trop humide (65 % par défaut) et quelle température elle garde alors au minimum (18 °C par défaut) se règle sous **Configurer**, aussi différemment par pièce. La température minimale s’applique en chauffage, même en absence, mais seulement si la pièce est à moins de 20 °C (réglable) **et** si le point de rosée extérieur est plus bas que dans la pièce. Sinon chauffer contre l’humidité ne sert à rien. Elle ne s’applique pas fenêtre ouverte.

**Point de rosée extérieur :** sous **Configurer**, choisir un capteur de point de rosée ou une entité météo (`weather.*`). Avec une entité météo, son attribut `dew_point` est utilisé (Met.no le fournit), sinon le point de rosée est calculé à partir de la température et de l’humidité. Sans choix, l’intégration prend automatiquement la première entité météo avec point de rosée, normalement celle de Met.no fournie avec chaque Home Assistant. Un capteur sur place est plus précis que la valeur modélisée du service météo. Sans capteur ni entité météo adaptée, température minimale et aération restent désactivées.

Pour la ventilation, les déshumidificateurs et les fenêtres, il n’y a que des **recommandations** par pièce, sous forme de capteurs binaires sur l’appareil de la pièce :

- **Dehumidifying recommended** (déshumidifier recommandé) est actif tant que la pièce est trop humide, et s’éteint quand l’humidité est 5 % sous le seuil.
- **Airing recommended** (aérer recommandé) de même, mais seulement si le point de rosée extérieur est plus bas que dans la pièce.

Attributs : humidité, seuil et si l’air est plus sec dehors. La suite revient à votre propre automatisation.

## Ouverture des vannes

L’ouverture des vannes d’une pièce est lue à trois sources, qui peuvent différer :

- **Groupe de chauffage :** capteur « Valve opening » du groupe dans Homematic IP Local.
- **Module de chauffage au sol (HmIPW-FALMOT) :** « Level » par canal. Les canaux de la pièce sont dans les liaisons directes de la CCU (canal → thermostat), lues au démarrage puis toutes les 6 heures, en lecture seule.
- **Tête thermostatique (eTRV) :** capteur « Valve opening » de l’appareil.

Affichage :

- **Un seul appareil de vanne** dans la pièce (un FALMOT avec un ou plusieurs canaux, ou une tête) : seulement la plus grande valeur, en tête de la vue de pièce et sur la tuile. Si le FALMOT a plusieurs canaux pour la pièce, ils figurent sous « Sensors and dew point ».
- **Plusieurs appareils** (par ex. FALMOT et tête, ou deux têtes) : « Valve (max.) » en tête, et sous « Sensors and dew point » chaque source séparément avec groupe, appareil et canaux.

Chaque pièce a en outre le capteur **Valve opening** (plus grande valeur, attribut `sources` avec toutes les sources).

Homematic IP Local crée les capteurs de vanne des groupes et des têtes **désactivés**. Si l’intégration trouve dans la pièce des capteurs de vanne désactivés qui fourniraient des valeurs, la carte les cite sous « Sensors and dew point », même si d’autres sources fournissent des valeurs, pour que vous puissiez les activer. Le capteur d’un groupe ne compte que si la pièce a une tête thermostatique ; avec un FALMOT seul, le groupe ne fournit pas de valeur. Après activation, les valeurs apparaissent sans recharger l’intégration.

## Entité climat par pièce

Chaque pièce a sa propre entité climat sur son appareil « HMIP <pièce> ». Un appui ouvre la fenêtre de thermostat de Home Assistant avec anneau, consigne − / + et mode.

- **Actuel :** température et humidité des sondes de la pièce, comme sur la carte.
- **Consigne :** ce que l’intégration veut pour la pièce. Si elle n’écrit pas dans la pièce, la consigne du groupe de chauffage.
- **Chauffe/rafraîchit/repos :** d’après l’ouverture des vannes, sans valeur de vanne du groupe.
- **Changer la consigne :** comme un changement manuel sur la carte, avec les mêmes conditions de fin (heures, point de commutation, absence). Si l’intégration n’a pas le droit d’écrire dans la pièce, la valeur va directement au groupe de chauffage, comme dans l’application HmIP.
- **Modes :** *Auto* = programme, un changement manuel ou une fête se termine. *Chauffage* (en rafraîchissement *Froid*) garde la consigne actuelle. *Arrêt* éteint le groupe de chauffage.
- **Préréglage :** seulement *Boost*, transmis au groupe. L’intégration bascule elle-même les programmes hebdomadaires.
- Attributs : `reason` (raison), `until` (jusqu’à), `device_target` (consigne du groupe), `writing`.

**Hide HmIP thermostats** (interrupteur, actif au départ) : les groupes de chauffage et thermostats des pièces sont masqués dans Home Assistant (absents du tableau de bord automatique par zone) et ne sont plus proposés à Assist, Alexa et Google. Chaque zone n’a ainsi que l’entité climat de la pièce. Seul ce que l’intégration a elle-même changé est modifié : un thermostat que vous avez masqué ou non exposé vous-même reste ainsi. Désactiver l’interrupteur ou supprimer l’intégration annule tout. L’intégration continue de lire et d’écrire les thermostats.

## Écrire l’offset

La proposition d’offset (sondes de la pièce contre thermostat de régulation, médiane sur 30 minutes) est écrite quand vous activez **Write offset** dans la pièce. Règles :

- seulement par pas de 0,5 K, entre −3,5 et +3,5 K
- au plus toutes les 6 heures et seulement à partir de 0,5 K d’écart
- pas si les sondes varient de plus de 1,5 K en 30 minutes (cuisine, soleil)
- est écrit `TEMPERATURE_OFFSET` dans le jeu de paramètres MASTER, canal 1. L’intégration vérifie d’abord que le paramètre existe.
- En butée, un avis apparaît : la sonde est alors probablement mal placée.

L’interrupteur est désactivé au départ, pour ne pas écraser sans demander des offsets existants (par ex. E 2 +1,5 K).

## Recommandation de volets

Pour les pièces où vous saisissez des **fenêtres**, il existe le capteur « Blinds recommendation » avec `open`, `closed` ou `shade` (ouvert, fermé, ombrage) et une raison. Ce n’est qu’une recommandation, votre automatisme de volets décide lui-même.

- Les fenêtres se saisissent sous **Change room → Windows** : d’abord les contacts de fenêtre, puis pour chaque fenêtre nom, contacts et volets (plusieurs contacts par fenêtre, par ex. basculée et ouverte, et un volet pour plusieurs fenêtres sont possibles), orientation (nord 0°, est 90°, sud 180°, ouest 270°), inclinaison (90° vertical, moins pour les fenêtres de toit, par ex. 35°) et vitrage. Une nouvelle fenêtre reprend le dernier vitrage choisi. On peut aussi y retirer des fenêtres. Ne saisir que les fenêtres avec volet : la liste ne sert qu’à la recommandation de volets, le chauffage ne l’utilise pas. Les fenêtres sans volet n’ont pas besoin d’être saisies ; pour l’abaissement fenêtre ouverte, leur contact suffit. Pour les fenêtres de cave, masquées ou toujours à l’ombre, désactiver « The sun reaches the window » : seule la perte de chaleur compte alors, et la recommandation est « fermer le volet par temps froid ».
- **Proposer des fenêtres :** s’il y a des contacts de fenêtre ou des volets dans la zone de la pièce, la boîte de dialogue en propose des fenêtres. Les mots typiques sont retirés des noms (volet, store, contact, capteur, ouvert, basculé, commande …, aussi en allemand, anglais, néerlandais, italien et espagnol), ainsi que le nom de la pièce, la zone et le code. Contact et volet d’une même fenêtre sont réunis en une proposition, même si les noms ne sont que proches (« Terrasse » et « Porte terrasse »). Les fenêtres déjà saisies ne sont pas reproposées. Vos propres mots à retirer se saisissent sous **Configurer**, séparés par des virgules (par ex. `Moteur, Somfy, RDC`).
- Chaque fenêtre peut avoir un nom. Le capteur s’appelle alors « Blinds recommendation <nom> ».
- Les pièces dont les orientations sont encore saisies en texte (`180, 225/35`) continuent à calculer comme avant. À la prochaine modification des fenêtres, le texte devient la liste.
- Le soleil sur une fenêtre se déduit de la hauteur et de la direction du soleil (`sun.sun`) et de l’orientation de la fenêtre.
- Sous **Configurer**, on peut choisir un capteur de rayonnement. En dessous de 200 W/m² (réglable), le soleil ne compte pas.

| Situation | Recommandation |
|---|---|
| Nuit, ou plus sombre que le seuil d’obscurité | fermé |
| La pièce a besoin de chaleur, soleil ou lumière du ciel apportent plus que la fenêtre ne perd | ouvert |
| La pièce a besoin de chaleur, la fenêtre perd plus | fermé (de jour ou quand il fait clair seulement si elle perd au moins 20 W/m² de plus) |
| Soleil sur la fenêtre, pièce au moins 0,5 K au-dessus de la consigne, ou rafraîchissement | ombrage |
| Pas de soleil, pièce assez chaude | ouvert |

**Par fenêtre et pour la pièce :** avec plusieurs fenêtres, il y a en plus un capteur par fenêtre (« Blinds recommendation window 1 (180) »). Le capteur de la pièce résume : ombrage dès qu’une fenêtre en a besoin, ouvert dès qu’une apporte plus qu’elle ne perd, fermé seulement si toutes sont fermées.

**Pondération et hystérésis :**

- La nuit ou plus sombre que « sombre sous » (10 W/m² par défaut) plutôt fermé, le jour ou plus clair que « clair au-dessus » (60 W/m² par défaut) plutôt ouvert. La luminosité vient d’un capteur propre (par ex. lux, régler alors les seuils en lux) ou du capteur de rayonnement. Entre les deux seuils, l’état reste inchangé.
- Un changement selon le bilan thermique demande 5 W/m² d’avance.
- Une nouvelle recommandation n’est affichée qu’après 15 minutes de validité. L’attribut « Changes soon to » l’annonce avant.

**Bilan thermique par m² de fenêtre :** la surface s’annule, le cadre est négligé. Gain = soleil sur la fenêtre × facteur g, perte = coefficient U × (intérieur − extérieur). Le soleil direct est estimé à partir du rayonnement mesuré à l’horizontale, de la hauteur du soleil et de l’angle d’incidence (900 W/m² au plus). Par temps couvert ou sans soleil sur la fenêtre, seule la lumière du ciel compte (une fenêtre verticale voit la moitié du ciel). Le vitrage se choisit par fenêtre ; sous **Configurer** se trouve la valeur par défaut pour les fenêtres sans réglage propre :

| Fenêtre | Coefficient U | Facteur g |
|---|---|---|
| Simple vitrage | 5,8 | 0,85 |
| Double fenêtre ou fenêtre couplée | 2,5 | 0,75 |
| Ancien double vitrage (avant 1995 environ) | 2,8 | 0,75 |
| Double vitrage isolant (par défaut) | 1,1 | 0,60 |
| Triple vitrage isolant | 0,6 | 0,50 |
| Vitrage de contrôle solaire, double | 1,1 | 0,35 |
| Vitrage de contrôle solaire, triple | 0,6 | 0,30 |

Par ciel clair, le verre rayonne en plus de la chaleur vers le ciel froid, par nuages ou brouillard à peine. Pour cela, jusqu’à 0,5 W/m²K s’ajoutent au coefficient U, pondérés par la part du ciel que voit la fenêtre (à plat toute, verticale la moitié, fenêtre de toit entre les deux) et par la part dégagée du ciel. La nébulosité vient de l’entité météo (`cloud_coverage`, par ex. Met.no), sans elle 50 % sont supposés. Un intercalaire à bord chaud n’agit qu’au bord du verre et modifie le bilan d’environ 0,1 W/m²K, il n’est pas pris en compte à part.

La température extérieure vient d’un capteur ou d’une entité météo, sans choix de la première entité météo (par ex. Met.no). Sans rayonnement ni température extérieure, la règle simple s’applique : soleil sur la fenêtre signifie ouvert. La lumière du jour n’est pas évaluée, seulement la chaleur. Gain et perte sont des attributs du capteur.

### Fenêtres et type de chauffage depuis Room Properties

Si l’intégration [Room Properties](https://github.com/themicro1/HA-Room-Properties) est configurée et chargée, les fenêtres d’une pièce viennent de là, de toutes les zones de la pièce : sa zone et les **autres zones** (Modifier la pièce → Général, p. ex. cuisine, salle à manger et séjour d’un espace ouvert). Le dialogue des fenêtres les affiche seulement, avec la mention « Géré dans Room Properties ». Les modifications arrivent tout de suite et la recommandation de volets est recalculée ; si le nombre ou les noms des fenêtres changent, l’intégration se recharge. Le **type de chauffage** vient aussi de là ; le champ n’apparaît alors plus sous « Général », la valeur propre reste enregistrée.

La configuration, les réglages globaux et le dialogue des fenêtres indiquent si Room Properties manque (avec un lien pour l’installer), doit seulement être configuré ou est déjà utilisé. Room Properties 0.2.0 ou plus récent est nécessaire ; une version plus ancienne est signalée. Si son interface change plus tard, un avertissement est journalisé au démarrage puis une fois par jour. Si elle ne convient plus à cette version, les dernières fenêtres reçues et le type de chauffage propre s’appliquent jusqu’à la mise à jour de HA HMIP Thermostate.

À partir de la version 0.3.0, Room Properties reprend lui-même les nouvelles fenêtres sans ambiguïté si cette option y est activée (par défaut). Les autres ne sont d’abord que des suggestions ; tu les reprends dans son panneau sous **Suggestions**. Tant qu’une pièce n’y a pas de fenêtre, ou que les fenêtres y sont désactivées, sa propre liste s’applique et peut être modifiée ici.

Si tu donnes un nom à une fenêtre dans Room Properties, la liste de fenêtres propre de la pièce le reprend d’elle-même. La fenêtre est reconnue aux contacts et volets communs, à défaut à l’orientation et à l’inclinaison ; en cas d’ambiguïté, le nom reste inchangé.

Pour le reste, la liste de fenêtres propre reste inchangée. Elle s’applique de nouveau dès que Room Properties n’est plus configuré. Tant qu’il est configuré mais pas encore chargé (p. ex. au démarrage), les dernières fenêtres reçues s’appliquent. Si Room Properties est supprimé, une réparation propose de reprendre ces fenêtres dans les pièces ; elles ne sont écrasées qu’après ta confirmation.

## Actions

`set_override`, `clear_override`, `start_party` et `stop_party`, chacune avec l’appareil de la pièce. `export_watchdog_script` renvoie le programme du chien de garde pour la CCU.

## Cartes

**Marquage :** chaque tuile de pièce, la carte de pièce et l’en-tête de la vue de pièce sont discrètement marqués.

| Cadre | Signification |
|---|---|
| discret | consigne comme au programme |
| bleu | abaissé (travail/école, tout le monde absent, loin, vacances …) |
| orange | relevé (gestionnaire d’énergie plus chaud, préchauffage, protection contre l’humidité …) |
| violet | manuel, forcé ou fête |
| turquoise | fenêtre ouverte |
| rouge pointillé | panne : pas de valeurs, pas de programme hebdomadaire, éteint sur l’appareil |

Abaissé et relevé comparent consigne et programme, en rafraîchissement avec P4.

| Fond | Signification |
|---|---|
| orange vif | chauffe fort : vanne à partir de 60 % |
| orange clair | chauffe : vanne à partir de 5 % |
| neutre | ne fait rien |
| bleu clair | rafraîchit : vanne à partir de 5 % |
| bleu vif | rafraîchit fort : vanne à partir de 60 % |

Sans valeur de vanne, c’est l’écart entre température de la pièce et consigne qui compte : à partir de 0,3 K « chauffe » (ou « rafraîchit »), à partir de 1,5 K « fort ». L’état est aussi écrit en texte sur la carte, et une barre en bas montre la plus grande valeur de vanne.

### Carte de pièce

![Choix du mode sur la carte de pièce](docs/images/raumkarte-modus.png)

**Changer la consigne :** avec − et +, en déplaçant le triangle ou avec les flèches du clavier. C’est une modification manuelle avec les conditions de fin de la pièce. − et + sont envoyés 1,5 seconde après le dernier appui. Si la consigne est remise sur la valeur de l’automatique, l’automatique s’applique de nouveau.

**Mode :** un appui sur « Automatic », ou sur le symbole de la carte compacte.

| Mode | Effet | Fin |
|---|---|---|
| Automatic | programme, présence, gestionnaire d’énergie et tout le reste | – |
| Heating, Cooling | maintient la consigne, sans programme. Seul ce que fait l’installation en ce moment est possible. | jusqu’à révocation, ou quand l’installation passe du chauffage au rafraîchissement ou inversement |
| Off | éteint le groupe de chauffage | jusqu’à révocation |
| Warmer, Colder | +2 K ou −2 K | après 3 heures, plus tôt au prochain changement du programme |
| Away | tout de suite l’abaissement « tout le monde absent », sans délai | dès que quelqu’un de cette pièce arrive ou part. Sans personnes, jusqu’à révocation |
| Party | sa propre température | après la durée choisie |
| Vacation | température de vacances, pour toute la maison ou seulement cette pièce | de … à … avec l’heure, aussi à l’avance |

**Durée restante et retour :** tant que quelque chose est limité dans le temps, la carte indique pour combien de temps encore. La flèche dans l’anneau y met fin tout de suite. Elle revient d’un pas : si la consigne a été changée pendant une fête, la fête reprend. Pendant des vacances de toute la maison, elle ne libère que cette pièce. Des vacances par l’interrupteur ou le calendrier ne se terminent que par ceux-ci.

**Détails (diamant) :** température ressentie, point de rosée, humidité absolue, la chaîne de calcul, les dernières modifications manuelles, personnes, fenêtres et la recommandation de volets. Les modifications indiquent l’utilisateur de Home Assistant ou l’appareil. Si seul le groupe de chauffage signale la modification, c’est le groupe qui est nommé.

**Réglages (roue dentée, administrateurs seulement) :** programme hebdomadaire, durée des modifications manuelles, type de chauffage, limites, offset, « Presence and setback » (sans personnes), « Raise and comfort » et les interrupteurs de la pièce. Les champs vides montrent la valeur par défaut en pointillé et en italique, les valeurs propres ont un cadre bleu, le × les réinitialise. Capteurs, fenêtres et personnes restent sous « Change room ». Dans la vue de pièce aussi, seuls les administrateurs modifient le programme, les interrupteurs et les réglages.

**Historique :** Un clic sur une zone libre de la carte de pièce ou sur l’en-tête de la vue de pièce ouvre une fenêtre avec la consigne, la température actuelle et l’ouverture de vanne des dernières 24 heures, 3 ou 7 jours. La température en °C est à gauche, l’ouverture de vanne en % à droite. La souris, le doigt ou les flèches du clavier donnent les valeurs à chaque instant. Dans la carte de la maison, un clic sur une tuile ouvre toujours la vue de pièce, où se trouve le bouton « History ».

![Fenêtre avec l’historique de la consigne, de la température et de l’ouverture de vanne](docs/images/verlauf.png)

Les valeurs viennent de l’enregistreur (Recorder) de Home Assistant, des capteurs de consigne et d’ouverture de vanne de la pièce. L’historique ne remonte donc pas plus loin que l’enregistrement de Home Assistant (normalement 10 jours). Si les capteurs sont exclus de l’enregistrement ou désactivés, leur courbe manque. La consigne est la valeur calculée par l’intégration, comme sur la carte.

**Modifier le programme hebdomadaire :** sous « Schedule », appuyer sur un jour. Pour chaque période, on peut changer la fin (pas de 5 minutes) et la température, diviser ou supprimer des périodes (13 par jour au plus) et copier le jour sur d’autres jours. « Save to the CCU » écrit tout le programme dans le groupe et ses organes de commande, même si « Write to thermostats » est désactivé : c’est un changement explicite de votre part. L’intégration recalcule ensuite P2 et P3 comme d’habitude. Dans les pièces avec l’interrupteur « Cooling », il y a les onglets P1 et P4 et le bouton **P1 → P4 avec différence …** : choisir la différence par pas de 0,5 K, regarder l’aperçu du jour, puis « Overwrite P4 ». Chaque enregistrement génère beaucoup de trafic radio (duty cycle), n’enregistrer donc qu’à bon escient.

**Page de l’appareil dans Home Assistant :** les interrupteurs rarement utilisés sont sous « Configuration », le point de rosée sous « Diagnostic ». Les deux sont repliés sur la page de l’appareil et n’apparaissent pas en tuile dans le tableau de bord automatique par zone. Restent devant : Automatic, Temperature raise, Target, Reason, Valve opening et les recommandations.

## Interrupteurs

| Interrupteur | Au départ | Signification |
|---|---|---|
| Active | actif | interrupteur principal |
| Display only | actif | rien n’est écrit |
| Vacation | inactif | toutes les pièces reçoivent la température de vacances |
| Automatic (par pièce) | actif | la pièce participe |
| Consider absence (par pièce) | actif | inactif : la pièce n’est pas abaissée en cas d’absence. Un abaissement isolé se désactive avec 0 K. |
| Cooling (par pièce) | actif | la pièce participe au rafraîchissement |
| Humidity protection (par pièce) | actif | température minimale et appareils contre l’humidité |
| Write offset (par pièce, seulement avec thermostat de régulation) | inactif | écrit la proposition d’offset sur le thermostat de régulation |
| Hide HmIP thermostats | actif | masquer groupes et thermostats des pièces et ne pas les proposer aux assistants vocaux, annulé en désactivant |
| Watchdog heartbeat | inactif | signale à la CCU toutes les 2 minutes que Home Assistant fonctionne |
| Write to thermostats (par pièce) | inactif | écrire profils, profil actif et consignes de la pièce |
| Panel sync (par pièce) | inactif | synchroniser consigne, mode et boost entre groupe et organes de commande |

La synchronisation n’écrit que si « Display only » est désactivé et Active, Automatic et Panel sync sont activés. Désactiver d’abord votre propre automatisation qui fait la même chose, sinon les deux écrivent.

## Ce qui est écrit

Seulement pour les pièces avec « Write to thermostats », tant que Active et Automatic sont activés, « Display only » désactivé et en chauffage.

1. **Programmes hebdomadaires.** P1 reste votre programme normal et n’est que lu. P2 (travail/école) et P3 (tout le monde absent) en sont calculés et écrits dans le groupe ; les organes de commande reçoivent en plus le P1 du groupe. Seuls les thermostats Homematic IP reçoivent des programmes hebdomadaires. On n’écrit que si quelque chose a changé. Ne pas modifier P2 et P3 dans la CCU, ils sont écrasés.
2. **Profil actif.** P1, P2 ou P3 selon la présence, dans le groupe et les organes de commande.
3. **Retour en automatique** quand un changement manuel ou la fête est terminé.
4. **Consignes temporaires** pour tout ce qui n’est pas un profil : forçage, fête, fenêtre, vacances, loin, préchauffage et relèvement. HmIP garde une telle valeur jusqu’au prochain point de commutation, puis l’intégration la remet. Juste avant un point de commutation elle attend, pour ne pas devancer la CCU.

Chaque valeur est écrite au plus toutes les 20 secondes (un changement plus récent suit ensuite) et seulement à partir de 0,5 K d’écart. Les changements de l’intégration elle-même ne comptent pas comme forçage manuel. En rafraîchissement, l’intégration n’écrit rien. Un jour férié, la CCU commute toujours comme en semaine ; l’intégration remet ensuite la consigne du jour férié.

## Chien de garde dans la CCU

Si Home Assistant tombe en panne, les abaissements ou consignes temporaires resteraient en place. Le chien de garde remet alors tous les groupes et organes de commande sur P1 et en automatique.

1. Créer deux variables système dans la CCU : `HMIP_Thermostate_Heartbeat` (nombre) et `HMIP_Thermostate_Watchdog` (valeur logique).
2. Dans Home Assistant, sous Outils de développement → Actions, exécuter `ha_hmip_thermostate.export_watchdog_script` et copier le script.
3. Dans la CCU, créer un programme : condition minuterie chaque minute, action « script » avec le texte copié.
4. Dans Home Assistant, activer l’interrupteur « Watchdog heartbeat ».

Sans battement de cœur, le chien de garde agit après 10 minutes (modifiable sous **Configurer**, puis régénérer le script). Quand Home Assistant revient, un avis apparaît et l’intégration rétablit le bon état. Si les variables système manquent ou si le battement échoue, Home Assistant signale « Watchdog not working ».

## Traductions

Les textes de l’interface se trouvent dans `translations/<langue>.json`, ceux de la carte en haut de `www/hmip-thermostate-card.js`. Pour une nouvelle langue, compléter les deux. Les textes manquants apparaissent en anglais.

## Développement

```
pip install -r requirements_test.txt
python -m pytest tests
```

La chaîne de calcul se trouve dans `core/`, sans dépendance à Home Assistant.

**Publier une version :** augmenter la version dans `manifest.json` et `const.py` puis fusionner. Lancer ensuite **Actions → Release → Run workflow**. Le tag s’appelle `v<version>`, le titre est libre. Pour un état intermédiaire, cocher « pre-release » ou choisir une version avec des lettres (`0.14.1b1`) ; elle est toujours publiée comme préversion.
