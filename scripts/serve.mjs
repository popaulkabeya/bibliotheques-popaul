#!/usr/bin/env node
/**
 * serve.mjs — Serveur statique local pour la Bibliothèque Spirituelle.
 * Sans dépendance. Gère les requêtes Range (lecture audio, gros PDF) et les bons types MIME.
 * Usage : node scripts/serve.mjs [port]
 */
import { createServer } from 'node:http';
import { createServer as createHttpsServer } from 'node:https';
import { createReadStream, statSync, readFileSync, existsSync } from 'node:fs';
import { open } from 'node:fs/promises';
import { execFile } from 'node:child_process';
import { X509Certificate } from 'node:crypto';
import { join, resolve, extname, dirname, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { networkInterfaces, homedir } from 'node:os';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.argv[2] || process.env.PORT || 8420);
// HTTPS pour les tablettes : Safari n'active le hors-ligne qu'en connexion sécurisée.
// Certificats créés par scripts/certificat-ipad.sh, hors du dépôt et hors d'iCloud.
const HTTPS_PORT = Number(process.argv[3] || process.env.HTTPS_PORT || 8443);
const TLS = process.env.BIBLIO_TLS_DIR
  || join(homedir(), 'Library', 'Application Support', 'Bibliotheque-Spirituelle', 'tls');
// Nom Bonjour du Mac inscrit dans le certificat (« popaul-macbook-pro.local »). Le routeur change
// l'IP du Mac de temps en temps ; or l'iPad range ses livres téléchargés sous l'adresse exacte
// utilisée. Le passage en HTTPS (/securise) mène donc toujours à ce nom, jamais à l'IP.
let nomSecurise = null;

const MIME = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.webmanifest': 'application/manifest+json; charset=utf-8',
  '.md': 'text/markdown; charset=utf-8', '.txt': 'text/plain; charset=utf-8',
  '.pdf': 'application/pdf', '.epub': 'application/epub+zip',
  '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.ogg': 'audio/ogg',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
  '.svg': 'image/svg+xml', '.webp': 'image/webp', '.ico': 'image/x-icon',
  '.woff2': 'font/woff2', '.woff': 'font/woff',
};

const send = (res, code, body, type = 'text/plain; charset=utf-8') =>
  res.writeHead(code, { 'Content-Type': type }).end(body);

// Le projet vit dans Documents, synchronisé par iCloud Drive : quand le disque se remplit,
// macOS ne garde qu'une coquille vide des fichiers (« dataless »). Lancé par launchd, ce
// serveur n'a pas le droit de les rapatrier en les lisant : la lecture échoue avec EDEADLK
// (errno 11). On demande alors le rapatriement à iCloud et on attend qu'il aboutisse.
const EDEADLK = 11;
const estEnIcloud = (e) => e?.code === 'EDEADLK' || Math.abs(e?.errno ?? 0) === EDEADLK;
const RAPATRIEMENT_MS = 180_000;               // un gros PDF peut demander plusieurs minutes
const rapatriements = new Map();               // fichier → promesse, pour ne demander qu'une fois

async function lisible(file) {
  const fh = await open(file, 'r');
  try { await fh.read(Buffer.alloc(1), 0, 1, 0); } finally { await fh.close(); }
}

function rapatrier(file) {
  if (rapatriements.has(file)) return rapatriements.get(file);
  const attente = (async () => {
    execFile('/usr/bin/brctl', ['download', file], () => {});
    const fin = Date.now() + RAPATRIEMENT_MS;
    while (Date.now() < fin) {
      await new Promise((r) => setTimeout(r, 400));
      try { await lisible(file); return true; } catch (e) { if (!estEnIcloud(e)) throw e; }
    }
    return false;
  })().finally(() => rapatriements.delete(file));
  rapatriements.set(file, attente);
  return attente;
}

/** Vrai quand le fichier est lisible sur le disque, après rapatriement depuis iCloud si besoin. */
async function surLeDisque(file) {
  try { await lisible(file); return true; } catch (e) { if (!estEnIcloud(e)) throw e; }
  return rapatrier(file);
}

// Une erreur de lecture en cours de transfert coupe la connexion au lieu d'arrêter le serveur.
const diffuser = (stream, res) => stream.on('error', () => res.destroy()).pipe(res);

const traiter = (req, res) => {
  servir(req, res).catch((e) => {
    console.error(`Erreur sur ${req.url} :`, e?.message || e);
    if (!res.headersSent) send(res, 500, 'Erreur serveur'); else res.destroy();
  });
};
const server = createServer(traiter);

async function servir(req, res) {
  let pathname;
  try { pathname = decodeURIComponent(new URL(req.url, 'http://x').pathname); }
  catch { return send(res, 400, 'Requête invalide'); }

  // Certificat de l'autorité locale (partie publique seulement), à ouvrir dans Safari sur l'iPad.
  if (pathname === '/certificat' || pathname === '/certificat.crt') {
    const ca = join(TLS, 'ca.crt');
    if (!existsSync(ca)) return send(res, 404, 'Certificat absent : lancez scripts/certificat-ipad.sh');
    return res.writeHead(200, {
      'Content-Type': 'application/x-x509-ca-cert',
      'Content-Disposition': 'attachment; filename="Bibliotheque-Spirituelle.crt"',
    }).end(readFileSync(ca));
  }
  if (pathname === '/securise') {
    if (!nomSecurise) return send(res, 404, 'HTTPS non configuré : lancez scripts/certificat-ipad.sh');
    return res.writeHead(302, { Location: `https://${nomSecurise}:${HTTPS_PORT}/app/` }).end();
  }

  // La coquille vit dans /app/ : on redirige la racine pour que les chemins
  // relatifs (src/…, vendor/…, ../Zohar-…) se résolvent correctement.
  if (pathname === '/') {
    return res.writeHead(302, { Location: '/app/' }).end();
  }
  if (pathname.endsWith('/')) pathname += 'index.html';
  // Fichiers cachés (.git, .claude…) : le serveur écoute aussi le réseau local, ils n'ont rien à y faire.
  if (pathname.split('/').some((seg) => seg.startsWith('.'))) return send(res, 404, 'Introuvable');

  const file = resolve(join(ROOT, pathname));
  // Empêche toute sortie de l'arborescence du projet
  if (file !== ROOT && !file.startsWith(ROOT + sep)) return send(res, 403, 'Accès refusé');

  let stat;
  try { stat = statSync(file); } catch { return send(res, 404, 'Introuvable : ' + pathname); }
  if (stat.isDirectory()) return send(res, 404, 'Introuvable');

  const type = MIME[extname(file).toLowerCase()] || 'application/octet-stream';
  // Sans validateur, « no-cache » laisse certains navigateurs resservir une copie
  // périmée : une modification du catalogue ou du code passait inaperçue.
  const etag = `W/"${stat.size.toString(16)}-${stat.mtimeMs.toString(16)}"`;
  // Code et données : jamais mis en cache par le navigateur — une modification doit être
  // visible au rechargement suivant, pas à celui d'après. Le hors-ligne reste assuré par
  // le service worker, qui stocke explicitement ce dont il a besoin.
  // Livres : revalidation par ETag, car ce sont de gros fichiers qui ne changent presque jamais.
  const CODE = new Set(['.html', '.js', '.mjs', '.css', '.json', '.webmanifest']);
  const estCode = CODE.has(extname(file).toLowerCase());

  const headers = {
    'Content-Type': type,
    'Accept-Ranges': 'bytes',
    'Cache-Control': estCode ? 'no-store, must-revalidate' : 'no-cache',
    'Service-Worker-Allowed': '/',
    'ETag': etag,
    'Last-Modified': stat.mtime.toUTCString(),
  };

  const known = req.headers['if-none-match'];
  const since = req.headers['if-modified-since'];
  if (!estCode && (known === etag ||
      (since && Date.parse(since) >= Math.floor(stat.mtimeMs / 1000) * 1000))) {
    return res.writeHead(304, { ETag: etag, 'Cache-Control': 'no-cache' }).end();
  }

  if (req.method !== 'HEAD' && !(await surLeDisque(file))) {
    res.writeHead(503, { 'Content-Type': 'text/plain; charset=utf-8', 'Retry-After': '30' });
    return res.end('Fichier en cours de rapatriement depuis iCloud, réessayez dans un instant.');
  }

  const range = req.headers.range;
  if (range) {
    const m = /bytes=(\d*)-(\d*)/.exec(range);
    if (m) {
      let start = m[1] ? parseInt(m[1], 10) : 0;
      let end = m[2] ? parseInt(m[2], 10) : stat.size - 1;
      if (!m[1] && m[2]) {                   // « bytes=-500 » : les 500 derniers octets, pas les 501 premiers
        start = Math.max(0, stat.size - parseInt(m[2], 10));
        end = stat.size - 1;
      }
      if (start >= stat.size || end >= stat.size) end = stat.size - 1;
      if (start > end) return res.writeHead(416, { 'Content-Range': `bytes */${stat.size}` }).end();
      res.writeHead(206, { ...headers,
        'Content-Range': `bytes ${start}-${end}/${stat.size}`,
        'Content-Length': end - start + 1 });
      return diffuser(createReadStream(file, { start, end }), res);
    }
  }

  res.writeHead(200, { ...headers, 'Content-Length': stat.size });
  if (req.method === 'HEAD') return res.end();
  diffuser(createReadStream(file), res);
}

const lanIP = () => Object.values(networkInterfaces()).flat()
  .find((i) => i && i.family === 'IPv4' && !i.internal)?.address;

server.listen(PORT, () => {
  const ip = lanIP();
  console.log(`\n  ✦  Bibliothèque Spirituelle\n`);
  console.log(`     Sur cet ordinateur : http://localhost:${PORT}/`);
  if (ip) console.log(`     Sur téléphone/tablette (même Wi-Fi) : http://${ip}:${PORT}/`);
  console.log(`\n     Racine : ${ROOT}`);
  console.log(`     Ctrl+C pour arrêter.\n`);
});

server.on('error', (e) => {
  if (e.code === 'EADDRINUSE') {
    console.error(`\n  Le port ${PORT} est déjà occupé. Essayez : node scripts/serve.mjs ${PORT + 1}\n`);
    process.exit(1);
  }
  throw e;
});

// HTTPS facultatif : sans certificats, ou port déjà pris par une autre instance, le HTTP suffit.
if (existsSync(join(TLS, 'serveur.key')) && existsSync(join(TLS, 'serveur.crt'))) {
  const cert = readFileSync(join(TLS, 'serveur.crt'));
  nomSecurise = new X509Certificate(cert).subjectAltName?.match(/DNS:([^,\s]+)/)?.[1] ?? null;
  const securise = createHttpsServer({ key: readFileSync(join(TLS, 'serveur.key')), cert }, traiter);
  securise.on('error', (e) => console.error(`  HTTPS indisponible sur le port ${HTTPS_PORT} : ${e.code || e.message}`));
  securise.listen(HTTPS_PORT, () => {
    const ip = lanIP();
    console.log(`     iPad / tablette, hors-ligne possible : https://${nomSecurise || ip}:${HTTPS_PORT}/`);
    console.log(`     Certificat à installer d'abord : http://${ip || nomSecurise}:${PORT}/certificat\n`);
  });
}
