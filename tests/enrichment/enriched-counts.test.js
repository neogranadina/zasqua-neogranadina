/**
 * Enriched Record Counts Invariant Test
 *
 * Any enrichment step that drops records silently is a data-quality
 * bug; any step that invents records is worse. This test holds the
 * files under `assets/hugo-data/` to the export they were built from:
 * as many descriptions, entities and places as `exports/descriptions.json`,
 * `exports/entities.json` and `exports/places.json` hold — or, in
 * DEV_MODE, `min(export count, DEV_LIMIT)`. The counts come from the
 * export, not from constants, because Fisqua's export grows with every
 * publish.
 *
 * Descriptions are sharded by a fixed record count so no individual
 * file busts V8's 512 MiB string limit; the test sums across
 * shards. Entities and places are small enough to live in one file
 * each.
 *
 * This test lives in the instance and reads from `assets/hugo-data/`
 * relative to the instance root (process.cwd() when run with `npm test`
 * from the instance/ directory). Tests skip cleanly when hugo-data is
 * absent so a run without a prior build/enrichment does not hard-fail,
 * and when the export it was built from is no longer in `exports/`.
 *
 * @version v1.3.1
 */

import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';

const DIR = path.resolve(process.cwd(), 'assets/hugo-data');
const EXPORTS = path.resolve(process.cwd(), 'exports');

// The record count of each export file, or null when the file is absent.
function exportCount(name) {
  const file = path.join(EXPORTS, `${name}.json`);
  if (!fs.existsSync(file)) return null;
  return JSON.parse(fs.readFileSync(file, 'utf8')).length;
}

const CANONICAL = {
  descriptions: exportCount('descriptions'),
  entities: exportCount('entities'),
  places: exportCount('places'),
};
const DATA_PRESENT = fs.existsSync(DIR) && Object.values(CANONICAL).every(n => n !== null);

function expectedLen(canonical) {
  const limit = process.env.DEV_LIMIT ? Number(process.env.DEV_LIMIT) : Infinity;
  return Math.min(canonical, limit);
}

function sumShards(dir) {
  const files = fs.readdirSync(dir).filter(f => f.endsWith('.json'));
  let total = 0;
  for (const file of files) {
    const records = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8'));
    total += records.length;
  }
  return total;
}

describe('enriched record counts invariant', () => {
  it.skipIf(!DATA_PRESENT)('descriptions shards sum to the export count (or DEV_LIMIT)', () => {
    const shardsDir = path.join(DIR, 'descriptions');
    if (!fs.existsSync(shardsDir)) {
      console.log('SKIP: assets/hugo-data/descriptions/ not present — run enrichment first');
      return;
    }
    expect(sumShards(shardsDir)).toBe(expectedLen(CANONICAL.descriptions));
  });

  it.skipIf(!DATA_PRESENT)('descriptions-index.json covers every reference_code', () => {
    const indexFile = path.join(DIR, 'descriptions-index.json');
    if (!fs.existsSync(indexFile)) {
      console.log('SKIP: assets/hugo-data/descriptions-index.json not present — run enrichment first');
      return;
    }
    const index = JSON.parse(fs.readFileSync(indexFile, 'utf8'));
    expect(Object.keys(index).length).toBe(expectedLen(CANONICAL.descriptions));
  });

  for (const key of ['entities', 'places']) {
    it.skipIf(!DATA_PRESENT)(`${key}.json length matches the export count (or DEV_LIMIT)`, () => {
      const file = path.join(DIR, `${key}.json`);
      if (!fs.existsSync(file)) {
        console.log(`SKIP: assets/hugo-data/${key}.json not present — run enrichment first`);
        return;
      }
      const records = JSON.parse(fs.readFileSync(file, 'utf8'));
      expect(records.length).toBe(expectedLen(CANONICAL[key]));
    });
  }
});
