const csrf = document.querySelector('meta[name="csrf-token"]').content;
const byId = id => document.getElementById(id);
const text = (id, value) => { byId(id).textContent = value ?? '—'; };
const title = value => (value || 'unknown').replaceAll('_', ' ');
let controlsInitialized = false;

async function post(url, body = {}) {
  const response = await fetch(url, {method:'POST', headers:{'Content-Type':'application/json','X-CSRF-Token':csrf}, body:JSON.stringify(body)});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
  return data;
}
function showMessage(message) { const box=byId('control-message'); box.textContent=message; box.classList.remove('hidden'); }
function setTone(id, value) {
  const el=byId(id); el.classList.remove('good','bad','warn');
  el.classList.add(['available','healthy'].includes(value)?'good':['unavailable','fault','blocked'].includes(value)?'bad':'warn');
}
function renderServices(resources={}) {
  const holder=byId('services'); holder.replaceChildren();
  const rows=[['DHCP server',resources.dhcp_server,'disabled'],['Client DNS offer',resources.dhcp_network,'dns-server'],['Managed NAT',resources.nat,'disabled'],['Client LAN',resources.lan,'disabled']];
  for(const [name,record,field] of rows){
    const card=document.createElement('div'); card.className='service';
    const small=document.createElement('small');small.textContent=name;
    const strong=document.createElement('strong');strong.textContent=record ? (field==='disabled'?(record.disabled==='false'?'Enabled':'Disabled'):(record[field]||'Unavailable')):'Unavailable';
    const span=document.createElement('span');span.textContent=record ? `${record.name||record.comment||record.address||'record'} · ${record['.id']||'no ID'}`:'No unique record';
    card.append(small,strong,span);holder.append(card);
  }
}
function renderIncidents(rows){
  const holder=byId('incident-rows');holder.replaceChildren();text('incident-total',`${rows.length} recent`);
  if(!rows.length){const tr=document.createElement('tr'),td=document.createElement('td');td.colSpan=8;td.className='muted';td.textContent='No incidents recorded.';tr.append(td);holder.append(tr);return;}
  for(const row of rows){const tr=document.createElement('tr');
    for(const value of [row.id,title(row.fault_type),row.resource_id,row.detected_at,row.status,row.config_verified===null?'Not checked':row.config_verified?'Pass':'Fail',row.client_verified===null?'Not measured':row.client_verified?'Pass':'Fail',row.action||'Observation only']){const td=document.createElement('td');td.textContent=value??'—';tr.append(td);}holder.append(tr);}
}
function renderSnapshots(rows,baselineId){const holder=byId('snapshot-rows');holder.replaceChildren();text('baseline-id',baselineId?`Baseline #${baselineId}`:'No baseline');
  for(const row of rows){const tr=document.createElement('tr');for(const value of [`#${row.id}`,row.captured_at,row.configuration_healthy?'Checks passed':'Checks failed',row.id===baselineId?'Approved':'Historical']){const td=document.createElement('td');td.textContent=value;tr.append(td);}holder.append(tr);}
}
function renderFaults(faults){const holder=byId('fault-actions');holder.replaceChildren();
  if(!faults.length){const p=document.createElement('p');p.className='muted';p.textContent='No repairable fault in the latest read.';holder.append(p);return;}
  for(const fault of faults){const button=document.createElement('button');button.className='button';button.textContent=`Repair ${title(fault.type)} (${fault.resource_id})`;button.onclick=async()=>{if(!confirm(`Restore only ${fault.property} on ${fault.resource_id} to ${fault.expected}?`))return;try{const result=await post('/api/recover',{fault_type:fault.type});showMessage(result.config_verified?'Configuration restored. Client connectivity not measured.':'Repair did not verify. See incident history.');await refreshNow();}catch(e){showMessage(e.message);}};holder.append(button);}}
function render(data){const live=data.live||{},controls=data.controls||{},router=live.router||{};
  text('reachability',title(live.reachability));setTone('reachability',live.reachability);
  text('configuration',title(live.configuration));setTone('configuration',live.configuration);
  text('client',title(live.client_connectivity));text('open-incidents',(data.incident_counts||{}).observed||0);
  setTone('client',live.client_connectivity==='healthy'?'healthy':live.client_connectivity==='degraded'?'fault':'unknown');
  const check=data.client_check;
  text('client-age',check?`${check.source} · ${check.fresh?'Current':'Stale'} at ${check.checked_at}`:'Requires independent Ubuntu diagnostic');
  text('client-detail',check?`Address ${check.address}; gateway ${check.gateway}; gateway ping ${check.gateway_ping?'pass':'fail'}; internet ping ${check.internet_ping?'pass':'fail'}; DNS ${check.dns_ok?'pass':'fail'}.`:'No client report imported.');
  text('checked-at',live.checked_at?`Last checked ${live.checked_at}`:(live.message||'Waiting for first poll'));
  text('router-name',router.identity||'CHR');text('version',router.version);text('uptime',router.uptime);text('cpu',router.cpu_load==null?'—':`${router.cpu_load}%`);
  const total=Number(router.total_memory),free=Number(router.free_memory);text('memory',total&&free?`${((total-free)/1048576).toFixed(0)} / ${(total/1048576).toFixed(0)} MiB`:'—');
  text('leases',live.bound_leases);text('routes',live.route_count);renderServices(live.resources||{});renderIncidents(data.incidents||[]);renderSnapshots(data.snapshots||[],data.baseline_id);
  text('recovery-average',data.average_recovery_ms==null?'No verified recovery yet':`${Math.round(data.average_recovery_ms)} ms`);
  renderFaults(live.configuration==='fault'?(live.faults||[]):[]);
  if(!controlsInitialized){byId('mode').value=controls.automation_mode||'monitor_only';byId('paused').checked=controls.paused==='true';byId('emergency').checked=controls.emergency_stop==='true';controlsInitialized=true;}text('mode-badge',title(controls.automation_mode));
  const blockers=byId('blockers');const notes=[...(live.blockers||[])];if(live.message&&live.reachability==='unavailable')notes.push(live.message);if(live.automation_message)notes.push(live.automation_message);
  blockers.textContent=notes.join(' · ');blockers.classList.toggle('hidden',!notes.length);
}
async function load(){try{const response=await fetch('/api/status',{cache:'no-store'});render(await response.json());}catch(e){showMessage(`Dashboard refresh failed: ${e.message}`);}}
async function refreshNow(){try{await post('/api/refresh');await load();}catch(e){showMessage(e.message);}}
byId('refresh').onclick=refreshNow;
byId('save-mode').onclick=async()=>{try{await post('/api/control',{key:'automation_mode',value:byId('mode').value,confirmation:byId('confirmation').value});showMessage('Mode saved.');await load();}catch(e){showMessage(e.message);}};
byId('save-pause').onclick=async()=>{try{await post('/api/control',{key:'paused',value:String(byId('paused').checked)});showMessage('Pause control saved.');await load();}catch(e){showMessage(e.message);}};
byId('save-emergency').onclick=async()=>{try{await post('/api/control',{key:'emergency_stop',value:String(byId('emergency').checked)});showMessage('Emergency stop saved.');await load();}catch(e){showMessage(e.message);}};
byId('import-client').onclick=async()=>{try{const result=await post('/api/client-check',{report:byId('client-report').value.trim()});showMessage(`Client report imported: ${result.result}.`);byId('client-report').value='';await load();}catch(e){showMessage(e.message);}};
byId('verify-client').onclick=async()=>{try{const result=await post('/api/verify-client',{incident_id:Number(byId('verify-incident-id').value)});showMessage(`Incident #${result.incident_id} client check: ${result.client_verified?'pass':'fail'}.`);await load();}catch(e){showMessage(e.message);}};
load();setInterval(load,5000);
