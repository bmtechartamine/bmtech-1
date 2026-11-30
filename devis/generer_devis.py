"""Génère les 4 devis standard BMTECH pour une borne de recharge.

Modèle validé par Amine le 30/11/2026 (devis DEV-2026-0174 à 0177).

Exemple :
  python3 devis/generer_devis.py --num 178 --nom "M. Jean Dupont" \
      --rue "Rue de la Gare 12" --ville "4540 Amay" --email jean@exemple.be \
      --ref Amay --phase tri --tva 6 --remise 0 --out /chemin/sortie
"""
import argparse
import datetime
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BLUE = colors.HexColor("#0B4F8A")
LIGHT = colors.HexColor("#E8F0F8")
GREY = colors.HexColor("#999999")
RED = colors.HexColor("#C00000")

# ---------------------------------------------------------------------------
# GRILLE DE PRIX (HTVA, avant remise). Modifier ici si les prix changent.
# ---------------------------------------------------------------------------
CABLE = 200.00
PROTECTIONS = 250.00
COFFRET = 350.00  # coffret dédié quand le tableau du client est plein
MAIN_OEUVRE = 350.00
DEPLACEMENT = 180.00
OPTION_DELESTAGE = 250.00  # option Wallbox / Alfen
BORNE = {"EVSE": 520.00, "Wallbox": 850.00, "Alfen": 1150.00}
# Smappee : prix global fixé à 2 450,00 € TVAC (6 %) = 2 311,32 € HTVA
SMAPPEE_BORNE = 1350.00
SMAPPEE_KIT_DELESTAGE = 280.00
SMAPPEE_INSTALLATION = 681.32


def fmt(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",") + " €"


def P(t, f="Helvetica", s=8.5, l=11, c=colors.black, a=0):
    return Paragraph(t, ParagraphStyle("x", fontName=f, fontSize=s, leading=l, textColor=c, alignment=a))


def offres(phase):
    if phase == "tri":
        kw, elec, cable, prot = ("11 kW triphasée", "3 x 400 V + N, 16 A", "XVB 5G6 mm²",
                                 "disjoncteur 4P 20 A, différentiel 30 mA type A 4P")
    else:
        kw, elec, cable, prot = ("7,4 kW monophasée", "32 A", "XVB 3G6 mm²",
                                 "disjoncteur dédié 40 A, différentiel 30 mA type A")
    slug = "11kW" if phase == "tri" else "7kW"
    commun = [
        (f"Câble d'alimentation {cable} (jusqu'à 10 m), tubage, attaches et raccords compris", CABLE),
        (f"Protections : {prot}, raccordement", PROTECTIONS),
        ("Coffret dédié à la borne : coffret, rail, borniers et raccordement en aval du compteur", COFFRET),
        ("Main-d'œuvre : pose de la borne, tirage du câble, raccordement, essais et mise en service", MAIN_OEUVRE),
        ("Frais de déplacement et de mise en œuvre (petites fournitures, fixations)", DEPLACEMENT),
    ]
    opt = ("Option – Délestage dynamique : compteur / capteurs de courant au tableau ; la borne réduit "
           "automatiquement sa puissance quand d'autres appareils (machine à laver…) consomment")
    return [
        dict(nom=f"EVSE {kw}", offre="Offre 1", slug=f"EVSE_{slug}", option=None,
             note="* La borne EVSE ne dispose pas de la fonction de délestage dynamique. Si cette fonction est "
                  "indispensable, nous vous conseillons l'offre 2, 3 ou 4.",
             lignes=[(f"Borne de recharge EVSE {kw} ({elec}), connecteur Type 2, compatible voiture électrique "
                      "et hybride rechargeable", BORNE["EVSE"])] + commun),
        dict(nom=f"Wallbox Pulsar Plus {kw}", offre="Offre 2", slug=f"Wallbox_{slug}",
             option=opt + " (Wallbox Power Boost)", note=None,
             lignes=[(f"Borne de recharge Wallbox Pulsar Plus {kw} ({elec}), câble Type 2 attaché, connectée "
                      "Wi-Fi / Bluetooth, gestion et suivi via application", BORNE["Wallbox"])] + commun),
        dict(nom=f"Alfen Eve Single Pro-line {kw}", offre="Offre 3", slug=f"Alfen_{slug}",
             option=opt + " (Alfen Active Load Balancing)", note=None,
             lignes=[(f"Borne de recharge Alfen Eve Single Pro-line {kw} ({elec}), compteur certifié MID, "
                      "lecteur de badge RFID, OCPP", BORNE["Alfen"])] + commun),
        dict(nom=f"Smappee EV Wall Home {kw} avec délestage", offre="Offre 4", slug=f"Smappee_{slug}",
             option=None, note="* Délestage dynamique inclus dans cette offre.",
             lignes=[
                 (f"Borne de recharge Smappee EV Wall Home {kw} ({elec}), connecteur Type 2, connectée avec "
                  "application Smappee", SMAPPEE_BORNE),
                 ("Kit de délestage dynamique Smappee Infinity (Smappee Connect + capteurs de courant au "
                  "tableau) : la borne réduit automatiquement sa puissance quand d'autres appareils "
                  "(machine à laver…) consomment", SMAPPEE_KIT_DELESTAGE),
                 (f"Installation complète : câble {cable} (jusqu'à 10 m), protections, coffret dédié à la "
                  "borne, main-d'œuvre, mise en service et déplacement", SMAPPEE_INSTALLATION),
             ]),
    ]


def footer(c, d):
    c.saveState()
    c.setStrokeColor(GREY)
    c.line(18 * mm, 20 * mm, 192 * mm, 20 * mm)
    c.setFont("Helvetica", 6.5)
    c.setFillColor(colors.HexColor("#555555"))
    c.drawString(18 * mm, 16 * mm, "BMTECH SRL  |  Chaussée Roosevelt 158, 4540 Amay  |  TVA BE0745.453.215  |  "
                                   "+32 487 36 77 58  |  www.bm-tech.be")
    c.drawString(18 * mm, 12.5 * mm, "IBAN BE66 3631 9865 6343  |  BIC BBRUBEBB")
    c.drawRightString(192 * mm, 12.5 * mm, "Page 1")
    c.restoreState()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--num", type=int, required=True, help="numéro du 1er devis (ex. 178 -> DEV-2026-0178)")
    ap.add_argument("--nom", required=True)
    ap.add_argument("--rue", required=True)
    ap.add_argument("--ville", required=True, help="code postal + localité")
    ap.add_argument("--email", default="")
    ap.add_argument("--tva-client", default="", help="n° TVA si société")
    ap.add_argument("--ref", required=True, help="réf. client (localité)")
    ap.add_argument("--phase", choices=["mono", "tri"], default="tri")
    ap.add_argument("--tva", type=int, choices=[6, 21], default=6)
    ap.add_argument("--remise", type=float, default=0.0, help="remise en %% sur tous les prix (ex. 10)")
    ap.add_argument("--sans-coffret", action="store_true", help="retirer la ligne coffret (tableau avec place)")
    ap.add_argument("--date", default=datetime.date.today().strftime("%d/%m/%Y"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    k = 1 - a.remise / 100
    year = a.date[-4:]
    nom_fichier = a.nom.split()[-1]
    recap = []
    for i, o in enumerate(offres(a.phase)):
        ref = f"DEV-{year}-{a.num + i:04d}"
        lignes = [(d, round(v * k, 2)) for d, v in o["lignes"]
                  if not (a.sans_coffret and d.startswith("Coffret dédié"))]
        if a.sans_coffret and o["offre"] == "Offre 4":
            lignes = [(d.replace(", coffret dédié à la borne", ""), v - (round(COFFRET * k, 2)
                       if d.startswith("Installation") else 0)) for d, v in lignes]
        ht = round(sum(v for _, v in lignes), 2)
        tva = round(ht * a.tva / 100, 2)
        ttc = round(ht + tva, 2)
        path = os.path.join(a.out, f"{ref}_{nom_fichier}_borne_{o['slug']}.pdf")
        doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=12 * mm,
                                bottomMargin=26 * mm, title=f"Devis {ref}", author="BMTECH SRL")
        left = [P("BMTECH SRL", f="Helvetica-Bold", s=15, l=18, c=BLUE)] + [P(t) for t in [
            "Chaussée Roosevelt 158", "4540 Amay", "TVA BE0745.453.215", "Tél. +32 487 36 77 58",
            "bouchebchoub.amine@gmail.com", "www.bm-tech.be"]]
        cl = [a.nom, a.rue, a.ville] + ([f"TVA {a.tva_client}"] if a.tva_client else []) + \
             ([a.email] if a.email else [])
        right = [P("Client", f="Helvetica-Bold")] + [P(t) for t in cl]
        h = Table([[left, right]], colWidths=[95 * mm, 79 * mm])
        h.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (1, 0), (1, 0), 0.8, BLUE),
                               ("BACKGROUND", (1, 0), (1, 0), LIGHT), ("LEFTPADDING", (0, 0), (0, 0), 0)]))
        st = [h, Spacer(1, 4 * mm), P("DEVIS", f="Helvetica-Bold", s=16, l=19, c=BLUE),
              P(f"Intitulé : Fourniture et installation d'une borne de recharge {o['nom']} – {o['offre']}",
                f="Helvetica-Bold"), Spacer(1, 4 * mm)]
        m = Table([[P("<b>Devis n° :</b>"), P(ref), P("<b>Date :</b>"), P(a.date)],
                   [P("<b>Réf. client :</b>"), P(a.ref), P("<b>Validité :</b>"), P("30 jours")]],
                  colWidths=[25 * mm, 62 * mm, 25 * mm, 62 * mm])
        m.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 0.5, GREY), ("LINEBELOW", (0, -1), (-1, -1), 0.5, GREY),
                               ("TOPPADDING", (0, 0), (-1, -1), 3)]))
        st += [m, Spacer(1, 4 * mm)]
        rows = [[P("<b>Désignation</b>"), P("<b>Quantité</b>", a=1), P("<b>Prix total HTVA</b>", a=1)]] + \
               [[P(d), P("1", a=1), P(fmt(v), a=2)] for d, v in lignes]
        t = Table(rows, colWidths=[118 * mm, 22 * mm, 34 * mm])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), LIGHT), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
                               ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        st += [t, Spacer(1, 2 * mm)]
        notes = ["* Liaison prévue jusqu'à 10 m entre le coffret électrique et la borne ; au-delà, supplément de "
                 "15 € HTVA par mètre.",
                 "* Contrôle de conformité RGIE par un organisme agréé (Socotec) non compris : supplément de "
                 "300 € HTVA.",
                 "* Les travaux de terrassement, carottage de murs épais ou réfection de finitions ne sont pas "
                 "compris."]
        if a.remise:
            notes.insert(0, f"* Remise commerciale de {a.remise:g} % déjà appliquée sur les prix ci-dessus.")
        st += [P(n, s=6.5, l=8.5, c=RED) for n in notes]
        st.append(Spacer(1, 4 * mm))
        tot = Table([[P("Total HTVA"), P(fmt(ht), a=2)], [P(f"TVA {a.tva} %"), P(fmt(tva), a=2)],
                     [P("<b>Total TVAC</b>", c=colors.white), P(f"<b>{fmt(ttc)}</b>", c=colors.white, a=2)]],
                    colWidths=[120 * mm, 54 * mm])
        tot.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.5, GREY), ("LINEBELOW", (0, 0), (-1, 0), 0.4, GREY),
                                 ("BACKGROUND", (0, 2), (-1, 2), BLUE), ("TOPPADDING", (0, 0), (-1, -1), 4),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
        st.append(tot)
        opt_ht = round(OPTION_DELESTAGE * k, 2)
        if o["option"]:
            st.append(Spacer(1, 3 * mm))
            ot = Table([[P("<b>" + o["option"] + "</b>"), P(f"<b>{fmt(opt_ht)} HTVA</b>", a=2)],
                        [P("Non compris dans le total ci-dessus – à cocher si souhaité :  [   ] Oui     [   ] Non",
                           s=7.5), P(f"{fmt(round(opt_ht * (1 + a.tva / 100), 2))} TVAC", a=2, s=7.5)]],
                       colWidths=[130 * mm, 44 * mm])
            ot.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, BLUE), ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
            st.append(ot)
        if o["note"]:
            st += [Spacer(1, 2 * mm), P(o["note"], s=7.5, c=RED if "ne dispose pas" in o["note"] else BLUE)]
        st += [Spacer(1, 5 * mm), P("Conditions de paiement", f="Helvetica-Bold", s=9.5, c=BLUE)]
        cond = [f"• Acompte de 50 % à la commande : <b>{fmt(round(ttc / 2, 2))}</b>",
                f"• Solde de 50 % à la réception des travaux : <b>{fmt(round(ttc - round(ttc / 2, 2), 2))}</b>",
                f"• Paiement sur le compte BE66 3631 9865 6343 (BIC BBRUBEBB) au nom de BMTECH SRL, en mentionnant "
                f"la référence {ref}."]
        if a.tva == 6:
            cond.append("• TVA à 6 % applicable sous réserve des conditions légales (logement privé de plus de "
                        "10 ans) — attestation à fournir par le client.")
        st += [P(c) for c in cond]
        st += [Spacer(1, 6 * mm),
               P("<i>Bon pour accord, date et signature précédées de la mention manuscrite « lu et approuvé » :</i>"),
               Spacer(1, 4 * mm)]
        sg = Table([[P("Pour BMTECH SRL"), P("Le client")], ["", ""],
                    [P("______________________________"), P("______________________________")]],
                   colWidths=[87 * mm, 87 * mm], rowHeights=[None, 10 * mm, None])
        st.append(sg)
        doc.build(st, onFirstPage=footer)
        recap.append((ref, o["nom"], ht, ttc, path))
    for r in recap:
        print(f"{r[0]} | {r[1]} | HTVA {fmt(r[2])} | TVAC {fmt(r[3])} | {r[4]}")


if __name__ == "__main__":
    main()
