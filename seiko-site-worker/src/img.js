// SEIKO不動産 写真用 Worker（サイト本体からだけ呼ばれる。直接は公開しない）
import FILES from './files.js';
const TYPES = { jpg: 'image/jpeg', png: 'image/png', ico: 'image/x-icon' };
export default {
  async fetch(req) {
    const p = new URL(req.url).pathname;
    const body = FILES[p];
    if (!body) return new Response('Not found', { status: 404 });
    return new Response(body, { headers: { 'content-type': TYPES[p.split('.').pop()] || 'application/octet-stream', 'cache-control': 'public, max-age=604800' } });
  }
};
