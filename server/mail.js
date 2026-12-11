// Envoi des e-mails (SMTP, par ex. votre boîte Hostinger : smtp.hostinger.com, port 465).
import nodemailer from "nodemailer";

const ready = Boolean(process.env.SMTP_HOST);
const transport = ready
  ? nodemailer.createTransport({
      host: process.env.SMTP_HOST,
      port: Number(process.env.SMTP_PORT || 465),
      secure: Number(process.env.SMTP_PORT || 465) === 465,
      auth: { user: process.env.SMTP_USER, pass: process.env.SMTP_PASS },
    })
  : null;

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

function layout(title, body, link, label) {
  return `<div style="font-family:Arial,sans-serif;background:#faf8f4;padding:32px">
  <div style="max-width:520px;margin:auto;background:#fff;border-radius:16px;padding:32px;color:#1c1a17">
  <h1 style="font-family:Georgia,serif;font-weight:normal;color:#1c1a17">${esc(title)}</h1>
  <p style="line-height:1.6">${body}</p>
  <p style="text-align:center;margin:28px 0"><a href="${link}" style="background:#c9a960;color:#1c1a17;padding:14px 28px;border-radius:999px;text-decoration:none;font-weight:bold">${esc(label)}</a></p>
  <p style="color:#8a7f6a;font-size:13px">MusicSurprise · des chansons sur mesure pour les gens qui comptent</p></div></div>`;
}

async function send(to, subject, html) {
  if (!ready) return console.log(`[mail désactivé] à ${to} : ${subject}`);
  await transport.sendMail({ from: process.env.MAIL_FROM || process.env.SMTP_USER, to, subject, html });
}

export const sendPreview = (song, url) =>
  send(song.email, `Ton extrait pour ${song.q.name} est prêt 🎵`,
    layout(`Ton extrait est prêt`, `La chanson « ${esc(song.title)} » pour ${esc(song.q.name)} t'attend. Écoute l'extrait gratuitement : tu ne paies que si tu l'adores.`, url, "Écouter mon extrait"));

export const sendFull = (song, url) =>
  send(song.email, `Ta chanson « ${song.title} » complète`,
    layout(`Merci, elle est à toi !`, `Voici la chanson complète pour ${esc(song.q.name)}, en qualité studio. Garde ce lien précieusement, il te permet de la réécouter et de la télécharger.`, url, "Écouter et télécharger"));
