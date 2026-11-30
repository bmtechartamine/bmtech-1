# BMTECH SRL – consignes pour Claude

Langue : toujours répondre à Amine en français.

## Demandes de devis « borne de recharge » (procédure validée le 30/11/2026)

Les demandes arrivent dans Gmail (bouchebchoub.amine@gmail.com) avec l'objet
« Nouveau devis BM Tech - Borne de recharge » (formulaire www.bm-tech.be/contact).

1. **Premier contact** : répondre au client pour demander :
   adresse de l'installation, distance tableau ↔ borne (m), monophasé ou triphasé,
   place dans le coffret électrique (+ photo du tableau ouvert), marque souhaitée
   (on travaille avec EVSE ; s'il veut une marque précise, qu'il le dise).
2. **Dès sa réponse** : générer les **4 devis standard** et les envoyer directement
   (en réponse dans le même fil Gmail), sans attendre de validation d'Amine :
   ```
   python3 devis/generer_devis.py --num <prochain n°> --nom "M. Prénom Nom" \
       --rue "<rue n°>" --ville "<CP Localité>" --email <email> --ref <Localité> \
       --phase tri|mono --tva 6|21 [--remise 10] [--sans-coffret] --out <dossier scratchpad>
   ```
   - `--phase tri` = 11 kW triphasé (3x400 V + N) ; `mono` = 7,4 kW.
   - `--tva 6` = particulier, logement > 10 ans ; `21` = société ou logement neuf (ajouter `--tva-client`).
   - `--sans-coffret` seulement si le client a de la place dans son tableau.
   - `--remise 10` ou `15` **uniquement si Amine le demande**.
   - Numéro : chercher dans Gmail le dernier « DEV-2026-0xxx » envoyé et continuer la suite
     (dernier utilisé au 30/11/2026 : DEV-2026-0177).
3. Les devis PDF ne sont **pas** à commiter (données clients) : les générer dans le scratchpad.

### Les 4 offres (prix HTVA sans remise, triphasé avec coffret)
| Offre | Borne | HTVA | TVAC 6 % |
|---|---|---|---|
| 1 | EVSE 11 kW (pas de délestage) | 1 850,00 € | 1 961,00 € |
| 2 | Wallbox Pulsar Plus 11 kW (+ option délestage 250 € HTVA) | 2 180,00 € | 2 310,80 € |
| 3 | Alfen Eve Single Pro-line 11 kW (+ option délestage 250 € HTVA) | 2 480,00 € | 2 628,80 € |
| 4 | Smappee EV Wall Home 11 kW, délestage inclus (recommandée) | 2 311,32 € | 2 450,00 € |

Contrôle RGIE Socotec toujours **non compris** (300 € HTVA). Grille de prix détaillée en haut de
`devis/generer_devis.py`.

### Mail d'envoi (modèle)
Bonjour Monsieur/Madame X, merci pour vos réponses… voici nos quatre propositions (TVA x %) :
liste des 4 offres avec TVAC et HTVA, délestage en option pour 2 et 3, Smappee recommandée
(délestage inclus) ; « Les offres comprennent la fourniture, le câble, les protections, le coffret
dédié, la pose et la mise en service. Le contrôle de conformité RGIE par Socotec n'est pas compris
(supplément de 300 € HTVA). » ; renvoyer le devis choisi signé « lu et approuvé ».
Signature : Amine Bouchebchoub – BMTECH SRL – +32 487 36 77 58
