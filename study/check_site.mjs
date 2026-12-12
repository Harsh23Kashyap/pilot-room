import { readFileSync, readdirSync } from "node:fs";
import assert from "node:assert/strict";
import { record, location, snapshot } from "../website/engine.mjs";
const read = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url)));
let n = 0,
  locations = 0,
  exports = 0;
for (const filename of readdirSync(
  new URL("../website/data/", import.meta.url),
).filter((p) => /^(conference|bedroom|office)-/.test(p))) {
  const records = read(`../website/data/${filename}`),
    room = read(`../website/data/${records[0].environment}.json`);
  for (const row of records) {
    const state = {
      room: row.environment,
      budget: row.k || 8,
      selector: row.selector === "none" ? "predicted-energy" : row.selector,
      estimator: row.estimator,
      gain: row.gain,
      phase: row.phase,
      noisy: row.noisy,
      seed: row.noise_seed,
      index: 0,
    };
    assert.deepEqual(record(records, state), row);
    n++;
    const tests = room.rows.filter((r) => r.partition === "test");
    for (let i = 0; i < tests.length; i++) {
      const point = location(room, row, i);
      assert.deepEqual(point.point, tests[i]);
      const squared =
        (point.calibrated[0] - point.target[0]) ** 2 +
        (point.calibrated[1] - point.target[1]) ** 2;
      assert.ok(
        Math.abs(squared - row.error2[i]) <=
          1e-10 * Math.max(1, Math.abs(squared)),
      );
      locations++;
    }
    const result = snapshot(room, records, state, "independent export check");
    assert.deepEqual(result.selected_calibration, row);
    assert.equal(result.note, "independent export check");
    assert.equal(result.limits.length, 5);
    exports++;
  }
}
console.log({
  records: n,
  locationVectors: locations,
  completeExports: exports,
});
