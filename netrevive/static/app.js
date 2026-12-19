const csrf = document.querySelector('meta[name="csrf-token"]').content;
const byId = id => document.getElementById(id);
const text = (id, value) => { byId(id).textContent = value ?? '—'; };
const title = value => (value || 'unknown').replaceAll('_', ' ');
const formatUtc = value => {
  if (!value) return '—';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toISOString().slice(0, 16).replace('T', ' ') + ' UTC';
};
const faultNames = {
  dhcp_disabled: 'DHCP server disabled',
  client_dns_changed: 'Client DNS offer changed',
  nat_disabled: 'Managed NAT disabled',
  client_lan_disabled: 'Client LAN disabled'
};
const settings = [
  ['DHCP server', 'dhcp_server', 'disabled'],
  ['Client DNS offer', 'dhcp_network', 'dns-server'],
  ['Managed NAT', 'nat', 'disabled'],
  ['Client LAN', 'lan', 'disabled']
];
let modeDirty = false;
let pauseDirty = false;
let emergencyOn = false;
let initialHashHandled = false;
let statusRequest = 0;
let pollDelay = 5000;

// Promote the existing activity panel so an already-running dashboard can use
// the new presentation as soon as the browser reloads its static assets.
const activityPanel = byId('latest-heading').closest('section');
byId('overview').querySelector('.lead-grid').before(activityPanel);
activityPanel.querySelector('.eyebrow').textContent = 'RECOVERY ACTIVITY';
const activityStatus = activityPanel.querySelector('div');
activityStatus.setAttribute('role', 'status');
activityStatus.setAttribute('aria-atomic', 'true');

function showActivity(tone, heading, detail) {
  activityPanel.dataset.tone = tone;
  if (byId('latest-heading').textContent !== heading) text('latest-heading', heading);
  if (byId('latest-recovery').textContent !== detail) text('latest-recovery', detail);
}

function renderActivity(live, controls, incidents) {
  if (live.reachability !== 'available' || live.configuration === 'blocked') {
    showActivity('warning', 'Waiting for a reliable router check',
      live.blockers?.join(' · ') || live.message || 'Check router status below.');
    return;
  }
  const incident = incidents.find(row => row.status === 'observed') ||
    incidents.reduce((last, row) => !last || row.resolved_at > last.resolved_at ? row : last, null);
  if (!incident) {
    showActivity('idle', 'Watching for network faults', 'Recovery activity will appear here automatically.');
    return;
  }
  const automatic = incident.action?.startsWith('automatic:');
  const name = faultNames[incident.fault_type] || title(incident.fault_type);
  const prefix = '#' + incident.id + ' · ' + name + ' · ';
  if (incident.status === 'observed') {
    if (incident.config_verified === 0) {
      showActivity('warning', 'Repair could not be verified', prefix + 'See the incident for the router result.');
    } else if (incident.action) {
      showActivity('pending', automatic ? 'Automatic repair started' : 'Manual repair started',
        prefix + 'Waiting for the router verification result.');
    } else {
      const held = controls.emergency_stop === 'true' || controls.paused === 'true';
      const detail = held ? 'Recovery is stopped or paused.' : controls.automation_mode === 'automatic'
        ? 'Waiting for an automatic repair attempt.' : 'Automatic recovery is off.';
      showActivity('pending', 'Fault detected', prefix + detail);
    }
    return;
  }
  const when = new Date(incident.resolved_at).toLocaleString();
  if (incident.config_verified === 1) {
    const timing = incident.duration_ms == null ? '' : ' in ' + incident.duration_ms + ' ms';
    showActivity('verified', automatic ? 'Last automatic repair verified' : 'Last repair verified',
      prefix + 'Router setting restored and checked' + timing + ' · ' + when);
  } else {
    showActivity('idle', 'Last fault cleared', prefix + 'No verified repair recorded · ' + when);
  }
}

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

function setHealth(id, value) {
  const element = byId(id);
  element.classList.remove('good', 'bad', 'warn');
  element.classList.add(
    ['available', 'healthy'].includes(value) ? 'good' :
    ['unavailable', 'fault', 'blocked', 'degraded'].includes(value) ? 'bad' : 'warn'
  );
}

function tag(label, tone) {
  const span = document.createElement('span');
  span.className = 'status-tag ' + tone;
  span.textContent = label;
  return span;
}

function currentValue(record, field) {
  if (!record) return 'Unavailable';
  if (field === 'disabled') return record.disabled === 'false' ? 'Enabled' : record.disabled === 'true' ? 'Disabled' : 'Unknown';
  return record[field] || 'Unavailable';
}

function renderServices(live) {
  const holder = byId('services');
  holder.replaceChildren();
  const resources = live.resources || {};
  const faults = live.faults || [];
  for (const [name, key, field] of settings) {
    const card = document.createElement('div');
    card.className = 'service';
    if (faults.some(fault => fault.resource === key)) card.classList.add('is-alert');
    const label = document.createElement('small');
    label.textContent = name;
    const value = document.createElement('strong');
    value.textContent = currentValue(resources[key], field);
    const detail = document.createElement('span');
    detail.textContent = live.reachability !== 'available' ? 'Router read unavailable' :
      live.configuration === 'blocked' ? 'Needs review' :
      card.classList.contains('is-alert') ? 'Different from baseline' : 'Matches approved baseline';
    card.append(label, value, detail);
    holder.append(card);
  }
}

function renderComparison(live) {
  const holder = byId('comparison-rows');
  holder.replaceChildren();
  const resources = live.resources || {};
  const faults = live.faults || [];
  for (const [name, key, field] of settings) {
    const row = document.createElement('tr');
    const fault = faults.find(item => item.resource === key);
    const state = live.reachability !== 'available' ? 'Router unavailable' :
      live.configuration === 'blocked' ? 'Review required' :
      fault ? 'Different: approved value is ' + (field === 'disabled' ? (fault.expected === 'false' ? 'Enabled' : 'Disabled') : fault.expected) :
      live.configuration === 'healthy' || live.configuration === 'fault' ? 'Matches approved baseline' : 'Not checked';
    for (const value of [name, currentValue(resources[key], field), state]) {
      const cell = document.createElement('td');
      cell.textContent = value;
      row.append(cell);
    }
    holder.append(row);
  }
}

function renderActive(live) {
  const holder = byId('active-faults');
  holder.replaceChildren();
  if (live.reachability !== 'available') {
    const note = document.createElement('p');
    note.textContent = live.message === 'No approved baseline'
      ? 'No approved baseline is available yet. Monitoring cannot compare settings.'
      : 'The router cannot be checked right now. No configuration result is inferred.';
    holder.append(note);
    return;
  }
  const faults = live.faults || [];
  if (!faults.length) {
    const note = document.createElement('p');
    note.textContent = live.configuration === 'blocked' ? 'Automatic repair is blocked until the configuration is reviewed.' : 'No active managed faults detected.';
    holder.append(note);
    return;
  }
  for (const fault of faults) {
    const item = document.createElement('div');
    item.className = 'fault-item';
    const badge = tag('Fault', 'danger');
    const detail = document.createElement('div');
    const heading = document.createElement('strong');
    heading.textContent = faultNames[fault.type] || title(fault.type);
    const description = document.createElement('small');
    description.textContent = live.configuration === 'blocked' ? 'Review required before recovery' : 'NetRevive detected a difference from the approved baseline.';
    detail.append(heading, description);
    item.append(badge, detail);
    holder.append(item);
  }
}

let lastIncidentRows;
function renderIncidents(rows, average) {
  const holder = byId('incident-rows');
  text('incident-total', rows.length + ' recent');
  text('recovery-average', average == null ? 'No verified recovery yet' : Math.round(average) + ' ms');
  const signature = JSON.stringify(rows);
  if (signature === lastIncidentRows) return;
  const openIds = new Set(Array.from(holder.querySelectorAll('details[open]'), item => item.dataset.incidentId));
  const focusedId = holder.contains(document.activeElement)
    ? document.activeElement.closest('details')?.dataset.incidentId : null;
  const fragment = document.createDocumentFragment();
  let focusedSummary;
  if (!rows.length) {
    const row = document.createElement('tr');
    const cell = document.createElement('td');
    cell.colSpan = 6;
    cell.textContent = 'No incidents recorded.';
    row.append(cell);
    fragment.append(row);
  }
  for (const incident of rows) {
    const row = document.createElement('tr');
    const recovery = incident.config_verified === 1 ? 'Restored and checked' :
      incident.config_verified === 0 ? 'Repair not verified' :
      incident.status === 'resolved' ? 'No longer observed' : 'Detected';
    const verification = incident.config_verified === 1
      ? (incident.client_verified === 1 ? 'Router and Ubuntu passed' :
         incident.client_verified === 0 ? 'Router passed; Ubuntu failed' : 'Router passed; Ubuntu not measured')
      : incident.config_verified === 0 ? 'Router readback failed' : 'Not yet verified';
    const fields = [
      formatUtc(incident.detected_at),
      faultNames[incident.fault_type] || title(incident.fault_type),
      recovery,
      verification,
      incident.duration_ms == null ? '—' : incident.duration_ms + ' ms'
    ];
    fields.forEach((value, index) => {
      const cell = document.createElement('td');
      if (index === 2) cell.append(tag(value, incident.config_verified === 1 ? 'success' : incident.config_verified === 0 ? 'danger' : 'warning'));
      else cell.textContent = value;
      row.append(cell);
    });
    const cell = document.createElement('td');
    const details = document.createElement('details');
    details.dataset.incidentId = String(incident.id);
    details.open = openIds.has(details.dataset.incidentId);
    const summary = document.createElement('summary');
    if (details.dataset.incidentId === focusedId) focusedSummary = summary;
    summary.textContent = 'View details';
    const list = document.createElement('ul');
    list.className = 'detail-list';
    const entries = [
      'Incident #' + incident.id,
      'Router record: ' + (incident.resource_id || 'unknown'),
      'Action: ' + (incident.action || 'Observation only'),
      'Configuration: ' + (incident.config_verified === null ? 'not checked' : incident.config_verified ? 'passed' : 'failed'),
      'Client: ' + (incident.client_verified === null ? 'not measured' : incident.client_verified ? 'passed' : 'failed')
    ];
    if (incident.error_message) entries.push('Error: ' + incident.error_message);
    entries.forEach(value => {
      const item = document.createElement('li');
      item.textContent = value;
      list.append(item);
    });
    details.append(summary, list);
    cell.append(details);
    row.append(cell);
    fragment.append(row);
  }
  holder.replaceChildren(fragment);
  lastIncidentRows = signature;
  focusedSummary?.focus({preventScroll: true});
}

function renderSnapshots(rows, baselineId) {
  const holder = byId('snapshot-rows');
  holder.replaceChildren();
  text('baseline-id', baselineId ? 'Approved baseline #' + baselineId : 'No approved baseline');
  if (!rows.length) {
    const row = document.createElement('tr');
    const cell = document.createElement('td');
    cell.colSpan = 4;
    cell.textContent = 'No snapshots captured.';
    row.append(cell);
    holder.append(row);
    return;
  }
  for (const snapshot of rows) {
    const row = document.createElement('tr');
    const values = ['#' + snapshot.id, formatUtc(snapshot.captured_at),
      snapshot.configuration_healthy ? 'Checks passed' : 'Checks failed',
      snapshot.id === baselineId ? 'Approved' : 'Historical'];
    values.forEach((value, index) => {
      const cell = document.createElement('td');
      if (index === 3) cell.append(tag(value, snapshot.id === baselineId ? 'success' : 'neutral'));
      else cell.textContent = value;
      row.append(cell);
    });
    holder.append(row);
  }
}

function renderFaultActions(live) {
  const holder = byId('fault-actions');
  holder.replaceChildren();
  const faults = live.configuration === 'fault' ? (live.faults || []) : [];
  if (!faults.length) {
    const note = document.createElement('p');
    note.className = 'muted';
    note.textContent = 'No approved manual repair is available in the latest router read.';
    holder.append(note);
    return;
  }
  for (const fault of faults) {
    const button = document.createElement('button');
    button.className = 'button button-danger';
    button.type = 'button';
    button.textContent = 'Repair ' + (faultNames[fault.type] || title(fault.type));
    button.onclick = async () => {
      if (!confirm('Restore only ' + fault.property + ' on ' + fault.resource_id + ' to ' + fault.expected + '?')) return;
      try {
        const result = await post('/api/recover', {fault_type: fault.type});
        showMessage(result.config_verified ? 'Router configuration restored and checked. Ubuntu connectivity has not been measured.' : 'Repair was not verified. Check the incident record.');
        await refreshNow();
      } catch (error) { showMessage(error.message); }
    };
    holder.append(button);
  }
}

function renderControls(controls) {
  const mode = controls.automation_mode || 'monitor_only';
  const paused = controls.paused === 'true';
  emergencyOn = controls.emergency_stop === 'true';
  const badge = byId('mode-badge');
  badge.className = 'status-tag ' + (emergencyOn ? 'danger' : paused ? 'warning' : mode === 'automatic' ? 'success' : 'neutral');
  badge.textContent = emergencyOn ? 'Emergency stop' : paused ? 'Paused' : mode === 'automatic' ? 'Automatic' : mode === 'manual' ? 'Manual' : 'Monitor only';
  text('mode-description', emergencyOn ? 'Repair actions are blocked. Monitoring continues.' :
    paused ? 'Recovery is paused. Monitoring continues.' :
    mode === 'automatic' ? 'NetRevive can restore the four approved faults after live checks.' :
    mode === 'manual' ? 'Faults are detected; an operator chooses a repair.' :
    'Faults are detected and recorded. Repairs are off.');
  byId('auto-enable-wrap').classList.toggle('hidden', mode === 'automatic');
  byId('disable-auto').classList.toggle('hidden', mode !== 'automatic');
  text('emergency-label', emergencyOn ? 'Emergency stop is on' : 'Emergency stop is off');
  text('emergency-action', emergencyOn ? 'Resume repairs' : 'Stop repairs');
  byId('emergency-action').classList.toggle('active', emergencyOn);
  if (!modeDirty) byId('mode').value = mode;
  if (!pauseDirty) byId('paused').checked = paused;
}

function render(data) {
  const live = data.live || {};
  const controls = data.controls || {};
  const router = live.router || {};
  const clientCheck = data.client_check;
  const incidents = data.incidents || [];
  const openCount = (data.incident_counts || {}).observed || 0;

  text('reachability', title(live.reachability));
  text('configuration', title(live.configuration));
  text('client', title(live.client_connectivity));
  setHealth('reachability', live.reachability);
  setHealth('configuration', live.configuration);
  setHealth('client', live.client_connectivity);
  text('checked-at', live.checked_at ? 'Checked ' + formatUtc(live.checked_at) : live.message || 'Waiting for router data');
  text('open-incidents', openCount + (openCount === 1 ? ' open incident' : ' open incidents'));
  text('baseline-banner', data.baseline_id ? 'Approved baseline #' + data.baseline_id : 'No approved baseline');

  const lead = byId('lead-panel');
  lead.dataset.state = live.reachability === 'unavailable' ? 'unavailable' : live.configuration || 'unknown';
  if (live.reachability === 'unavailable') {
    text('overview-title', 'Router connection unavailable');
    text('overview-description', 'The router cannot be read. Configuration health is unknown until it responds.');
  } else if (live.configuration === 'healthy') {
    text('overview-title', 'Approved settings are healthy');
    text('overview-description', 'The four monitored settings match the approved baseline.');
  } else if (live.configuration === 'fault') {
    text('overview-title', 'Last router scan detected a fault');
    text('overview-description', 'Recovery activity shows any repair recorded since that scan.');
  } else if (live.configuration === 'blocked') {
    text('overview-title', 'Configuration needs review');
    text('overview-description', 'A safety check blocked automatic repair. Review the reason below.');
  } else {
    text('overview-title', 'Waiting for a complete router read');
    text('overview-description', live.message || 'NetRevive is checking the router.');
  }

  text('client-age', clientCheck
    ? (clientCheck.fresh ? 'Last tested ' : 'Outdated result from ') + formatUtc(clientCheck.checked_at)
    : 'No Ubuntu test imported');
  text('client-detail', clientCheck
    ? (clientCheck.fresh ? 'Latest client report: ' : 'Outdated client report: ') +
      'Address ' + (clientCheck.address || 'none') + ' · Gateway ' + (clientCheck.gateway || 'none') +
      ' · Gateway ping ' + (clientCheck.gateway_ping ? 'passed' : 'failed') +
      ' · Internet ping ' + (clientCheck.internet_ping ? 'passed' : 'failed') +
      ' · DNS ' + (clientCheck.dns_ok ? 'passed' : 'failed') + '.'
    : 'No Ubuntu client report has been imported.');
  text('router-name', router.identity || 'CHR');
  text('version', router.version);
  text('uptime', router.uptime);
  text('cpu', router.cpu_load == null ? '—' : router.cpu_load + '%');
  const total = Number(router.total_memory), free = Number(router.free_memory);
  text('memory', total && Number.isFinite(free)
    ? ((total - free) / 1048576).toFixed(0) + ' / ' + (total / 1048576).toFixed(0) + ' MiB' : '—');
  text('leases', live.bound_leases);
  text('routes', live.route_count);
  renderServices(live);
  renderComparison(live);
  renderActive(live);
  renderActivity(live, controls, incidents);
  renderIncidents(incidents, data.average_recovery_ms);
  renderSnapshots(data.snapshots || [], data.baseline_id);
  renderFaultActions(live);
  renderControls(controls);
  const notes = [...(live.blockers || [])];
  if (live.message && live.reachability === 'unavailable') notes.push(live.message);
  if (live.automation_message) notes.push(live.automation_message);
  const blockers = byId('blockers');
  blockers.textContent = notes.join(' · ');
  blockers.classList.toggle('hidden', !notes.length);
}

async function load() {
  const request = ++statusRequest;
  try {
    const response = await fetch('/api/status', {cache: 'no-store'});
    if (!response.ok) throw new Error('Status request failed');
    const data = await response.json();
    if (request !== statusRequest) return;
    pollDelay = data.controls?.automation_mode === 'automatic' ? 2000 : 5000;
    render(data);
    if (!initialHashHandled) {
      initialHashHandled = true;
      const sectionId = location.hash.slice(1);
      const target = ['overview', 'incidents', 'configurations', 'diagnostics'].includes(sectionId)
        ? byId(sectionId) : null;
      if (target) {
        target.scrollIntoView();
        setSection(sectionId);
      }
    }
  } catch (error) {
    if (request === statusRequest) {
      showActivity('warning', 'Live updates interrupted', 'Reconnecting to the local dashboard automatically.');
    }
  }
}
async function refreshNow() {
  try { await post('/api/refresh'); await load(); }
  catch (error) { showMessage(error.message); }
}

byId('refresh').onclick = refreshNow;
byId('mode').onchange = () => { modeDirty = true; };
byId('paused').onchange = () => { pauseDirty = true; };
byId('enable-auto').onclick = async () => {
  try {
    await post('/api/control', {key: 'automation_mode', value: 'automatic', confirmation: byId('confirmation').value});
    byId('confirmation').value = '';
    byId('auto-setup').open = false;
    modeDirty = false;
    showMessage('Automatic recovery enabled for the four approved settings.');
    await load();
  } catch (error) { showMessage(error.message); }
};
byId('disable-auto').onclick = async () => {
  try {
    await post('/api/control', {key: 'automation_mode', value: 'monitor_only'});
    modeDirty = false;
    showMessage('Automatic recovery is off. Monitoring continues.');
    await load();
  } catch (error) { showMessage(error.message); }
};
byId('emergency-action').onclick = async () => {
  if (emergencyOn && !confirm('Resume recovery actions?')) return;
  const nextStop = !emergencyOn;
  try {
    await post('/api/control', {key: 'emergency_stop', value: String(nextStop)});
    showMessage(nextStop ? 'Emergency stop enabled. Repairs are blocked.' : 'Emergency stop cleared.');
    await load();
  } catch (error) { showMessage(error.message); }
};
byId('save-mode').onclick = async () => {
  const mode = byId('mode').value;
  if (mode === 'automatic') {
    byId('auto-setup').open = true;
    location.hash = '#overview';
    showMessage('Use the confirmation on Overview to enable automatic recovery.');
    return;
  }
  try {
    await post('/api/control', {key: 'automation_mode', value: mode});
    modeDirty = false;
    showMessage('Recovery mode saved.');
    await load();
  } catch (error) { showMessage(error.message); }
};
byId('save-pause').onclick = async () => {
  try {
    await post('/api/control', {key: 'paused', value: String(byId('paused').checked)});
    pauseDirty = false;
    showMessage('Pause setting saved.');
    await load();
  } catch (error) { showMessage(error.message); }
};
byId('import-client').onclick = async () => {
  try {
    const result = await post('/api/client-check', {report: byId('client-report').value.trim()});
    showMessage('Client report imported: ' + result.result + '.');
    byId('client-report').value = '';
    await load();
  } catch (error) { showMessage(error.message); }
};
byId('verify-client').onclick = async () => {
  try {
    const result = await post('/api/verify-client', {incident_id: Number(byId('verify-incident-id').value)});
    showMessage('Incident #' + result.incident_id + ' Ubuntu check: ' + (result.client_verified ? 'passed' : 'failed') + '.');
    await load();
  } catch (error) { showMessage(error.message); }
};

const navLinks = [...document.querySelectorAll('.nav-link')];
function setSection(id) {
  for (const link of navLinks) {
    const active = link.getAttribute('href') === '#' + id;
    link.classList.toggle('active', active);
    if (active) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
  const activeLink = navLinks.find(link => link.getAttribute('href') === '#' + id);
  if (activeLink) text('current-section', activeLink.textContent.trim());
}
navLinks.forEach(link => link.addEventListener('click', () => setSection(link.getAttribute('href').slice(1))));
if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver(entries => {
    const visible = entries.filter(entry => entry.isIntersecting).sort((a, b) => b.intersectionRatio - a.intersectionRatio);
    if (visible[0]) setSection(visible[0].target.id);
  }, {rootMargin: '-10% 0px -65% 0px', threshold: [0, .25, .5]});
  document.querySelectorAll('.page-section').forEach(section => observer.observe(section));
}
async function pollStatus() {
  await load();
  setTimeout(pollStatus, pollDelay);
}
pollStatus();
