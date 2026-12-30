"""Devis borne Wallbox Pulsar Pro – Sezgin Erdil (facturation Wavenet)."""
from devis_pdf import build

build("/home/user/bmtech-1/devis/DEV-2026-0169_Erdil_Wallbox_Pulsar_Pro.pdf", "DEV-2026-0169", "30/12/2026",
      "Fourniture et installation d'une borne de recharge Wallbox Pulsar Pro (voiture de société)",
      [
          ("<b>Borne de recharge Wallbox Pulsar Pro</b> – monophasée, réglée à 3,7 kW (16 A), évolutive jusqu'à 7,4 kW (32 A), "
           "prise Type 2, compteur certifié MID, lecteur RFID, connectivité 4G / Wi-Fi, OCPP "
           "(suivi et remboursement des recharges par l'employeur)", 1, 950.00),
          ("<b>Câblage</b> : câble XVB 3G6 mm² du tableau électrique à la borne en façade (jusqu'à 10 m), dimensionné pour 7,4 kW, "
           "tube de protection, fixations, traversée de mur et raccords", 1, 250.00),
          ("<b>Protections au tableau</b> : coffret, disjoncteur dédié 40 A, différentiel 30 mA type A, raccordement", 1, 250.00),
          ("<b>Main-d'œuvre</b> : pose de la borne sur la façade, tirage du câble, raccordement, réglage de la puissance, "
           "essais, mise en service et configuration (application et badge)", 1, 450.00),
          ("<b>Contrôle de conformité RGIE</b> par un organisme agréé, schémas unifilaire et de position compris", 1, 300.00),
          ("<b>Déclaration au gestionnaire de réseau</b> (ORES / RESA) du point de recharge", 1, 75.00),
      ],
      client="M. Sezgin Erdil<br/>[adresse à compléter]<br/>sezginerdil@hotmail.com<br/>"
             "<b>Facturation :</b> Wavenet<br/>[adresse et n° TVA à compléter]",
      ref_label="Chantier :", ref="Domicile de M. Erdil – [adresse à compléter]",
      notes=[
          "* Option recommandée pour passer à 7,4 kW : compteur d'énergie Wallbox pour la gestion dynamique de la puissance "
          "(raccordement 40 A) : 200 € HTVA.",
          "* Le compteur à budget présent doit être remplacé par le gestionnaire de réseau avant la mise en service de la borne "
          "(démarche du client auprès d'ORES / RESA).",
          "* Le passage d'un câble de recharge sur le trottoir relève de la commune : autorisation à demander par le client.",
          "* Devis établi sur photos, sous réserve de visite technique (état du tableau électrique et parcours du câble).",
      ],
      tva_rate=0.21)
