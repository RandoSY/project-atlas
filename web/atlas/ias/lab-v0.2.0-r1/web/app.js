'use strict';
const P = window.IasProtocol,
  $ = (id) => document.getElementById(id);
const channels = Object.keys(P.UUIDS);
let bleBuild = null;
let demo = false,
  running = false,
  profile = null,
  device = null,
  server = null,
  bleBusy = false,
  generation = 0;
let bleChars = {},
  subscriptions = new Map(),
  observed = [],
  trace = [],
  valid = 0,
  invalid = 0,
  lastPacket = 0;
let samples = [],
  metrics = Object.fromEntries(
    channels.map((k) => [k, { good: null, lastNotify: 0, lastRead: 0, error: '' }]),
  );
let serial = null,
  serialReader = null,
  serialReadTask = null,
  serialVerified = false,
  serialClosing = false,
  serialBusy = false,
  serialQueue = Promise.resolve(),
  instrument = null;
function msg(text, bad = false) {
  $('message').textContent = text;
  $('message').classList.toggle('error', bad);
}
function tag(id, text, kind = '') {
  $(id).textContent = text;
  $(id).className = 'tag ' + kind;
}
function event(source, channel, result) {
  trace.push({ utc: new Date().toISOString(), source, channel, result });
  if (trace.length > 1000) trace.shift();
  if (!$('trace').hidden) renderTrace();
}
function addRow(tbody, values, classes = [], rowClass = '') {
  const tr = document.createElement('tr');
  if (rowClass) tr.className = rowClass;
  values.forEach((v, i) => {
    const td = document.createElement('td');
    td.textContent = String(v);
    if (classes[i]) td.className = classes[i];
    tr.append(td);
  });
  tbody.append(tr);
}
function renderTrace() {
  const body = $('traceRows');
  body.replaceChildren();
  for (const e of trace.slice(-150).reverse())
    addRow(body, [e.utc.slice(11, 23), e.source, e.channel, e.result], ['mono', '', '', 'mono']);
}
function download(name, data) {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob),
    a = document.createElement('a');
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function clearMetrics() {
  metrics = Object.fromEntries(
    channels.map((k) => [k, { good: null, lastNotify: 0, lastRead: 0, error: '' }]),
  );
  samples = [];
  renderMetrics();
}
function record(metric, data, origin) {
  const now = Date.now(),
    r = metrics[metric];
  lastPacket = now;
  if (origin === 'read') r.lastRead = now;
  try {
    const decoded = P.decode(metric, data);
    r.good = decoded;
    valid++;
    if (origin === 'notify') {
      r.lastNotify = now;
      r.error = '';
    }
    observe(metric, origin, decoded, P.hex(data));
    if (metric === 'hr' && origin === 'notify') {
      samples.push(decoded.bpm);
      if (samples.length > 60) samples.shift();
    }
    event(origin, metric, 'OK ' + P.hex(data) + ' · ' + JSON.stringify(decoded));
  } catch (e) {
    invalid++;
    observe(metric, origin, null, P.hex(data));
    r.error = e.message;
    event(origin, metric, 'INVALID ' + P.hex(data) + ' · ' + e.message);
  }
  renderMetrics();
}
function age(t) {
  return t ? ((Date.now() - t) / 1000).toFixed(1) + 's' : '—';
}
function renderMetrics() {
  for (const k of channels) {
    const r = metrics[k],
      v = r.good,
      display = $(k + 'Value'),
      meta = $(k + 'Meta');
    let text = '—';
    if (v)
      text =
        k === 'hr'
          ? v.bpm
          : k === 'battery'
            ? v.percent
            : k === 'steps'
              ? v.count
              : v.magnitude.toFixed(2);
    display.textContent = text;
    meta.textContent =
      (r.error ? 'Invalid: ' + r.error + ' · ' : '') +
      'Notify ' +
      age(r.lastNotify) +
      ' / Read ' +
      age(r.lastRead);
    meta.classList.toggle('bad', !!r.error);
  }
  const b = metrics.battery.good;
  $('batteryFill').style.width = (b ? b.percent : 0) + '%';
  $('batteryFill').style.background = b && b.percent < 15 ? '#bd394d' : '#26966d';
  const xyz = metrics.motion.good?.xyz || [];
  ['x', 'y', 'z'].forEach((x, i) => ($(x + 'Value').textContent = xyz.length ? xyz[i].toFixed(2) : '—'));
  $('validCount').textContent = valid;
  $('invalidCount').textContent = invalid;
  $('subscribeCount').textContent = subscriptions.size + ' / 4';
  $('lastPacket').textContent = age(lastPacket);
  const canvas = $('hrChart'),
    ctx = canvas.getContext('2d'),
    w = canvas.width,
    h = canvas.height;
  ctx.clearRect(0, 0, w, h);
  ctx.strokeStyle = '#dae4ec';
  ctx.beginPath();
  ctx.moveTo(0, h - 8);
  ctx.lineTo(w, h - 8);
  ctx.stroke();
  if (samples.length) {
    const lo = Math.min(...samples) - 5,
      hi = Math.max(...samples) + 5;
    ctx.lineWidth = 2.8;
    ctx.strokeStyle = '#ce445b';
    ctx.beginPath();
    samples.forEach((x, i) => {
      let px = samples.length === 1 ? w / 2 : (i * w) / (samples.length - 1),
        py = 5 + ((hi - x) / (hi - lo)) * (h - 14);
      i ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
    });
    ctx.stroke();
    if (samples.length === 1) {
      ctx.fillStyle = '#ce445b';
      ctx.beginPath();
      ctx.arc(w / 2, h / 2, 4, 0, Math.PI * 2);
      ctx.fill();
    }
  }
}
function controls() {
  const connected = !!server?.connected;
  $('bleConnect').disabled = bleBusy || connected || !profile || (!navigator.bluetooth && !demo);
  $('bleDisconnect').disabled = !connected;
  $('readAll').disabled = bleBusy || !connected;
  $('inspectBtn').disabled = bleBusy || !connected;
  $('serialConnect').disabled = !!serial || serialBusy || (!navigator.serial && !demo);
  $('serialDisconnect').disabled = !serial || serialClosing;
  document
    .querySelectorAll('[data-cmd],[data-set],[data-fault],#dropBtn,#periodBtn,#sendCmd')
    .forEach((el) => (el.disabled = !serialVerified || serialClosing || running));
  if (running || demo)
    for (const k of ['bleConnect', 'serialConnect', 'bleDisconnect', 'serialDisconnect'])
      $(k).disabled = true;
  $('clearTrace').disabled = running;
  if (running) {
    $('readAll').disabled = true;
    $('inspectBtn').disabled = true;
  }
  $('demoBtn').disabled = running || (!demo && (connected || !!serial || bleBusy || serialBusy));
  $('runBtn').disabled =
    running ||
    bleBusy ||
    !connected ||
    !serialVerified ||
    subscriptions.size !== 4 ||
    instrument?.firmware !== '0.2.0' ||
    device?.name !== 'InfiniTime-IAS-EMU' ||
    instrument?.name !== 'InfiniTime-IAS-EMU';
  $('stopBtn').disabled = !running;
  $('plan').disabled = running;
}
function renderGatt() {
  const body = $('gattRows');
  body.replaceChildren();
  if (!profile) return;
  let found = 0,
    matches = 0;
  for (const exp of profile.services) {
    const actual = observed.find((s) => s.uuid === P.normalize(exp.uuid));
    if (actual) found++;
    const cmp = actual ? P.compare(exp.characteristics, actual.characteristics) : null;
    if (cmp?.matches) matches++;
    addRow(
      body,
      [
        exp.name,
        exp.uuid,
        exp.characteristics.length +
          ' expected / ' +
          (actual ? actual.characteristics.length : '—') +
          ' visible',
        !actual ? 'Not visible' : cmp.matches ? 'MATCH' : 'DIFFERENCE',
      ],
      ['', 'mono', '', cmp?.matches ? 'good' : 'bad'],
      'service',
    );
    for (const [i, ch] of exp.characteristics.entries()) {
      const present = cmp?.rows[i]?.match;
      addRow(
        body,
        [
          ch.metric || 'Characteristic',
          ch.uuid,
          ch.properties.join(', '),
          present ? 'Match' : actual ? 'Missing / different' : 'Not visible',
        ],
        ['', 'mono', '', present ? 'good' : 'bad'],
      );
    }
    if (cmp?.extras.length)
      cmp.extras.forEach(([k, n]) =>
        addRow(body, ['Extra characteristic', k, n, 'Extra'], ['', 'mono', '', 'bad']),
      );
  }
  $('expectedServices').textContent = profile.services.length;
  $('foundServices').textContent = found;
  $('matchServices').textContent = matches + ' / ' + profile.services.length;
}
function disconnected() {
  generation++;
  for (const [ch, fn] of subscriptions) ch.removeEventListener('characteristicvaluechanged', fn);
  subscriptions.clear();
  bleChars = {};
  bleBuild = null;
  server = null;
  bleBusy = false;
  tag('bleBadge', 'BLE offline');
  $('bleIdentity').textContent = device?.name ? device.name + ' · disconnected' : 'No device selected';
  event('BLE', 'link', 'Disconnected');
  msg('BLE disconnected. Reconnect manually after a radio-drop test.');
  controls();
  renderMetrics();
}
async function inventory(token) {
  const seen = [];
  const svc = await server.getPrimaryServices();
  for (const s of svc) {
    if (token !== generation) throw Error('connection changed');
    let chars = [];
    try {
      chars = await s.getCharacteristics();
    } catch (e) {
      event('BLE', 'GATT', 'Cannot enumerate ' + s.uuid + ': ' + e.message);
    }
    seen.push({
      uuid: s.uuid,
      characteristics: chars.map((c) => ({ uuid: c.uuid, properties: P.props(c.properties) })),
    });
    for (const ch of chars) {
      if (!demo && ch.uuid===P.normalize('2a25') && ch.properties.read) {
        try {
          const serialText=new TextDecoder().decode(await ch.readValue());
          if(serialText.startsWith('IAS-EMU-01|'))bleBuild=serialText;
        }catch(e){event('BLE','identity',e.message);}
      }
      const k = channels.find((k) => P.UUIDS[k] === ch.uuid);
      if (k) bleChars[k] = ch;
    }
  }
  if (token !== generation) throw Error('connection changed');
  observed = seen;
  renderGatt();
  event('BLE', 'GATT', seen.length + ' browser-visible services');
}
// Chromium dispatches a valuechanged event for a read, before resolving
// readValue with the SAME DataView. Preserve interleaved notifications.
const pendingReads = new Map();
function incoming(k, ch, value) {
  const q = pendingReads.get(ch);
  if (q) q.push(value);
  else record(k, value, 'notify');
}
async function readOne(k, ch, token) {
  const q = [];
  pendingReads.set(ch, q);
  let v;
  try {
    v = await ch.readValue();
  } finally {
    pendingReads.delete(ch);
    if (token === generation) {
      if (v) record(k, v, 'read');
      for (const x of q) if (x !== v) record(k, x, 'notify');
    }
  }
}
async function readSnapshots(token = generation) {
  for (const k of channels) {
    if (token !== generation) return;
    const ch = bleChars[k];
    if (!ch) continue;
    try {
      if (ch.properties.read) {
        await readOne(k, ch, token);
      }
    } catch (e) {
      event('read', k, 'ERROR ' + e.message);
    }
  }
}
async function connect() {
  if (bleBusy || !profile || (!demo && !navigator.bluetooth)) return;
  bleBusy = true;
  controls();
  let token = ++generation;
  try {
    const prefix = $('allowReference').checked ? 'InfiniTime' : 'InfiniTime-IAS-EMU';
    const opts = {
      filters: [{ namePrefix: prefix }],
      optionalServices: profile.services.map((s) => P.normalize(s.uuid)),
    };
    // requestDevice must be called during the user gesture.
    const selected = demo ? fakeDevice() : await navigator.bluetooth.requestDevice(opts);
    if (device) device.removeEventListener('gattserverdisconnected', disconnected);
    device = selected;
    device.addEventListener('gattserverdisconnected', disconnected);
    $('bleIdentity').textContent = device.name || 'Unnamed BLE device';
    tag('bleBadge', 'BLE connecting', 'warning');
    resetStats();
    clearMetrics();
    server = await device.gatt.connect();
    if (token !== generation) throw Error('connection changed');
    bleBuild = null;
    observed = [];
    bleChars = {};
    await inventory(token);
    for (const k of channels) {
      const ch = bleChars[k];
      if (!ch || !ch.properties.notify) continue;
      const fn = (e) => {
        if (generation === token) incoming(k, ch, e.target.value);
      };
      ch.addEventListener('characteristicvaluechanged', fn);
      try {
        await ch.startNotifications();
        if (token !== generation) {
          ch.removeEventListener('characteristicvaluechanged', fn);
          break;
        }
        subscriptions.set(ch, fn);
      } catch (e) {
        ch.removeEventListener('characteristicvaluechanged', fn);
        event('BLE', k, 'Subscription failed: ' + e.message);
      }
    }
    await readSnapshots(token);
    if (token === generation) {
      tag('bleBadge', 'BLE connected', 'online');
      msg('BLE connected. ' + subscriptions.size + '/4 telemetry channels subscribed.');
      event('BLE', 'link', 'Connected ' + device.name);
    }
  } catch (e) {
    if (token === generation) {
      if (device?.gatt?.connected) device.gatt.disconnect();
      else {
        server = null;
        tag('bleBadge', 'BLE offline');
      }
      msg(e.message, true);
      event('BLE', 'error', e.message);
    }
  } finally {
    bleBusy = false;
    controls();
    renderMetrics();
  }
}
async function inspect() {
  if (bleBusy || !server?.connected) return;
  bleBusy = true;
  controls();
  const token = generation;
  try {
    await inventory(token);
    msg('GATT inspection refreshed.');
  } catch (e) {
    msg(e.message, true);
  } finally {
    bleBusy = false;
    controls();
  }
}
async function snapshots() {
  if (bleBusy || !server?.connected) return;
  bleBusy = true;
  controls();
  try {
    await readSnapshots();
  } finally {
    bleBusy = false;
    controls();
  }
}
function instrumentStatus(s) {
  instrument = s;
  serialVerified = true;
  heapSample(s);
  tag('serialBadge', demo?'Demo USB':'USB verified', demo?'warning':'online');
  $('serialIdentity').textContent = demo?'Virtual instrument':s.name + ' · ' + s.address;
  $('serialHint').textContent = 'Synthetic instrument verified by STATUS.';
  $('instrumentStatus').textContent =
    'Firmware: ' +
    (s.firmware || 'legacy') +
    ' · ' +
    (s.build || 'unknown') +
    '\nProfile: ' +
    s.profile +
    ' | Radio: ' +
    (s.radio ? 'on' : 'off') +
    '\nBLE: ' +
    (s.connected ? 'connected' : 'disconnected') +
    ' | subscriptions mask: ' +
    s.subscribed_mask +
    '\nHR ' +
    s.hr +
    ' BPM | Battery ' +
    s.battery +
    '% | Steps ' +
    s.steps +
    '\nXYZ ' +
    s.motion.join(', ') +
    ' raw\nAccepted notify: ' +
    s.notify_accepted.join(', ') +
    '\nFailed notify: ' +
    s.notify_failed.join(', ') +
    '\nHeap free / minimum: ' +
    s.heap_free +
    ' / ' +
    s.heap_min +
    ' bytes\nConnection / disconnect: ' +
    s.connections +
    ' / ' +
    s.disconnections +
    '\nDiscarded accessory writes: ' +
    s.discarded_writes;
  controls();
}
function parseLine(line) {
  if (!line) return;
  event('USB', 'serial', line);
  acknowledge(line);
  if (line.startsWith('STATUS ')) {
    try {
      const s = JSON.parse(line.slice(7));
      if (
        s.synthetic === true &&
        s.reference === '1.16.1' &&
        Array.isArray(s.motion) &&
        Array.isArray(s.notify_accepted) &&
        Array.isArray(s.notify_failed)
      )
        instrumentStatus(s);
    } catch (e) {
      event('USB', 'error', 'Bad status: ' + e.message);
    }
  }
  if (line.startsWith('ERR ')) msg(line, true);
}
async function serialRead(port) {
  const dec = new TextDecoder();
  let partial = '';
  try {
    if (!port.readable) return;
    serialReader = port.readable.getReader();
    while (serial === port && !serialClosing) {
      const { value, done } = await serialReader.read();
      if (done) break;
      partial += dec.decode(value, { stream: true });
      let parts = partial.split(/\r?\n/);
      partial = parts.pop();
      parts.forEach(parseLine);
      if (partial.length > 8192) {
        partial = '';
        event('USB', 'error', 'Overlong serial line discarded');
      }
    }
  } catch (e) {
    if (!serialClosing) {
      event('USB', 'error', e.message);
      msg(e.message, true);
    }
  } finally {
    if (serialReader) {
      serialReader.releaseLock();
      serialReader = null;
    }
    if (!serialClosing && serial === port) {
      serialVerified = false;
      tag('serialBadge', 'USB lost', 'error');
      controls();
    }
  }
}
function send(command, handshake = false) {
  const c = command.trim();
  if (!c || c.length > 127 || /[\r\n]/.test(c)) {
    msg('Enter one valid command (max 127 characters).', true);
    return Promise.resolve();
  }
  if (demo) {
    event('USB', 'command', c);
    demoCommand(c);
    return Promise.resolve();
  }
  if (!serial || !serial.writable || serialClosing || (!serialVerified && !handshake)) {
    msg('Connect and verify the USB emulator first.', true);
    return Promise.resolve();
  }
  const port = serial;
  serialQueue = serialQueue
    .catch(() => {})
    .then(async () => {
      if (serial !== port || serialClosing || !port.writable) return;
      const writer = port.writable.getWriter();
      try {
        await writer.write(new TextEncoder().encode(c + '\n'));
        event('USB', 'command', c);
      } finally {
        writer.releaseLock();
      }
    })
    .catch((e) => {
      event('USB', 'error', e.message);
      msg(e.message, true);
    });
  return serialQueue;
}
async function connectSerial() {
  if (serial || serialBusy || !navigator.serial) return;
  serialBusy = true;
  controls();
  try {
    serial = await navigator.serial.requestPort();
    await serial.open({ baudRate: 115200 });
    serialVerified = false;
    serialClosing = false;
    tag('serialBadge', 'USB checking', 'warning');
    $('serialIdentity').textContent = 'Port opened; verifying emulator';
    $('serialHint').textContent = 'Waiting for synthetic STATUS handshake.';
    serialReadTask = serialRead(serial);
    const current = serial;
    for (let i = 0; i < 6 && !serialVerified && serial === current; i++) {
      await new Promise((r) => setTimeout(r, 700));
      if (serial === current && !serialVerified) await send('status', true);
    }
    if (!serialVerified && serial === current) {
      tag('serialBadge', 'USB unverified', 'warning');
      $('serialHint').textContent = 'No matching STATUS. Disconnect, confirm firmware and reconnect.';
    }
  } catch (e) {
    msg(e.message, true);
    event('USB', 'error', e.message);
    if (serial) await disconnectSerial();
  } finally {
    serialBusy = false;
    controls();
  }
}
async function disconnectSerial() {
  if (!serial || serialClosing) return;
  serialClosing = true;
  serialVerified = false;
  controls();
  const current = serial;
  try {
    if (serialReader) await serialReader.cancel().catch(() => {});
    if (serialReadTask) await serialReadTask;
    await serialQueue;
    await current.close();
  } catch (e) {
    event('USB', 'error', e.message);
  } finally {
    serial = null;
    serialReader = null;
    serialReadTask = null;
    serialClosing = false;
    instrument = null;
    resetHeap();
    tag('serialBadge', 'USB offline');
    $('serialIdentity').textContent = 'No port selected';
    $('serialHint').textContent = 'Connect USB to operate the emulator.';
    $('instrumentStatus').textContent = 'Connect USB and wait for the emulator handshake.';
    controls();
  }
}
function numeric(id, lo, hi) {
  const t = $(id).value.trim(),
    v = Number(t);
  if (!t || !Number.isInteger(v) || v < lo || v > hi) throw Error('Value out of range: ' + id);
  return v;
}
function guard(fn) {
  try {
    fn();
  } catch (e) {
    msg(e.message, true);
  }
}
document.querySelectorAll('.tab').forEach((b) =>
  b.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach((x) => {
      x.classList.toggle('active', x === b);
      x.setAttribute('aria-selected', String(x === b));
    });
    document.querySelectorAll('.panel').forEach((p) => (p.hidden = p.id !== b.dataset.tab));
    if (b.dataset.tab === 'trace') renderTrace();
  }),
);
$('bleConnect').addEventListener('click', connect);
$('bleDisconnect').addEventListener('click', () => device?.gatt?.disconnect());
$('readAll').addEventListener('click', snapshots);
$('inspectBtn').addEventListener('click', inspect);
$('serialConnect').addEventListener('click', connectSerial);
$('serialDisconnect').addEventListener('click', disconnectSerial);
document
  .querySelectorAll('[data-cmd]')
  .forEach((b) => b.addEventListener('click', () => send(b.dataset.cmd)));
document.querySelectorAll('[data-set]').forEach((b) =>
  b.addEventListener('click', () =>
    guard(() => {
      const k = b.dataset.set;
      if (k === 'motion')
        send('set motion ' + ['x', 'y', 'z'].map((x) => numeric(x + 'Input', -32768, 32767)).join(' '));
      else
        send(
          'set ' +
            k +
            ' ' +
            numeric(k + 'Input', 0, k === 'battery' ? 100 : k === 'hr' ? 255 : 4294967295),
        );
    }),
  ),
);
document.querySelectorAll('[data-fault]').forEach((b) =>
  b.addEventListener('click', () =>
    guard(() => {
      const k = $('faultMetric').value;
      if (b.dataset.fault === 'invalid' && k === 'all')
        throw Error('Choose one metric for malformed packet.');
      send(b.dataset.fault + ' ' + k);
    }),
  ),
);
$('dropBtn').addEventListener('click', () => guard(() => send('drop ' + numeric('dropInput', 1, 3600))));
$('periodBtn').addEventListener('click', () =>
  guard(() => {
    const k = $('faultMetric').value;
    if (k === 'all') throw Error('Choose one metric.');
    send('period ' + k + ' ' + numeric('periodInput', 100, 60000));
  }),
);
$('commandForm').addEventListener('submit', (e) => {
  e.preventDefault();
  if (running) return;
  send($('commandInput').value);
});
$('clearTrace').addEventListener('click', () => {
  resetStats();
  clearMetrics();
  renderTrace();
  msg('Counters and trace cleared.');
});
$('exportTrace').addEventListener('click', () =>
  download('ias-lab-trace.json', {
    lab_only: true,
    ...identity(),
    device: device?.name || null,
    reference: profile?.reference || null,
    valid,
    invalid,
    events: trace,
  }),
);
$('exportGatt').addEventListener('click', () =>
  download('ias-gatt-profile.json', {
    ...identity(),
    reference: profile?.reference,
    device: device?.name || null,
    expected: profile?.services,
    observed,
  }),
);
setInterval(renderMetrics, 500);
renderMetrics();
controls();
fetch('../gatt_profile.json', { cache: 'no-store' })
  .then((r) => {
    if (!r.ok) throw Error('Manifest could not load');
    return r.json();
  })
  .then((p) => {
    profile = p;
    controls();
    if (!window.isSecureContext || !navigator.bluetooth)
      msg('Web Bluetooth unavailable. Open Chrome on localhost and enable Bluetooth.', true);
    else msg('Ready. Select a lab device.');
  })
  .catch((e) => msg(e.message + ' — run the local server from the project root.', true));
