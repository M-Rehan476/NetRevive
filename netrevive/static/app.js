const csrf = document.querySelector('meta[name="csrf-token"]').content;
const byId = id => document.getElementById(id);
const text = (id, value) => { byId(id).textContent = value ?? '—'; };
const title = value => (value || 'unknown').replaceAll('_', ' ');
const formatUtc = value => {
  if (!value) return '—';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toISOString().slice(0, 16).replace('T', ' ') + ' UTC';
};
let controlsInitialized = false;

async function post(url, body = {}) {
  const response = await fetch(url, {
    method: 'POST',
    headers: {'Content-Type': 'application/json', 'X-CSRF-Token': csrf},
    body: JSON.stringify(body)
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Request failed (' + response.status + ')');
  return data;
}

function showMessage(message) {
  const box = byId('control-message');
  box.textContent = message;
  box.classList.remove('hidden');
}

function setTone(id, value) {
  const element = byId(id);
  element.classList.remove('good', 'bad', 'warn');
  element.classList.add(
    ['available', 'healthy'].includes(value) ? 'good' :
    ['unavailable', 'fault', 'blocked', 'degraded'].includes(value) ? 'bad' : 'warn'
  );
}

function pill(value, tone) {
  const element = document.createElement('span');
  element.className = 'status-pill ' + tone;
  element.textContent = value;
  return element;
}

function renderServices(resources = {}, faults = []) {
  const holder = byId('services');
  holder.replaceChildren();
  const rows = [
    ['DHCP server', 'dhcp_server', 'disabled'],
    ['Client DNS offer', 'dhcp_network', 'dns-server'],
    ['Managed NAT', 'nat', 'disabled'],
    ['Client LAN', 'lan', 'disabled']
  ];
  for (const [name, key, field] of rows) {
    const record = resources[key];
    const card = document.createElement('div');
    card.className = 'service';
    if (faults.some(fault => fault.resource === key)) card.classList.add('is-alert');
    const label = document.createElement('small');
    label.textContent = name;
    const value = document.createElement('strong');
    value.textContent = record
      ? (field === 'disabled' ? (record.disabled === 'false' ? 'Enabled' : 'Disabled') : (record[field] || 'Unavailable'))
      : 'Unavailable';
    const details = document.createElement('span');
    details.textContent = record
      ? (record.name || record.comment || record.address || 'record') + ' · ' + (record['.id'] || 'no ID')
      : 'No unique record';
    card.append(label, value, details);
    holder.append(card);
  }
}

function renderIncidents(rows) {
  const holder = byId('incident-rows');
  holder.replaceChildren();
  text('incident-total', rows.length + ' recent');
  if (!rows.length) {
    const row = document.createElement('tr');
    const cell = document.createElement('td');
    cell.colSpan = 8;
    cell.className = 'muted';
    cell.textContent = 'No incidents recorded.';
    row.append(cell);
    holder.append(row);
    return;
  }
  for (const incident of rows) {
    const row = document.createElement('tr');
    const fields = [
      '#' + incident.id, title(incident.fault_type), incident.resource_id,
      formatUtc(incident.detected_at), incident.status,
      incident.config_verified === null ? 'Not checked' : incident.config_verified ? 'Pass' : 'Fail',
      incident.client_verified === null ? 'Not measured' : incident.client_verified ? 'Pass' : 'Fail',
      incident.action || 'Observation only'
    ];
    fields.forEach((value, index) => {
      const cell = document.createElement('td');
      if (index >= 4 && index <= 6) {
        const tone = index === 4
          ? (incident.status === 'resolved' ? 'pass' : incident.status.includes('fail') ? 'fail' : 'pending')
          : (value === 'Pass' ? 'pass' : value === 'Fail' ? 'fail' : 'neutral');
        cell.append(pill(value, tone));
      } else cell.textContent = value ?? '—';
      row.append(cell);
    });
    holder.append(row);
  }
}

function renderSnapshots(rows, baselineId) {
  const holder = byId('snapshot-rows');
  holder.replaceChildren();
  text('baseline-id', baselineId ? 'Baseline #' + baselineId : 'No baseline');
  if (!rows.length) {
    const row = document.createElement('tr');
    const cell = document.createElement('td');
    cell.colSpan = 4;
    cell.className = 'muted';
    cell.textContent = 'No snapshots captured.';
    row.append(cell);
    holder.append(row);
    return;
  }
  for (const snapshot of rows) {
    const row = document.createElement('tr');
    const values = [
      '#' + snapshot.id, formatUtc(snapshot.captured_at),
      snapshot.configuration_healthy ? 'Checks passed' : 'Checks failed',
      snapshot.id === baselineId ? 'Approved' : 'Historical'
    ];
    values.forEach((value, index) => {
      const cell = document.createElement('td');
      if (index === 3) cell.append(pill(value, snapshot.id === baselineId ? 'pass' : 'neutral'));
      else cell.textContent = value;
      row.append(cell);
    });
    holder.append(row);
  }
}

function renderFaults(faults) {
  const holder = byId('fault-actions');
  holder.replaceChildren();
  if (!faults.length) {
    const empty = document.createElement('p');
    empty.className = 'muted';
    empty.textContent = 'No repairable fault in the latest read.';
    holder.append(empty);
    return;
  }
  for (const fault of faults) {
    const button = document.createElement('button');
    button.className = 'button button-danger';
    button.textContent = 'Repair ' + title(fault.type) + ' (' + fault.resource_id + ')';
    button.onclick = async () => {
      if (!confirm('Restore only ' + fault.property + ' on ' + fault.resource_id + ' to ' + fault.expected + '?')) return;
      try {
        const result = await post('/api/recover', {fault_type: fault.type});
        showMessage(result.config_verified
          ? 'Configuration restored. Client connectivity not measured.'
          : 'Repair did not verify. See incident history.');
        await refreshNow();
      } catch (error) { showMessage(error.message); }
    };
    holder.append(button);
  }
}

function render(data) {
  const live = data.live || {};
  const controls = data.controls || {};
  const router = live.router || {};
  const clientCheck = data.client_check;

  text('reachability', title(live.reachability)); setTone('reachability', live.reachability);
  text('configuration', title(live.configuration)); setTone('configuration', live.configuration);
  text('client', title(live.client_connectivity)); setTone('client', live.client_connectivity);
  const openCount = (data.incident_counts || {}).observed || 0;
  text('open-incidents', openCount); setTone('open-incidents', openCount ? 'fault' : 'healthy');

  text('client-age', clientCheck
    ? (clientCheck.source || 'Ubuntu report') + ' · ' + (clientCheck.fresh ? 'Current' : 'Stale') + ' · ' + formatUtc(clientCheck.checked_at)
    : 'Requires an Ubuntu diagnostic');
  text('client-detail', clientCheck
    ? 'Address ' + (clientCheck.address || 'none') + ' · Gateway ' + (clientCheck.gateway || 'none') +
      ' · Gateway ping ' + (clientCheck.gateway_ping ? 'pass' : 'fail') +
      ' · Internet ping ' + (clientCheck.internet_ping ? 'pass' : 'fail') +
      ' · DNS ' + (clientCheck.dns_ok ? 'pass' : 'fail') + '.'
    : 'No client report imported.');
  text('checked-at', live.checked_at ? 'Checked ' + formatUtc(live.checked_at) : (live.message || 'Waiting for first poll'));

  text('router-name', router.identity || 'CHR');
  text('version', router.version); text('uptime', router.uptime);
  text('cpu', router.cpu_load == null ? '—' : router.cpu_load + '%');
  const total = Number(router.total_memory), free = Number(router.free_memory);
  text('memory', total && Number.isFinite(free)
    ? ((total - free) / 1048576).toFixed(0) + ' / ' + (total / 1048576).toFixed(0) + ' MiB'
    : '—');
  text('leases', live.bound_leases); text('routes', live.route_count);
  renderServices(live.resources || {}, live.faults || []);
  renderIncidents(data.incidents || []);
  renderSnapshots(data.snapshots || [], data.baseline_id);
  text('recovery-average', data.average_recovery_ms == null
    ? 'No verified recovery yet' : Math.round(data.average_recovery_ms) + ' ms');
  renderFaults(live.configuration === 'fault' ? (live.faults || []) : []);

  const hero = byId('hero-panel');
  hero.dataset.state = live.reachability === 'unavailable' ? 'unavailable' : live.configuration || 'unknown';
  if (live.reachability === 'unavailable') {
    text('hero-status', 'Router connection unavailable');
    text('hero-detail', 'The configuration state is unknown until RouterOS responds again.');
  } else if (live.configuration === 'healthy') {
    text('hero-status', 'Approved configuration healthy');
    text('hero-detail', 'Selected RouterOS settings match the reviewed baseline.');
  } else if (live.configuration === 'fault') {
    text('hero-status', 'Managed fault detected');
    text('hero-detail', 'Review the named incident and approved repair action below.');
  } else if (live.configuration === 'blocked') {
    text('hero-status', 'Configuration check blocked');
    text('hero-detail', 'Identity or unrelated changes need review before recovery.');
  } else {
    text('hero-status', 'Waiting for a complete router read');
    text('hero-detail', live.message || 'Checking the MikroTik CHR against the approved baseline.');
  }
  text('baseline-banner', data.baseline_id ? 'Approved baseline #' + data.baseline_id : 'No baseline');
  text('mode-top', title(controls.automation_mode));

  if (!controlsInitialized) {
    byId('mode').value = controls.automation_mode || 'monitor_only';
    byId('paused').checked = controls.paused === 'true';
    byId('emergency').checked = controls.emergency_stop === 'true';
    controlsInitialized = true;
  }
  text('mode-badge', title(controls.automation_mode));
  const blockers = byId('blockers');
  const notes = [...(live.blockers || [])];
  if (live.message && live.reachability === 'unavailable') notes.push(live.message);
  if (live.automation_message) notes.push(live.automation_message);
  blockers.textContent = notes.join(' · ');
  blockers.classList.toggle('hidden', !notes.length);
}

async function load() {
  try {
    const response = await fetch('/api/status', {cache: 'no-store'});
    render(await response.json());
  } catch (error) { showMessage('Dashboard refresh failed: ' + error.message); }
}
async function refreshNow() {
  try { await post('/api/refresh'); await load(); }
  catch (error) { showMessage(error.message); }
}

byId('refresh').onclick = refreshNow;
byId('save-mode').onclick = async () => {
  try {
    await post('/api/control', {
      key: 'automation_mode', value: byId('mode').value,
      confirmation: byId('confirmation').value
    });
    showMessage('Mode saved.'); await load();
  } catch (error) { showMessage(error.message); }
};
byId('save-pause').onclick = async () => {
  try {
    await post('/api/control', {key: 'paused', value: String(byId('paused').checked)});
    showMessage('Pause control saved.'); await load();
  } catch (error) { showMessage(error.message); }
};
byId('save-emergency').onclick = async () => {
  try {
    await post('/api/control', {key: 'emergency_stop', value: String(byId('emergency').checked)});
    showMessage('Emergency stop saved.'); await load();
  } catch (error) { showMessage(error.message); }
};
byId('import-client').onclick = async () => {
  try {
    const result = await post('/api/client-check', {report: byId('client-report').value.trim()});
    showMessage('Client report imported: ' + result.result + '.');
    byId('client-report').value = ''; await load();
  } catch (error) { showMessage(error.message); }
};
byId('verify-client').onclick = async () => {
  try {
    const result = await post('/api/verify-client', {incident_id: Number(byId('verify-incident-id').value)});
    showMessage('Incident #' + result.incident_id + ' client check: ' + (result.client_verified ? 'pass' : 'fail') + '.');
    await load();
  } catch (error) { showMessage(error.message); }
};
load();
setInterval(load, 5000);
