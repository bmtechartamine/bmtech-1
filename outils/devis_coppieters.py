"""Devis diagnostic panneaux solaires – Jean Coppieters."""
from devis_pdf import build

build("/home/user/bmtech-1/devis/DEV-2026-0168_Coppieters_diagnostic_panneaux.pdf", "DEV-2026-0168", "02/12/2026",
      "Analyse et recherche de panne sur installation photovoltaïque",
      [
          ("<b>Forfait journalier – 2 techniciens : diagnostic de l'installation photovoltaïque en toiture</b><br/>"
           "• Accès et intervention en toiture à 2 personnes, avec mise en sécurité<br/>"
           "• Lecture et analyse du code erreur affiché par l'onduleur (panneau déconnecté / défaut de branchement)<br/>"
           "• Démontage des panneaux nécessaires pour accéder au câblage<br/>"
           "• Contrôle de tous les connecteurs (MC4) et du câblage DC ; repérage des connecteurs défectueux ou déconnectés<br/>"
           "• Test individuel de chaque panneau (tension / courant) pour identifier un panneau défectueux<br/>"
           "• Reconnexion et remise en place des panneaux, essais et contrôle du fonctionnement de l'onduleur<br/>"
           "• Compte rendu des constatations au client", 1, 750.00),
          ("Petit matériel utilisé (connecteurs MC4, colliers, gaines, accessoires de fixation)", 1, 50.00),
      ],
      client="M. Jean Coppieters<br/>Rue du Village 188<br/>4520 Huccorgne<br/>jean.coppieterstw@gmail.com",
      ref_label="Chantier :", ref="Rue du Village 188, 4520 Huccorgne",
      notes=[
          "* Le remplacement éventuel de panneaux, de l'onduleur ou d'autres pièces défectueuses n'est pas compris "
          "et fera l'objet d'un devis séparé après diagnostic.",
          "* Intervention sous réserve de conditions météo permettant un accès sécurisé à la toiture.",
      ])
