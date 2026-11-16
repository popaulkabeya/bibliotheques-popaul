/**
 * stockage.js — Téléchargement des livres pour le hors-ligne et état du stockage.
 */
import * as store from './store.js';
import * as lib from './library.js';
import { demander } from './dialogue.js';
import { t } from './i18n.js';

const $ = (id) => document.getElementById(id);
let signaler = () => {};
let rafraichir = () => {};
export function initStockage({ onToast, onRefresh }) { signaler = onToast; rafraichir = onRefresh; }

/**
 * Sans stockage persistant, le navigateur peut évincer les livres téléchargés sous
 * pression disque — l'utilisateur croirait les avoir hors ligne alors qu'ils ont disparu.
 * On le dit, et on indique le geste qui règle le problème : installer l'application.
 */
async function majPersistance(nbLivres) {
  const el = $('persistWarn');
  if (!el) return;
  if (!nbLivres || !navigator.storage?.persisted) { el.hidden = true; return; }
  const sur = await navigator.storage.persisted().catch(() => false);
  el.hidden = sur;
  if (!sur) {
    el.textContent = t('storage.persistWarn');
  }
}

/**
 * En HTTP sur le réseau local, le téléchargement est impossible : plutôt qu'un avertissement
 * vague, on donne les deux gestes qui le rendent possible (certificat, puis adresse sécurisée).
 */
function majAdresse() {
  const el = $('swWarn');
  const sure = store.adresseSecurisee();
  if (!el || !sure || store.cacheSupported()) return;
  el.removeAttribute('data-i18n');          // sinon le texte générique reviendrait au changement de langue
  const lien = (href, cle) => Object.assign(document.createElement('a'), { href, textContent: t(cle) });
  el.replaceChildren(t('storage.httpsWarn'),
    lien(`${location.origin}/certificat`, 'storage.httpsCert'),
    lien(sure, 'storage.httpsOpen'));
  el.hidden = false;
}

/* ═══════════════ Stockage hors-ligne ═══════════════ */

export async function updateStorage() {
  const u = await store.usage();
  const n = lib.state.cached.size;
  majPersistance(n);
  majAdresse();
  const bytes = lib.state.catalog.books.filter((b) => lib.state.cached.has(b.id))
    .reduce((s, b) => s + (b.bytes || 0), 0);
  $('gaugeFill').style.width = Math.min(100, (u?.ratio || 0) * 100).toFixed(1) + '%';
  $('storageLine').innerHTML = n
    ? t('storage.line.some', { n, livre: t(n > 1 ? 'storage.books' : 'storage.book'), poids: store.formatBytes(bytes) }) +
      (u ? t('storage.line.used', { used: store.formatBytes(u.used), quota: store.formatBytes(u.quota) }) : '')
    : t('storage.line.none', { total: store.formatBytes(lib.state.catalog.totalBytes || 0) });
}

export async function cacheEverything() {
  const btn = $('cacheAllBtn');
  const books = lib.state.catalog.books.filter((b) => !lib.state.cached.has(b.id));
  if (!books.length) return signaler('Toute la bibliothèque est déjà sur cet appareil.');
  // Inutile de proposer 4 Go de téléchargement qui échouera au premier livre.
  if (!store.cacheSupported()) return signaler('Téléchargement impossible : ' + store.raisonSansCache() + '.');
  const poids = store.formatBytes(books.reduce((s, b) => s + (b.bytes || 0), 0));
  const ok = await demander({
    titre: `Télécharger ${books.length} ouvrage${books.length > 1 ? 's' : ''} ?`,
    message: `Environ ${poids} seront enregistrés sur cet appareil. Vous pourrez alors lire sans réseau, même serveur éteint.`,
    valider: 'Télécharger' });
  if (!ok) return;

  await store.persist();
  btn.disabled = true;
  let i = 0, interrompu = false;
  for (const b of books) {
    btn.textContent = `${++i}/${books.length}…`;
    try { await store.cacheBook(b); lib.state.cached.add(b.id); }
    catch (e) { signaler('Interrompu : ' + e.message); interrompu = true; break; }
  }
  btn.disabled = false;
  btn.textContent = t('storage.downloadAll');
  await lib.refreshState();
  rafraichir();
  updateStorage();
  // Après une interruption, le message d'erreur doit rester : le succès l'aurait recouvert.
  if (!interrompu) signaler('Bibliothèque disponible hors connexion.');
}

