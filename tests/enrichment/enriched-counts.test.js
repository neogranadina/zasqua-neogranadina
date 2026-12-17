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
 * from the instance/ directory). Each check is skipped when
 * `assets/hugo-data/` is absent (no build yet) or when its own export
 * file is absent; once both are there, a missing or short built file
 * fails. DEV_LIMIT caps the expected count as the engine caps its
 * output: a positive number caps it, 0 or an unset variable does not.
 *
 * @version v1.3.1
 */

import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';

const DIR = path.resolve(process.cwd(), 'assets/hugo-data');
const EXPORTS = path.resolve(process.cwd(), 'exports');
const BUILT = fs.existsSync(DIR);

function exportFile(name) {
  return path.join(EXPORTS, `${name}.json`);
}

// The record count of an export file, read when the check runs, so a
// malformed export fails that check instead of the whole file.
function exportCount(name) {
  return JSON.parse(fs.readFileSync(exportFile(name), 'utf8')).length;
}

// The engine caps its output only for a positive DEV_LIMIT.
function expectedLen(count) {
  const limit = Number(process.env.DEV_LIMIT);
  return limit > 0 ? Math.min(count, limit) : count;
}

function readJson(file) {
  expect(fs.existsSync(file), `${path.relative(process.cwd(), file)} was not built`).toBe(true);
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

function sumShards(dir) {
  expect(fs.existsSync(dir), `${path.relative(process.cwd(), dir)} was not built`).toBe(true);
  let total = 0;
  for (const file of fs.readdirSync(dir).filter(f => f.endsWith('.json'))) {
    total += JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8')).length;
  }
  return total;
}

const skip = (name) => !BUILT || !fs.existsSync(exportFile(name));

describe('enriched record counts invariant', () => {
  it.skipIf(skip('descriptions'))('descriptions shards sum to the export count (or DEV_LIMIT)', () => {
    expect(sumShards(path.join(DIR, 'descriptions'))).toBe(expectedLen(exportCount('descriptions')));
  });

  it.skipIf(skip('descriptions'))('descriptions-index.json covers every reference_code', () => {
    const index = readJson(path.join(DIR, 'descriptions-index.json'));
    expect(Object.keys(index).length).toBe(expectedLen(exportCount('descriptions')));
  });

  for (const key of ['entities', 'places']) {
    it.skipIf(skip(key))(`${key}.json length matches the export count (or DEV_LIMIT)`, () => {
      expect(readJson(path.join(DIR, `${key}.json`)).length).toBe(expectedLen(exportCount(key)));
    });
  }
});
