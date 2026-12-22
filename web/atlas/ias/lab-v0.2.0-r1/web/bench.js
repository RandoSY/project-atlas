'use strict';
// All timings are arrival times at this console. They do not measure sensor accuracy.
const version = '0.2.0', // firmware/protocol version; do not append the distribution revision
  distributionVersion = '0.2.0-r1',
  normal = [1000, 10000, 1000, 200],
  sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let stats,
  started,
  heap = [],
  heapAlert = false,
  stopped = false,
  report = null,
  ack = null,
  sim = null;
const iso = () => new Date().toISOString();
function identity() {
  return {
    console_version: version,
    distribution_version: distributionVersion,
    firmware_protocol_version: version,
    ble_build:demo?null:bleBuild,
    mode: demo ? 'DEMO - simulated links' : 'Hardware',
    firmware: instrument?.firmware || null,
    build: instrument?.build || null,
    usb_address: instrument?.address || null,
    ble_name: device?.name || null,
    reference: profile?.reference,
  };
}
function resetStats() {
  valid = invalid = lastPacket = 0;
  trace = [];
  started = Date.now();
  stats = Object.fromEntries(
    channels.map((k) => [
      k,
      {
        count: 0,
        bad: 0,
        first: 0,
        last: 0,
        gaps: 0,
        maxGapMs: 0,
        stale: false,
        lastHex: '',
        badHex: '',
        value: null,
      },
    ]),
  );
}
function resetHeap() {
  heap = [];
  heapAlert = false;
  $('heap').textContent = 'Connect USB to monitor free heap.';
}
function heapSample(s) {
  if (!Number.isFinite(s.heap_free)) return;
  const now = Date.now();
  if (!heap.length || now - heap.at(-1).time >= 4500)
    heap.push({ time: now, bytes: s.heap_free, low: s.heap_min });
  if (heap.length > 720) heap.shift();
  const window = heap.slice(-13),
    delta = s.heap_free - window[0].bytes;
  if (
    window.length === 13 &&
    delta < -8192 &&
    window.slice(1).every((p, i) => p.bytes <= window[i].bytes)
  )
    heapAlert = true;
  $('heap').textContent =
    'ESP32 free ' +
    s.heap_free +
    ' B · minimum ' +
    s.heap_min +
    ' B · recent change ' +
    (delta > 0 ? '+' : '') +
    delta +
    ' B · ' +
    (heapAlert ? 'WARNING sustained decline — investigate' : 'No sustained decline detected') +
    ' · ' +
    (s.build || 'unknown build');
}
function threshold(k) {
  return Math.max(1500, 3 * (instrument?.period_ms || normal)[channels.indexOf(k)]);
}
function observe(k, origin, v, hex) {
  const s = stats[k];
  if (!v) {
    s.bad++;
    s.badHex = hex;
    return;
  }
  if (origin !== 'notify') return;
  const now = Date.now();
  if (s.last) {
    const d = now - s.last;
    s.maxGapMs = Math.max(d, s.maxGapMs);
    if (!s.stale && d > threshold(k)) s.gaps++;
  }
  if (!s.count) s.first = now;
  s.last = now;
  s.count++;
  s.stale = false;
  s.value = v;
  s.lastHex = hex;
}
function summary() {
  return channels.map((k) => {
    const s = stats[k],
      now = Date.now(),
      online = server?.connected && subscriptions.has(bleChars[k]);
    if (online && !s.stale && now - (s.last || started) > threshold(k)) {
      s.stale = true;
      s.gaps++;
    }
    const state = !online
      ? 'Offline'
      : s.stale
        ? 'STALE'
        : metrics[k].error
          ? 'Invalid'
          : !s.count
            ? 'Waiting'
            : 'Receiving';
    return {
      channel: k,
      state,
      notifications: s.count,
      invalid: s.bad,
      hz: s.last > s.first ? +(((s.count - 1) * 1000) / (s.last - s.first)).toFixed(3) : 0,
      gaps: s.gaps,
      max_interval_ms: s.maxGapMs,
      age_s: s.last ? +((now - s.last) / 1000).toFixed(2) : null,
    };
  });
}
function refresh() {
  const t = $('healthRows');
  t.replaceChildren();
  for (const x of summary())
    addRow(
      t,
      [
        x.channel,
        x.state,
        x.notifications,
        x.invalid,
        x.hz,
        x.gaps,
        x.age_s === null ? '—' : x.age_s + ' s',
      ],
      ['', x.state === 'Receiving' ? 'good' : x.state === 'Offline' ? '' : 'bad'],
    );
}
resetStats();
refresh();
setInterval(refresh, 500);
setInterval(() => {
  if (serialVerified && !running && !serialClosing) send('status');
}, 5000);
function acknowledge(line) {
  if (!ack || !(line === 'OK' || line.startsWith('ERR '))) return;
  const a = ack;
  ack = null;
  clearTimeout(a.timer);
  if (line === 'OK') a.resolve();
  else a.reject(Error(line));
}
function command(c) {
  return new Promise((resolve, reject) => {
    if (ack || !serialVerified) return reject(Error('USB unavailable or busy'));
    ack = {
      resolve,
      reject,
      timer: setTimeout(() => {
        ack = null;
        reject(Error('No USB acknowledgement for ' + c));
      }, 3000),
    };
    send(c);
  });
}
function assertRun() {
  if (stopped) throw Error('Stopped by operator');
  if (!server?.connected || !serialVerified || subscriptions.size !== 4)
    throw Error('BLE or USB link lost');
}
async function until(fn, ms, why) {
  const end = Date.now() + ms;
  while (true) {
    assertRun();
    if (fn()) return;
    if (Date.now() >= end) throw Error(why);
    await sleep(50);
  }
}
function check(name, ok, evidence) {
  const result = ok ? 'PASS' : 'FAIL';
  report.tests.push({ name, result, evidence, utc: iso() });
  addRow($('checkRows'), [name, result, evidence], ['', ok ? 'good' : 'bad', '']);
  const sc = $('checkRows').closest('.scrollbox');
  sc.scrollTop = sc.scrollHeight;
  if (!report.duration_s) $('progress').value = Math.min(0.97, report.tests.length / 18);
  if (!ok) throw Error(name + ' failed');
}
async function expectNotification(cmd, k, test, desc, timeout = 3000) {
  const n = stats[k].count;
  await command(cmd);
  await until(() => stats[k].count > n && test(stats[k].value), timeout, cmd + ' • expected ' + desc);
  check(cmd, true, stats[k].lastHex + ' • ' + desc);
}
async function baseline() {
  await command('reset');
  await command('status');
  if (instrument.name !== 'InfiniTime-IAS-EMU' || !instrument.build)
    throw Error('Expected the distinct-name 0.2.0 build');
  const nonce = 100000 + (crypto.getRandomValues(new Uint32Array(1))[0] % 900000);
  await expectNotification(
    'set steps ' + nonce,
    'steps',
    (v) => v.count === nonce,
    'USB stimulus matched BLE',
  );
  const before = channels.map((k) => stats[k].count);
  await command('reset');
  await until(
    () => channels.every((k, i) => stats[k].count > before[i]),
    3500,
    'Missing initial notification',
  );
  check(
    'Default telemetry',
    stats.hr.value.bpm === 72 &&
      stats.battery.value.percent === 85 &&
      stats.steps.value.count === 1000 &&
      stats.motion.value.xyz.join() === '0,0,1',
    channels.map((k) => stats[k].lastHex).join(' / '),
  );
}
async function functional() {
  await expectNotification('set hr 75', 'hr', (v) => v.bpm === 75, '75 BPM');
  await expectNotification('set battery 10', 'battery', (v) => v.percent === 10, '10%');
  await expectNotification('set battery 85', 'battery', (v) => v.percent === 85, '85% recovery');
  await expectNotification(
    'set motion -1024 512 0',
    'motion',
    (v) => v.xyz.join() === '-1,0.5,0',
    'signed X/Y/Z',
  );
  await expectNotification('set steps 4294967295', 'steps', (v) => v.count === 4294967295, 'uint32 max');
  await expectNotification('set steps 0', 'steps', (v) => !v.count, 'counter reset');
  await command('pause hr');
  await sleep(350);
  const prior = stats.hr.count,
    m = stats.motion.count;
  const rt = Date.now();
  await Promise.race([
    readOne('hr', bleChars.hr, generation),
    sleep(3500).then(() => {
      throw Error('Read timeout');
    }),
  ]);
  await until(() => Date.now() - rt > 3350, 5500, 'Pause timeout');
  refresh();
  check(
    'Pause and read',
    metrics.hr.lastRead >= rt && stats.hr.count === prior && stats.hr.stale && stats.motion.count > m,
    'HR stale despite snapshot • motion continued',
  );
  await expectNotification('resume hr', 'hr', (v) => v.bpm === 75, 'fresh notification');
  const faults = { hr: '01', battery: '65', steps: '00 00 00', motion: '00 00 00 00 00' };
  for (const k of channels) {
    const b = stats[k].bad,
      held = JSON.stringify(metrics[k].good);
    await command('invalid ' + k);
    await until(() => stats[k].bad > b, 2500, 'No malformed ' + k + ' packet');
    const intact = JSON.stringify(metrics[k].good) === held,
      raw = stats[k].badHex,
      n = stats[k].count;
    await command('publish');
    await until(() => stats[k].count > n, 2500, 'No recovery for ' + k);
    check(
      'Reject and recover • ' + k,
      intact && raw === faults[k] && stats[k].bad === b + 1,
      raw + ' • last good value retained',
    );
  }
  await expectNotification(
    'profile walk',
    'steps',
    (v) => v.count >= 2,
    'walking counter advanced',
    4000,
  );
  await expectNotification('profile exercise', 'hr', (v) => v.bpm >= 120 && v.bpm <= 124, 'exercise');
  await expectNotification('profile idle', 'hr', (v) => v.bpm === 72, 'idle');
  check('Fault accounting', invalid === 4, invalid + ' rejected • expected 4');
}
async function endurance(seconds) {
  await command('profile walk');
  const start = Date.now(),
    end = start + seconds * 1000;
  let tick = start;
  while (Date.now() < end) {
    assertRun();
    const now = Date.now();
    if (now - tick > 15000) throw Error('Browser monitoring interruption >15 seconds');
    tick = now;
    await command('status');
    refresh();
    const elapsed = (now - start) / 1000;
    $('progress').value = elapsed / seconds;
    $('runState').textContent = 'Endurance • ' + Math.floor(elapsed) + ' / ' + seconds + ' seconds';
    if (!report.samples.length || now - report.samples.at(-1).time >= 60000)
      report.samples.push({
        time: now,
        free: instrument.heap_free,
        minimum: instrument.heap_min,
        channels: summary(),
      });
    await sleep(Math.max(0, Math.min(5000, end - Date.now())));
  }
  assertRun();
  if (Date.now() - tick > 15000) throw Error('Monitoring interruption');
  for (const x of summary())
    check(
      x.channel,
      x.state === 'Receiving' &&
        !x.gaps &&
        !x.invalid &&
        x.notifications >= (0.8 * seconds * 1000) / normal[channels.indexOf(x.channel)],
      JSON.stringify(x),
    );
  check('Heap trend', !heapAlert, 'ESP minimum ' + instrument.heap_min + ' bytes');
}
async function run() {
  if (running || $('runBtn').disabled) return;
  running = true;
  stopped = false;
  controls();
  resetStats();
  clearMetrics();
  resetHeap();
  $('checkRows').replaceChildren();
  const seconds = Number($('plan').value);
  report = {
    ...identity(),
    synthetic: true,
    started: iso(),
    duration_s: seconds,
    result: 'RUNNING',
    tests: [],
    samples: [],
    gatt: $('matchServices').textContent,
  };
  $('htmlReport').disabled = $('jsonReport').disabled = true;
  $('runState').textContent = 'Running • checking both links';
  $('progress').value = 0;
  try {
    await serialQueue;
    await sleep(300);
    assertRun();
    await baseline();
    if (seconds) await endurance(seconds);
    else await functional();
    assertRun();
    await command('status');
    report.result = 'PASS';
  } catch (e) {
    report.result = stopped ? 'STOPPED' : 'FAIL';
    report.error = e.message;
    addRow($('checkRows'), ['Sequence', report.result, e.message], ['', 'bad', '']);
  } finally {
    report.channels = summary();
    report.heap = heap.slice();
    report.heapWarning = heapAlert;
    report.instrument = instrument;
    try {
      await command('reset');
      await command('radio on');
      await command('status');
      report.cleanup = 'Defaults restored';
    } catch (e) {
      report.cleanup = 'Check emulator manually • ' + e.message;
      if (report.result === 'PASS') report.result = 'FAIL';
    }
    report.ended = iso();
    report.trace = trace.slice();
    if (stopped) report.result = 'STOPPED';
    running = false;
    controls();
    $('htmlReport').disabled = $('jsonReport').disabled = false;
    if (report.result === 'PASS') $('progress').value = 1;
    $('runState').textContent =
      report.mode +
      ' • ' +
      report.result +
      ' • ' +
      (report.error || report.tests.length + ' checks') +
      ' • ' +
      report.cleanup;
    $('runState').classList.toggle('error', report.result !== 'PASS');
  }
}
function fileName() {
  return (
    'IAS-v' + distributionVersion + '-' + (report.mode === 'Hardware' ? 'bench' : 'DEMO') + '-' + report.started.replace(/[:.]/g, '-')
  );
}
function htmlReport() {
  const esc = (x) =>
    String(x ?? '')
      .replaceAll('&', '&amp;')
      .replaceAll('<', '&lt;')
      .replaceAll('>', '&gt;');
  const table = (cols, rows) =>
    '<table><tr>' +
    cols.map((c) => '<th>' + esc(c) + '</th>').join('') +
    '</tr>' +
    rows.map((r) => '<tr>' + cols.map((c) => '<td>' + esc(r[c]) + '</td>').join('') + '</tr>').join('') +
    '</table>';
  const html =
    '<!doctype html><meta charset="utf-8"><title>IAS bench report</title><style>body{font:15px system-ui;color:#17324b;max-width:1040px;margin:4% auto;padding:16px}th,td{border:1px solid #bccbd9;padding:6px;text-align:left;overflow-wrap:anywhere}th{background:#def}table{border-collapse:collapse;width:100%;font-size:13px}tr{break-inside:avoid}pre{white-space:pre-wrap}</style><h1>IAS • ' +
    esc(report.mode) +
    ' • ' +
    esc(report.result) +
    '</h1><p>Synthetic data only • ' +
    esc(report.started) +
    ' to ' +
    esc(report.ended) +
    '</p><p>Distribution v' +
    esc(report.distribution_version) +
    ' • Firmware protocol ' +
    esc(report.firmware_protocol_version) +
    ' • Firmware ' +
    esc(report.firmware) +
    ' • ' +
    esc(report.build) +
    ' • ' +
    esc(report.usb_address) +
    '</p><p>' +
    esc(report.duration_s ? report.duration_s + ' s endurance' : 'Functional test') +
    ' • Visible GATT matches ' +
    esc(report.gatt) +
    ' (informational)</p><h2>' +
    esc(report.error) +
    '</h2>' +
    table(['name', 'result', 'evidence'], report.tests) +
    '<h2>Stream summary</h2>' +
    table(Object.keys(report.channels[0]), report.channels) +
    '<p>Gaps include intentional pauses. Hz includes forced updates. Times reflect browser delivery.</p><p>Heap warning ' +
    esc(report.heapWarning) +
    ' • Minimum free bytes ' +
    esc(report.instrument?.heap_min) +
    ' • ' +
    esc(report.cleanup) +
    '</p><p>JSON contains the detailed samples and last 1,000 log entries. This test does not verify Pi performance or genuine watch equivalence.</p>';
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([html], { type: 'text/html' }));
  a.download = fileName() + '.html';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
$('runBtn').onclick = run;
$('stopBtn').onclick = () => {
  stopped = true;
};
$('jsonReport').onclick = () => download(fileName() + '.json', report);
$('htmlReport').onclick = htmlReport;
// Local demo exercises the same parser, event path, checks and report writer.
// No Web Bluetooth or Web Serial calls are made by this adapter.
function demoDefaults() {
  return {
    hr: 72,
    battery: 85,
    steps: 1000,
    motion: [0, 0, 1024],
    profile: 'manual',
    period_ms: [...normal],
    pause: new Set(),
    due: [0, 0, 0, 0],
    start: Date.now(),
    accepted: [0, 0, 0, 0],
  };
}
function packet(k, bad = false) {
  if (bad)
    return new DataView(
      Uint8Array.from({ hr: [1], battery: [101], steps: [0, 0, 0], motion: [0, 0, 0, 0, 0] }[k]).buffer,
    );
  const v = new DataView(new ArrayBuffer({ hr: 2, battery: 1, steps: 4, motion: 6 }[k]));
  if (k === 'motion') sim.motion.forEach((x, i) => v.setInt16(i * 2, x, true));
  else if (k === 'steps') v.setUint32(0, sim.steps, true);
  else v.setUint8(k === 'hr' ? 1 : 0, sim[k]);
  return v;
}
function fakeDevice() {
  const d = new EventTarget();
  d.name = 'InfiniTime-IAS-EMU';
  const services = profile.services.map((s) => {
    const chars = s.characteristics.map((c) => {
      const ch = new EventTarget();
      ch.uuid = P.normalize(c.uuid);
      ch.properties = {};
      for (const f of c.properties)
        ch.properties[f === 'write-without-response' ? 'writeWithoutResponse' : f] = true;
      ch.startNotifications = async () => ch;
      ch.emit = (v) => {
        ch.value = v;
        ch.dispatchEvent(new Event('characteristicvaluechanged'));
      };
      ch.readValue = async () => {
        const v = packet(c.metric);
        ch.emit(v);
        return v;
      };
      return ch;
    });
    return { uuid: P.normalize(s.uuid), getCharacteristics: async () => chars };
  });
  d.gatt = {
    connected: false,
    async connect() {
      this.connected = true;
      return this;
    },
    getPrimaryServices: async () => services,
  };
  return d;
}
function emitDemo(force = false, fault = '') {
  if (!sim || !server?.connected) return;
  const now = Date.now();
  if (['walk', 'exercise'].includes(sim.profile)) {
    const n = sim.profile === 'walk' ? 90 : 120;
    sim.steps = Math.min(4294967295, sim.base + Math.floor(((now - sim.start) * n) / 60000));
    sim.hr = n + (Math.floor((now - sim.start) / 1000) % 5);
    sim.motion = [Math.round(250 * Math.sin(now / 100)), 0, 1024];
  }
  channels.forEach((k, i) => {
    if (sim.pause.has(k) || (!force && now < sim.due[i])) return;
    sim.accepted[i]++;
    sim.due[i] = now + sim.period_ms[i];
    bleChars[k].emit(packet(k, k === fault));
  });
}
function demoCommand(cmd) {
  const [op, k, ...vals] = cmd.split(/\s+/),
    i = channels.indexOf(k),
    nums = vals.map(Number);
  if (op === 'status')
    parseLine(
      'STATUS ' +
        JSON.stringify({
          synthetic: true,
          firmware: version,
          build: 'DEMO virtual C3',
          reference: '1.16.1',
          name: device.name,
          address: 'DEMO',
          connected: true,
          radio: true,
          subscribed_mask: 15,
          hr: sim.hr,
          battery: sim.battery,
          steps: sim.steps,
          motion: sim.motion,
          period_ms: sim.period_ms,
          profile: sim.profile,
          notify_accepted: sim.accepted,
          notify_failed: [0, 0, 0, 0],
          heap_free: 124000,
          heap_min: 123200,
          connections: 1,
          disconnections: 0,
          discarded_writes: 0,
        }),
    );
  else if (op === 'pause' || op === 'resume') {
    for (const key of k === 'all' ? channels : [k])
      op === 'pause' ? sim.pause.add(key) : sim.pause.delete(key);
  } else if (op === 'period' && i >= 0 && nums[0] >= 100 && nums[0] <= 60000) sim.period_ms[i] = nums[0];
  else if (cmd === 'radio on') {
  } else if (op === 'help')
    parseLine(
      'Demo supports status, reset, publish, profile, set, pause, resume, invalid and period. Flash and link faults require hardware.',
    );
  else {
    if (op === 'reset') sim = demoDefaults();
    else if (op === 'profile' && ['manual', 'walk', 'exercise', 'idle'].includes(k)) {
      sim.profile = k;
      sim.start = Date.now();
      sim.base = sim.steps;
      if (k === 'idle') {
        sim.hr = 72;
        sim.motion = [0, 0, 1024];
      }
    } else if (
      op === 'set' &&
      i >= 0 &&
      nums.length === (i === 3 ? 3 : 1) &&
      nums.every(
        (x) =>
          Number.isInteger(x) && x >= (i === 3 ? -32768 : 0) && x <= [255, 100, 4294967295, 32767][i],
      )
    ) {
      if (i === 0 || i === 3) sim.profile = 'manual';
      sim[k] = i === 3 ? nums : nums[0];
      if (i === 2) {
        sim.base = sim.steps;
        sim.start = Date.now();
      }
    } else if (!(op === 'invalid' && i >= 0) && op !== 'publish')
      return parseLine('ERR Unsupported demo command or range');
    emitDemo(true, op === 'invalid' ? k : '');
  }
  parseLine('OK');
}
$('demoBtn').onclick = async () => {
  if (demo) {
    location.reload();
    return;
  }
  if (!profile || serial || server?.connected || running) return;
  demo = true;
  sim = demoDefaults();
  document.body.classList.add('sim');
  document.querySelector('.notice').textContent =
    'DEMO • All links and measurements are simulated. No physical hardware has been tested.';
  $('demoBtn').textContent = 'Exit demo';
  $('planHint').textContent = 'Demo uses a virtual instrument. Export results before exiting.';
  await connect();
  demoCommand('status');
  $('serialIdentity').textContent = 'Virtual instrument';
  for (const b of document.querySelectorAll(
    '[data-cmd="save"],[data-cmd="forget"],[data-cmd="radio off"],[data-cmd="radio on"],#dropBtn',
  ))
    b.hidden = true;
  setInterval(emitDemo, 50);
  emitDemo(true);
  refresh();
  tag('bleBadge','Demo BLE','warning');
  $('runState').textContent='Ready • virtual instrument';
};
