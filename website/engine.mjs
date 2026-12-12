export const selectors = ["predicted-energy", "hash", "spatial"];
export const names = {
  "predicted-energy": "Predicted energy",
  hash: "Hash order",
  spatial: "Spatial spread",
  none: "Raw model",
};
export const multiply = (a, b) => [
  a[0] * b[0] - a[1] * b[1],
  a[0] * b[1] + a[1] * b[0],
];
export function record(records, state, selector = state.selector) {
  return records.find(
    (r) =>
      r.noise_seed === state.seed &&
      (state.estimator === "raw"
        ? r.estimator === "raw"
        : r.selector === selector &&
          r.k === state.budget &&
          r.estimator === state.estimator),
  );
}
export function location(room, row, index) {
  const test = room.rows.filter((r) => r.partition === "test"),
    point = test[index];
  if (!point || !row) throw Error("Missing recorded location");
  const radians = (row.phase * Math.PI) / 180,
    target = multiply(
      [row.gain * Math.cos(radians), row.gain * Math.sin(radians)],
      point.target,
    ),
    calibrated = multiply(row.alpha, point.fine);
  return {
    point,
    target,
    raw: point.fine,
    calibrated,
    squared_error: row.error2[index],
  };
}
export function snapshot(room, records, state, note) {
  const row = record(records, state),
    selected = location(room, row, state.index);
  return {
    project: "Pilot Room",
    source_commit: "78feb38471f766f17764a28e8518a05697944107",
    state: { ...state },
    selected_location: selected,
    selected_calibration: row,
    comparisons: (state.estimator === "raw" ? ["none"] : selectors).map((s) =>
      record(records, state, s),
    ),
    note,
    limits: [
      "Released simulated rooms; no hardware measurements",
      "Known ground-truth arrival directions",
      "Original checkpoint training receiver IDs unknown",
      "Synthetic common gain/phase offset; conventional scalar calibration",
      "Single selected noise draw; primary finding averages ten fixed draws",
    ],
  };
}
