/**
 * deploy.js — Business Pilot auf Hostinger veroeffentlichen.
 *
 * Aufruf (im Ordner module/pilot):
 *   HOSTINGER_API_TOKEN=… node deploy.js pilot.zip [domain]
 *
 * Braucht die Pakete axios + tus-js-client. Liegen bereits in
 * Projects/x-media/crm/node_modules — daher vor dem Aufruf:
 *   export NODE_PATH=/Users/dirkwoehrle/Documents/Claude/Projects/x-media/crm/node_modules
 *
 * Wichtig (gelernt beim Buchhaltungs-Dashboard):
 *  - archive_path ist NUR der Dateiname, nicht public_html/<datei>
 *  - das Zip muss index.html im Wurzelverzeichnis enthalten
 *  - der Deploy ersetzt public_html dieser Domain vollstaendig
 */
const axios = require('axios');
const fs = require('fs');
const path = require('path');
const tus = require('tus-js-client');

const API_TOKEN = process.env.HOSTINGER_API_TOKEN;
const BASE_URL = 'https://developers.hostinger.com';
const ARCHIVE_PATH = process.argv[2];
const DOMAIN = process.argv[3] || 'pilot.xmedia24.com';

if (!API_TOKEN) { console.error('HOSTINGER_API_TOKEN fehlt'); process.exit(1); }
if (!ARCHIVE_PATH || !fs.existsSync(ARCHIVE_PATH)) { console.error('Zip nicht gefunden: ' + ARCHIVE_PATH); process.exit(1); }

const headers = {
  Authorization: `Bearer ${API_TOKEN}`,
  'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'   // Cloudflare blockt ohne UA
};

async function username() {
  const url = `${BASE_URL}/api/hosting/v1/websites?domain=${encodeURIComponent(DOMAIN)}`;
  const res = await axios.get(url, { headers, timeout: 60000 });
  const w = res.data?.data;
  if (!w || !w.length) throw new Error(`Keine Website fuer ${DOMAIN} — bei Hostinger zuerst die Domain anlegen.`);
  console.log(`[1/4] Website gefunden, Konto ${w[0].username}`);
  return w[0].username;
}

async function credentials(user) {
  const res = await axios.post(`${BASE_URL}/api/hosting/v1/files/upload-urls`,
    { username: user, domain: DOMAIN },
    { headers: { ...headers, 'Content-Type': 'application/json' }, timeout: 60000 });
  console.log('[2/4] Upload-Zugang erhalten');
  return res.data;
}

async function upload(file, uploadUrl, authRest, auth) {
  const stats = fs.statSync(file);
  const name = path.basename(file);
  const ziel = `${uploadUrl.replace(/\/$/, '')}/${name}?override=true`;
  const h = { 'X-Auth': auth, 'X-Auth-Rest': authRest,
              'upload-length': String(stats.size), 'upload-offset': '0' };
  await axios.post(ziel, '', { headers: h, timeout: 60000, validateStatus: s => s === 201 });
  await new Promise((ok, fail) => {
    const up = new tus.Upload(fs.createReadStream(file), {
      uploadUrl: ziel, uploadDataDuringCreation: false, chunkSize: 10485760,
      headers: h, uploadSize: stats.size, metadata: { filename: name },
      retryDelays: [1000, 2000, 4000],
      onError: e => fail(new Error('Upload fehlgeschlagen: ' + e.message)),
      onSuccess: () => { console.log('[3/4] Datei hochgeladen'); ok(); }
    });
    up.start();
  });
}

async function deploy(user) {
  const url = `${BASE_URL}/api/hosting/v1/accounts/${user}/websites/${DOMAIN}/deploy`;
  await axios.post(url, { archive_path: path.basename(ARCHIVE_PATH) },
    { headers: { ...headers, 'Content-Type': 'application/json' }, timeout: 60000 });
  console.log(`[4/4] Veroeffentlicht → https://${DOMAIN}`);
}

(async () => {
  try {
    const user = await username();
    const c = await credentials(user);
    await upload(ARCHIVE_PATH, c.url, c.rest_auth_key, c.auth_key);
    await deploy(user);
  } catch (e) {
    console.error('FEHLER: ' + (e.response ? JSON.stringify(e.response.data) : e.message));
    process.exit(1);
  }
})();
