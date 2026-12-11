// Stockage simple sur disque : data/songs/<id>.json et data/audio/<id>.mp3
import fs from "node:fs/promises";
import path from "node:path";
import crypto from "node:crypto";

const DIR = process.env.DATA_DIR || "data";
const songsDir = path.join(DIR, "songs");
const audioDir = path.join(DIR, "audio");
await fs.mkdir(songsDir, { recursive: true });
await fs.mkdir(audioDir, { recursive: true });

export const newId = () => crypto.randomBytes(12).toString("base64url");
export const newToken = () => crypto.randomBytes(24).toString("base64url");

const file = (id) => {
  if (!/^[\w-]{10,40}$/.test(id)) throw new Error("id invalide");
  return path.join(songsDir, `${id}.json`);
};
export const audioPath = (id) => (file(id), path.join(audioDir, `${id}.mp3`));

export async function get(id) {
  try { return JSON.parse(await fs.readFile(file(id), "utf8")); } catch { return null; }
}
export async function save(song) {
  song.updatedAt = new Date().toISOString();
  await fs.writeFile(file(song.id), JSON.stringify(song, null, 2));
  return song;
}
export async function update(id, patch) {
  const s = await get(id);
  if (!s) throw new Error("chanson introuvable");
  return save(Object.assign(s, patch));
}
