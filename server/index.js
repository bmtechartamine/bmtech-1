// Serveur MusicSurprise : questionnaire -> paroles (Claude) -> musique -> extrait gratuit -> paiement Stripe -> chanson complète
import express from "express";
import fs from "node:fs/promises";
import Stripe from "stripe";
import * as store from "./store.js";
import { writeLyrics } from "./lyrics.js";
import { makeSong } from "./music.js";
import { sendPreview, sendFull } from "./mail.js";

const PORT = Number(process.env.PORT || 3000);
const SITE = (process.env.SITE_URL || `http://localhost:${PORT}`).replace(/\/$/, "");
const PRICE_CENTS = Number(process.env.PRICE_CENTS || 1899);
const PREVIEW_RATIO = Number(process.env.PREVIEW_RATIO || 0.35);
const stripe = process.env.STRIPE_SECRET_KEY ? new Stripe(process.env.STRIPE_SECRET_KEY) : null;

const app = express();
app.set("trust proxy", 1);

/* ---------- Webhook Stripe (corps brut, avant express.json) ---------- */
app.post("/api/stripe/webhook", express.raw({ type: "application/json" }), async (req, res) => {
  if (!stripe) return res.sendStatus(503);
  let event;
  try {
    event = stripe.webhooks.constructEvent(req.body, req.headers["stripe-signature"], process.env.STRIPE_WEBHOOK_SECRET);
  } catch (e) {
    return res.status(400).send(`Signature invalide : ${e.message}`);
  }
  if (event.type === "checkout.session.completed" && event.data.object.payment_status === "paid") {
    await markPaid(event.data.object.metadata?.songId, event.data.object.id).catch(console.error);
  }
  res.json({ received: true });
});

app.use(express.json({ limit: "20kb" }));
app.use(express.static("public", { extensions: ["html"] }));

/* ---------- Limite : 5 créations par heure et par adresse IP ---------- */
const hits = new Map();
function limited(ip) {
  const now = Date.now(), list = (hits.get(ip) || []).filter((t) => now - t < 3600e3);
  list.push(now); hits.set(ip, list);
  return list.length > Number(process.env.MAX_PER_HOUR || 5);
}

const clean = (v, max) => String(v ?? "").trim().slice(0, max);
const publicSong = (s, full) => ({
  id: s.id, status: s.status, error: s.status === "error" ? "La création a échoué. Réessaie ou contacte-nous." : undefined,
  name: s.q.name, occasion: s.q.occasion, title: s.title, lyrics: s.lyrics,
  paid: s.paid, price: PRICE_CENTS / 100,
  audio: s.status === "ready" ? (full ? `/api/songs/${s.id}/full.mp3?token=${s.token}` : `/api/songs/${s.id}/preview.mp3`) : null,
  download: full,
});

/* ---------- 1. Créer une chanson ---------- */
app.post("/api/songs", async (req, res) => {
  const b = req.body || {};
  const q = {
    occasion: clean(b.occasion, 40), name: clean(b.name, 60), relation: clean(b.relation, 80),
    memories: clean(b.memories, 2000), emotion: clean(b.emotion, 40), style: clean(b.style, 40), voice: clean(b.voice, 40),
  };
  const email = clean(b.email, 200);
  if (!q.occasion || !q.name || q.memories.length < 15 || !/^\S+@\S+\.\S+$/.test(email))
    return res.status(400).json({ error: "Questionnaire incomplet." });
  if (limited(req.ip)) return res.status(429).json({ error: "Trop de demandes. Réessaie dans une heure." });

  const song = await store.save({ id: store.newId(), status: "writing", q, email, paid: false, createdAt: new Date().toISOString() });
  res.status(201).json({ id: song.id });
  produce(song.id); // en arrière-plan
});

async function produce(id) {
  try {
    const s = await store.get(id);
    const words = await writeLyrics(s.q);
    await store.update(id, { status: "composing", title: words.title, lyrics: words.lyrics, styleprompt: words.style });
    const audio = await makeSong(words);
    await fs.writeFile(store.audioPath(id), audio);
    const done = await store.update(id, { status: "ready" });
    await sendPreview(done, `${SITE}/chanson?id=${id}`).catch(console.error);
  } catch (e) {
    console.error(`Chanson ${id} :`, e);
    await store.update(id, { status: "error", errorDetail: String(e.message || e) }).catch(() => {});
  }
}

/* ---------- 2. Suivre / afficher ---------- */
app.get("/api/songs/:id", async (req, res) => {
  const s = await store.get(req.params.id).catch(() => null);
  if (!s) return res.status(404).json({ error: "Chanson introuvable." });
  res.json(publicSong(s, s.paid && req.query.token === s.token));
});

/* ---------- 3. Extrait gratuit (début du fichier) et chanson complète ---------- */
app.get("/api/songs/:id/preview.mp3", async (req, res) => {
  const s = await store.get(req.params.id).catch(() => null);
  if (!s || s.status !== "ready") return res.sendStatus(404);
  const buf = await fs.readFile(store.audioPath(s.id));
  res.type("audio/mpeg").set("Cache-Control", "private, max-age=3600").send(buf.subarray(0, Math.floor(buf.length * PREVIEW_RATIO)));
});

app.get("/api/songs/:id/full.mp3", async (req, res) => {
  const s = await store.get(req.params.id).catch(() => null);
  if (!s || !s.paid || req.query.token !== s.token) return res.sendStatus(403);
  const name = `${s.title || "chanson"}.mp3`.replace(/[^\w .-]/g, "");
  if (req.query.dl) res.attachment(name);
  res.type("audio/mpeg").sendFile(store.audioPath(s.id), { root: process.cwd() });
});

/* ---------- 4. Paiement ---------- */
app.post("/api/songs/:id/checkout", async (req, res) => {
  const s = await store.get(req.params.id).catch(() => null);
  if (!s || s.status !== "ready") return res.status(404).json({ error: "Chanson introuvable." });
  if (s.paid) return res.json({ url: `${SITE}/chanson?id=${s.id}&token=${s.token}` });
  if (!stripe) return res.status(503).json({ error: "Le paiement n'est pas encore configuré." });
  const session = await stripe.checkout.sessions.create({
    mode: "payment",
    customer_email: s.email,
    line_items: [{ quantity: 1, price_data: { currency: "eur", unit_amount: PRICE_CENTS, product_data: { name: `Chanson personnalisée « ${s.title} »` } } }],
    metadata: { songId: s.id },
    success_url: `${SITE}/chanson?id=${s.id}&session_id={CHECKOUT_SESSION_ID}`,
    cancel_url: `${SITE}/chanson?id=${s.id}`,
  });
  await store.update(s.id, { checkoutId: session.id });
  res.json({ url: session.url });
});

// Au retour de Stripe : on vérifie la session pour débloquer tout de suite, sans attendre le webhook.
app.get("/api/songs/:id/confirm", async (req, res) => {
  const s = await store.get(req.params.id).catch(() => null);
  if (!s || !stripe) return res.sendStatus(404);
  const session = await stripe.checkout.sessions.retrieve(String(req.query.session_id || ""));
  if (session.metadata?.songId !== s.id || session.payment_status !== "paid") return res.status(402).json({ paid: false });
  const paid = await markPaid(s.id, session.id);
  res.json({ paid: true, token: paid.token });
});

async function markPaid(id, sessionId) {
  const s = await store.get(id);
  if (!s) throw new Error(`paiement pour une chanson inconnue : ${id}`);
  if (s.paid) return s;
  const done = await store.update(id, { paid: true, token: store.newToken(), paidAt: new Date().toISOString(), checkoutId: sessionId });
  await sendFull(done, `${SITE}/chanson?id=${id}&token=${done.token}`).catch(console.error);
  return done;
}

app.listen(PORT, () => console.log(`MusicSurprise sur ${SITE} (musique : ${process.env.MUSIC_PROVIDER || "mock"}, paiement : ${stripe ? "Stripe" : "non configuré"})`));
