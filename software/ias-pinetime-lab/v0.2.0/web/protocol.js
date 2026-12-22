/* Platform-independent data decoding for the InfiniTime IAS profile. */
(function (root) {
  'use strict';
  const BASE = '-0000-1000-8000-00805f9b34fb';
  const UUIDS = {
    hr: '00002a37' + BASE,
    battery: '00002a19' + BASE,
    steps: '00030001-78fc-48fe-8e23-433b3a1942d0',
    motion: '00030002-78fc-48fe-8e23-433b3a1942d0',
  };
  function normalize(uuid) {
    const s = uuid.toLowerCase();
    return s.length === 4 ? '0000' + s + BASE : s;
  }
  function decode(metric, value) {
    const v =
      value instanceof DataView ? value : new DataView(value.buffer, value.byteOffset, value.byteLength);
    if (metric === 'hr') {
      if (v.byteLength < 2) throw Error('truncated heart rate');
      const flags = v.getUint8(0),
        wide = flags & 1;
      if (v.byteLength < (wide ? 3 : 2)) throw Error('truncated heart rate');
      const bpm = wide ? v.getUint16(1, true) : v.getUint8(1);
      if (!bpm || (flags & 4 && !(flags & 2))) throw Error('heart rate unavailable');
      return { bpm };
    }
    if (metric === 'battery') {
      if (v.byteLength !== 1 || v.getUint8(0) > 100) throw Error('invalid battery percentage');
      return { percent: v.getUint8(0) };
    }
    if (metric === 'steps') {
      if (v.byteLength !== 4) throw Error('invalid step count length');
      return { count: v.getUint32(0, true) };
    }
    if (metric === 'motion') {
      if (v.byteLength !== 6) throw Error('invalid motion length');
      const raw = [v.getInt16(0, true), v.getInt16(2, true), v.getInt16(4, true)],
        xyz = raw.map((x) => x / 1024);
      return { raw, xyz, magnitude: Math.hypot(...xyz) };
    }
    throw Error('unknown metric');
  }
  function hex(value) {
    const a = new Uint8Array(value.buffer, value.byteOffset, value.byteLength);
    return Array.from(a, (x) => x.toString(16).padStart(2, '0'))
      .join(' ')
      .toUpperCase();
  }
  function props(p) {
    return [
      ['read', 'read'],
      ['write', 'write'],
      ['writeWithoutResponse', 'write-without-response'],
      ['notify', 'notify'],
      ['indicate', 'indicate'],
    ]
      .filter(([k]) => p[k])
      .map(([, v]) => v)
      .sort();
  }
  function signature(uuid, properties) {
    return normalize(uuid) + '|' + properties.slice().sort().join(',');
  }
  function compare(expected, actual) {
    const counts = new Map();
    actual.forEach((x) => {
      const k = signature(x.uuid, x.properties);
      counts.set(k, (counts.get(k) || 0) + 1);
    });
    const rows = expected.map((x) => {
      const k = signature(x.uuid, x.properties),
        match = (counts.get(k) || 0) > 0;
      if (match) counts.set(k, counts.get(k) - 1);
      return { uuid: x.uuid, properties: x.properties, match };
    });
    return {
      matches: rows.every((x) => x.match) && Array.from(counts.values()).every((n) => n === 0),
      rows,
      extras: Array.from(counts).filter(([, n]) => n > 0),
    };
  }
  const api = { UUIDS, normalize, decode, hex, props, compare };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.IasProtocol = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
