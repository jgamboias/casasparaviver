// State shared by maps that belong together (small multiples, a map with its legend, controls
// and readout): the hovered legend bin, the selected parish, and one zoom transform.
export function createMapLink() {
  const members = new Set();
  const state = $state({ bin: null, selected: null });
  let current = null;
  return {
    state,
    get current() {
      return current;
    },
    join(m) {
      members.add(m);
      return () => members.delete(m);
    },
    /** Called by the map that moved; the others follow it. */
    broadcast(from, transform) {
      current = transform;
      for (const m of members) if (m !== from) m.follow(transform);
    },
    /** Any one map, to drive zoom and place buttons for the whole group. */
    lead: () => members.values().next().value
  };
}
