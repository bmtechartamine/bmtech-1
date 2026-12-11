// Génère l'audio de la chanson. Le fournisseur se choisit avec MUSIC_PROVIDER.
//  - "elevenlabs" : API Music d'ElevenLabs (usage commercial autorisé selon leur offre)
//  - "mock"       : renvoie un fichier MP3 d'exemple (sample.mp3) pour tester le site sans frais
import fs from "node:fs/promises";

export async function makeSong({ title, lyrics, style }) {
  const provider = process.env.MUSIC_PROVIDER || "mock";
  if (provider === "elevenlabs") return elevenlabs({ title, lyrics, style });
  if (provider === "mock") return fs.readFile(process.env.MOCK_SONG || "server/sample.mp3");
  throw new Error(`MUSIC_PROVIDER inconnu : ${provider}`);
}

async function elevenlabs({ lyrics, style }) {
  const seconds = Number(process.env.SONG_SECONDS || 150);
  const res = await fetch("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128", {
    method: "POST",
    headers: { "xi-api-key": process.env.ELEVENLABS_API_KEY, "content-type": "application/json" },
    body: JSON.stringify({
      prompt: `${style}\nSung in French. Use exactly these lyrics:\n${lyrics}`,
      music_length_ms: seconds * 1000,
    }),
  });
  if (!res.ok) throw new Error(`ElevenLabs ${res.status} : ${(await res.text()).slice(0, 300)}`);
  return Buffer.from(await res.arrayBuffer());
}
