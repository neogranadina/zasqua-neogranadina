/**
 * Script Versions in the Serving Worker
 *
 * The engine's templates write a script's address with a content version,
 * `/js/place.js?v=87bd53a7ceab`. The Worker fetches the file from the
 * public B2 origin, and Cloudflare caches that request under the address
 * the Worker asks for. These tests run `deploy/worker/worker.js` with a
 * stand-in for `fetch` and the edge cache, and check which address the
 * Worker requests: with the version when the visitor's address has one,
 * and without any other query.
 *
 * @version v1.4.0
 */

import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import worker from '../../deploy/worker/worker.js';

const ORIGIN = 'https://origin.example/file/site';

describe('the address the Worker requests from the origin', () => {
  let requested;

  beforeEach(() => {
    requested = [];
    vi.stubGlobal('caches', { default: { match: async () => undefined, put: async () => {} } });
    vi.stubGlobal('fetch', async (url) => {
      requested.push(String(url));
      return new Response('// script', { status: 200 });
    });
  });

  afterEach(() => vi.unstubAllGlobals());

  const get = (path) => worker.fetch(new Request(`https://site.example${path}`), { SITE_ORIGIN: ORIGIN }, {});

  it('carries the content version', async () => {
    const response = await get('/js/place.js?v=87bd53a7ceab');
    expect(requested).toEqual([`${ORIGIN}/js/place.js?v=87bd53a7ceab`]);
    expect(response.status).toBe(200);
    expect(response.headers.get('content-type')).toBe('application/javascript; charset=utf-8');
    expect(response.headers.get('cache-control')).toBe('public, max-age=604800');
  });

  it('is a new one when the edge cache holds the script under an older version', async () => {
    const stored = new Map();
    vi.stubGlobal('caches', { default: {
      match: async (request) => stored.get(request.url)?.clone(),
      put: async (request, response) => { stored.set(request.url, response); },
    } });
    await get('/js/place.js?v=000000000000');
    await get('/js/place.js?v=000000000000');
    await get('/js/place.js?v=87bd53a7ceab');
    expect(requested).toEqual([
      `${ORIGIN}/js/place.js?v=000000000000`,
      `${ORIGIN}/js/place.js?v=87bd53a7ceab`,
    ]);
  });

  it('has no query without a version', async () => {
    await get('/js/place.js');
    expect(requested).toEqual([`${ORIGIN}/js/place.js`]);
  });

  it('leaves out any other query', async () => {
    await get('/buscar/?q=soata&v=2');
    await get('/js/place.js?v=87bd53a7ceab&utm_source=x');
    await get('/js/place.js?v=../secret');
    expect(requested).toEqual([
      `${ORIGIN}/buscar/index.html`,
      `${ORIGIN}/js/place.js?v=87bd53a7ceab`,
      `${ORIGIN}/js/place.js`,
    ]);
  });
});

// Version: v1.4.0
