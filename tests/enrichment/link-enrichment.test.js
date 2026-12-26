/**
 * Link Enrichment Invariant Test
 *
 * Descriptions reference entities (people, organisations) and places via
 * compact codes. For the frontend to render those references as readable
 * rows ("Simón Bolívar — autor") instead of raw codes, the enrichment
 * step groups a description's links into one row per entity, with its
 * display name and the role of every link; the templates label the roles
 * from the site's vocabulary. This test pins the contract: every
 * `entity_links[*]` row on an enriched description must include
 * `entity_code`, `display_name` and at least one link, each link with its
 * `role`; every `place_links[*]` must include `place_code` and
 * `display_name`.
 *
 * Descriptions are sharded by repository_code — the test walks every
 * shard and asserts link shape on every record that carries links. It
 * additionally requires at least one non-empty `entity_links` and one
 * non-empty `place_links` somewhere in the corpus, which catches a
 * pipeline that silently produced empty arrays everywhere. Individual
 * records without links (legitimately) pass through unremarked.
 *
 * This test lives in the instance and reads from `assets/hugo-data/`
 * relative to the instance root (process.cwd() when run with `npm test`
 * from the instance/ directory). Tests skip cleanly when hugo-data is
 * absent so a run without a prior build/enrichment does not hard-fail.
 *
 * @version v1.4.0
 */

import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';

const SHARDS_DIR = path.resolve(process.cwd(), 'assets/hugo-data/descriptions');
const DATA_PRESENT = fs.existsSync(SHARDS_DIR);

function iterAllRecords() {
  const out = [];
  for (const file of fs.readdirSync(SHARDS_DIR)) {
    if (!file.endsWith('.json')) continue;
    const records = JSON.parse(fs.readFileSync(path.join(SHARDS_DIR, file), 'utf8'));
    out.push(...records);
  }
  return out;
}

describe('link enrichment invariant (I2)', () => {
  it('descriptions shard directory exists', () => {
    if (!DATA_PRESENT) {
      console.log('SKIP: assets/hugo-data/descriptions/ not present — run enrichment first');
      return;
    }
    expect(fs.existsSync(SHARDS_DIR)).toBe(true);
  });

  it.skipIf(!DATA_PRESENT)('every entity_links[*] carries entity_code, display_name and the role of each link', () => {
    const descs = iterAllRecords();
    let checked = 0;
    for (const d of descs) {
      const links = d.entity_links || [];
      for (const link of links) {
        expect(typeof link.entity_code).toBe('string');
        expect(typeof link.display_name).toBe('string');
        expect(link.links.length).toBeGreaterThan(0);
        for (const { role } of link.links) expect(typeof role).toBe('string');
        checked++;
      }
    }
    // The corpus-wide "at least one" invariant only makes sense on the
    // full dataset — DEV_LIMIT slices can legitimately pick records with
    // no entity_links.
    if (!process.env.DEV_LIMIT) {
      expect(checked).toBeGreaterThan(0);
    }
  });

  it.skipIf(!DATA_PRESENT)('every place_links[*] carries place_code, display_name', () => {
    const descs = iterAllRecords();
    let checked = 0;
    for (const d of descs) {
      const links = d.place_links || [];
      for (const link of links) {
        expect(typeof link.place_code).toBe('string');
        expect(typeof link.display_name).toBe('string');
        checked++;
      }
    }
    if (!process.env.DEV_LIMIT) {
      expect(checked).toBeGreaterThan(0);
    }
  });
});
