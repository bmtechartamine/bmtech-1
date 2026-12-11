# MusicSurprise

Site de chansons personnalisées à offrir : le client raconte son histoire, reçoit un extrait gratuit, puis paie 18,99 € pour la chanson complète.

## Fonctionnement

1. **Questionnaire** (`public/index.html`) : occasion, prénom, souvenirs, ambiance, e-mail.
2. **Paroles** (`server/lyrics.js`) : écrites en français par l'API Claude à partir des réponses.
3. **Musique** (`server/music.js`) : chanson générée par l'API Music d'ElevenLabs (ou un MP3 d'essai en mode `mock`).
4. **Extrait gratuit** : page `/chanson?id=…` avec le début de la chanson et une partie des paroles ; e-mail envoyé au client.
5. **Paiement** : Stripe Checkout, 18,99 €. Après paiement, la chanson complète, le téléchargement MP3 et un lien cadeau sont débloqués, et un e-mail est envoyé.

## Lancer en local

```bash
npm install
cp .env.example .env      # puis remplir les clés
node --env-file=.env server/index.js
```

Sans aucune clé, `LYRICS_PROVIDER=mock` et `MUSIC_PROVIDER=mock` permettent de tester tout le parcours.

## Mise en ligne

Il faut un hébergement Node.js (Hostinger VPS ou hébergement Node, Render, Railway…) avec un disque persistant pour le dossier `data/`.
Dans Stripe, créez un webhook vers `https://VOTRE-SITE/api/stripe/webhook` sur l'événement `checkout.session.completed`.

## Sécurité

- 5 créations par heure et par adresse IP (`MAX_PER_HOUR`), car chaque chanson coûte des crédits.
- La chanson complète n'est servie qu'avec le jeton remis après paiement.

## État du projet (décembre 2026)

- Site vitrine et parcours client terminés, testables en mode démonstration (aucun frais).
- Serveur prêt : paroles (Claude), musique (ElevenLabs Music), paiement Stripe 18,99 €, e-mails.
- Testé en local en mode `mock`. Pas encore testé avec de vraies clés.
- Chanson d'exemple chantée : `public/exemple.mp3` (générée avec ElevenLabs Music via Higgsfield).

**Prochaines étapes**
1. Choisir l'hébergement Node.js (par ex. VPS Hostinger) et le nom de domaine.
2. Ouvrir les comptes : ElevenLabs (accès API), clé API Claude, Stripe, e-mail d'envoi.
3. Remplir `.env`, mettre en ligne, faire un essai complet (paiement Stripe en mode test).
4. Ouvrir aux clients.
