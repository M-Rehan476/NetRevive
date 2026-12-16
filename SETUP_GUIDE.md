# NetRevive setup guide

**Status:** VirtualBox installation stage completed and CLI verified 2026-12-15. The lab VMs are not created or validated. Perform virtual network changes only after reviewing them with the student and receiving approval. Guide one verified stage at a time. Use a normal user account for VirtualBox operation. Do not attach the client internal network to a bridged or physical adapter. VMware and its VMs remain untouched.

## 0. Storage reassessment

At the latest inspection, D: (NTFS workspace drive) had 16.43 GiB free; C: had 11.59 GiB. The earlier 30 GiB free-space target is **withdrawn as a requirement**. [Oracle's release directory](https://download.virtualbox.org/virtualbox/7.2.22/) lists the Windows installer at about 170 MB; installed size is not yet measured. [MikroTik's CHR guide](https://manual.mikrotik.com/docs/getting-started/installation-and-upgrade/install/chr-installation/) specifies a 128 MiB disk image, 256 MiB minimum RAM and 512 MiB recommended. [Ubuntu's 24.04 Server requirements](https://ubuntu.com/os/docs/latest/reference/hardware/system-requirements/) list 5 GiB minimum **virtual disk capacity** for ISO installs, while its [24.04.5 Server ISO](https://releases.ubuntu.com/24.04/) is about 3.8 GiB. A Desktop ISO already in Downloads is about 5.9 GiB; leave it untouched and do not use it for this lean Server client.

**Proposed physical-space budget, not a measured outcome:** keep the new Server ISO on C: (~3.8 GiB), install VirtualBox on C: (installer ~0.17 GiB, installed footprint to measure), place the CHR image and a dynamically allocated Ubuntu disk on D:. Give Ubuntu a **12 GiB virtual capacity**; this is its ceiling, not space reserved immediately. An initial minimal install may occupy roughly 5–8 GiB physical space; this estimate must be measured. Allow ~0.2 GiB for CHR, ~0.5 GiB for project/database/log growth, and preserve at least ~4 GiB free on D: while testing. Thus D:'s 16.43 GiB appears **plausibly sufficient** for the initial lab without deleting files, but snapshots, package updates and logs could exhaust it. Keep an eye on both drives and stop before D: drops below 4 GiB. The application and Python packages are expected to be much smaller than VM data; exact sizes are unverified.

To recheck in **Windows PowerShell**:

```powershell
Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter,FileSystem,@{Name='FreeGB';Expression={[math]::Round($_.SizeRemaining/1GB,2)}}
```

Expected: a table of drives and free GiB. If access is denied, inspect each drive's Properties in File Explorer. Recheck after each download/VM installation. Do not delete unrelated files. The actual VirtualBox footprint and Ubuntu disk use will be recorded after installation.

## 1. Verify existing tools before installing

Open a **new VS Code PowerShell terminal** (a new terminal may have refreshed PATH):

```powershell
python --version
py -3.12 --version
git --version
```

Expected Python `3.12.10` and Git `2.52.0.windows.1` or other compatible versions. On this inspected shell, `python`, `py` and `git` were not in PATH, but these direct commands worked:

```powershell
& 'C:\Users\OMEN 16\AppData\Local\Programs\Python\Python312\python.exe' --version
& 'C:\Users\OMEN 16\AppData\Local\Programs\Python\Python312\python.exe' -m pip --version
& 'C:\Program Files\Git\cmd\git.exe' --version
```

No Python or Git reinstall is needed for Phase 1. In a future session, use the direct Python path to create a project `.venv`; once activated, `python` will point to it. If the direct interpreter fails, obtain Python from [Python's official Windows downloads](https://www.python.org/downloads/windows/) and follow its [Windows guide](https://docs.python.org/3/using/windows.html). Choose a supported 64-bit Python version and select launcher/PATH integration if the installer offers it. Do not install a second Python merely to fix this shell's PATH. Git installer, if genuinely needed on another machine: [official Git for Windows](https://git-scm.com/download/win).

## 2. Install/verify Oracle VirtualBox (first installation stage; approval required)

**Why:** runs the approved CHR and Ubuntu isolated lab. No conventional installation or VirtualBox host-only adapter was found. Windows reports firmware virtualization enabled (`True`) and a running host hypervisor. [Oracle documents VirtualBox operation with Hyper-V](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/AdvancedTopics.html), with possible performance loss; verify by actually booting a VM later. Do not disable Hyper-V, Memory Integrity, Credential Guard or VMware to work around an untested concern.

As checked 2026-12-15, Oracle lists **VirtualBox 7.2.22** for Windows. In a browser, open [Oracle's official download page](https://www.oracle.com/virtualization/technologies/vm/downloads/virtualbox-downloads.html), select **Windows Installer** under **Oracle VirtualBox Base Packages – 7.2.22**, and save `VirtualBox-7.2.22-175245-Win.exe`. This is about 170 MB. Confirm that the download source is `download.virtualbox.org` and the publisher in Windows Properties → Digital Signatures is Oracle. Do not download the Extension Pack for this project.

**Actual procedure/outcome:** downloaded `VirtualBox-7.2.22-175245-Win.exe` to Downloads from Oracle. Its SHA-256 matched [Oracle's published value](https://download.virtualbox.org/virtualbox/7.2.22/SHA256SUMS), `afd0ff1656cbe04ed88ce619594ae021419d97cce89fa9bdc443e9a963f1713f`, and Windows reported a valid Oracle America, Inc. signature. Launched the installer with an administrator prompt. The student completed the elevated wizard and clicked Finish. Installer exit code was 0. VirtualBox is in the default `C:\Program Files\Oracle\VirtualBox` location. No security settings or VMware VMs were changed. For another computer, double-click the downloaded signed installer in **File Explorer**, accept the Windows administrator prompt, keep the core application and networking/host-only feature on **Custom Setup**, accept Oracle network-driver prompts, then click **Install** and **Finish**. The driver may briefly interrupt connectivity. USB, Python bindings and Extension Pack are not required for this lab. If a different installer page or options appear, capture that window before choosing.

After installation, in **Windows PowerShell**:

```powershell
& 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe' --version
& 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe' list vms
& 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe' list hostonlyifs
ipconfig /all
route print -4
```

Expected: a 7.2 version string, VM inventory (possibly empty), host-only interface list (possibly empty until created), and network/route output. If the executable is elsewhere, locate it from VirtualBox Manager's installation folder. If VirtualBox fails to start, note the exact error; verify hardware virtualization and Windows hypervisor compatibility using Oracle's installation/troubleshooting docs before changing any host security or hypervisor setting. Do not change existing VMs.

**Actual verification:** `VBoxManage --version` returned `7.2.22r175245`; `list vms` returned no registered VMs; `list hostonlyifs` returned an up adapter at `192.168.56.1/24`. `list dhcpservers` revealed VirtualBox DHCP enabled on that management network with pool `192.168.56.101-.254`. It must be disabled or reconciled before router attachment; no lab/client DHCP has been configured. `list hostonlynets` gave an unknown-subcommand error on this build, so use `list hostonlyifs` and `list dhcpservers` for verification. Installed files measured 0.231 GiB; C: free 11.13 GiB and D: free 16.43 GiB after installation.

Also measure actual installed size in **Windows PowerShell**: `(Get-ChildItem 'C:\Program Files\Oracle\VirtualBox' -Recurse -File | Measure-Object Length -Sum).Sum / 1GB`. Expected: a numeric GiB value; record it in ENVIRONMENT.md. This command reads files only.

## 3. Obtain CHR and WinBox (after storage/VirtualBox approval)

Download a **RouterOS v7 CHR VDI** for VirtualBox, preferably the current long-term v7 channel (v7.24.8 on 2026-12-15), from [MikroTik CHR downloads](https://mikrotik.com/download/chr). [MikroTik CHR installation guidance](https://manual.mikrotik.com/docs/getting-started/installation-and-upgrade/install/chr-installation/) identifies the VDI format. Extract the ZIP; the `.vdi` is a virtual disk, not an executable installer. Choose x86-64, not arm64, for this AMD laptop. Record the selected release before VM creation. CHR licensing and any throughput limit should be checked on the running VM; do not claim a license state now.

**Actual image preparation:** downloaded `https://download.mikrotik.com/routeros/7.24.8/chr-7.24.8.vdi.zip` into ignored `D:\SNA LAB PROJECT\lab-assets`, then extracted `chr-7.24.8.vdi` there. ZIP was 45,222,124 bytes; extracted VDI file was 53,478,400 bytes. `VBoxManage showmediuminfo` recognized it as a dynamic VDI with 128 MiB virtual capacity and 51 MiB on disk. This verifies image format, not that RouterOS boots or that its license is usable.

Download WinBox from [MikroTik's official WinBox page](https://mikrotik.com/download/winbox/). It is needed for initial router administration. A portable copy may already exist; verify the executable's source and version before downloading. WinBox is not itself evidence that a CHR VM exists. Never save its password in project files.

**Actual WinBox preparation:** a targeted search of Downloads, Desktop and the project found no WinBox executable or Ubuntu Server ISO. Downloaded official WinBox v4.5 Windows 64-bit ZIP from `https://download.mikrotik.com/routeros/winbox/4.5/WinBox_Windows.zip` to ignored `lab-assets\winbox`, then extracted `WinBox.exe`. Windows reports a valid SIA Mikrotīkls signature and file version 4.5. WinBox has not yet been opened or connected to the router.

## 4. Create isolated VMs (separate approved Phase 2 work)

In VirtualBox Manager, create `NetRevive-Router` with the extracted CHR VDI on the approved storage path. Start with modest resources (proposed 1 vCPU, 256–512 MiB RAM; confirm RouterOS release requirements). Configure three adapters: 1 **NAT** (WAN), 2 **Internal Network** named exactly `NetRevive-LAN`, 3 **Host-only Adapter** (management). Then create `NetRevive-Client` from the current [Ubuntu Server LTS ISO](https://ubuntu.com/download/server) with a proposed 2 GiB RAM, 1–2 vCPU and dynamically allocated disk sized according to the official [Ubuntu Server requirements](https://ubuntu.com/os/docs/latest/reference/hardware/system-requirements/). Its only active adapter should be **Internal Network**, name `NetRevive-LAN`. Use the [Ubuntu installation tutorial](https://ubuntu.com/server/docs/installation/) for installer screens. Do not enable bridged networking. Treat resource allocations as proposals until storage and available RAM are checked.

**Actual router VM procedure (approved and completed):** in **Windows PowerShell**, used the installed `VBoxManage.exe` to disable the pre-existing VirtualBox DHCP service on host-only management, then created and booted the new router VM. The management DHCP check returned `Enabled: No`. These are the commands for reproducing that setup on a fresh host after checking the host-only adapter name and address; do not rerun `createvm` on the existing VM:

```powershell
$v = 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
& $v dhcpserver modify --interface='VirtualBox Host-Only Ethernet Adapter' --disable
& $v createvm --name 'NetRevive-Router' --ostype 'Linux_64' --basefolder 'D:\SNA LAB PROJECT\lab-vms' --register
& $v modifyvm 'NetRevive-Router' --memory=512 --cpus=1 --firmware=bios --nic1=nat --nic2=intnet --intnet2='NetRevive-LAN' --nic3=hostonly --host-only-adapter3='VirtualBox Host-Only Ethernet Adapter'
& $v storagectl 'NetRevive-Router' --name 'SATA' --add sata --controller IntelAhci
& $v storageattach 'NetRevive-Router' --storagectl 'SATA' --port 0 --device 0 --type hdd --medium 'D:\SNA LAB PROJECT\lab-assets\chr-7.24.8.vdi'
& $v modifyvm 'NetRevive-Router' --boot1=disk --boot2=none --boot3=none --boot4=none
& $v showvminfo 'NetRevive-Router' --details
& $v startvm 'NetRevive-Router' --type gui
```

Expected: VM registered; `showvminfo` reports NIC1 NAT, NIC2 internal `NetRevive-LAN`, NIC3 host-only; visible console reaches `MikroTik 7.24.8 (long-term)` and `CHR Login:`. This result was observed. The VirtualBox MACs are NIC1 `08:00:27:AE:B8:98`, NIC2 `08:00:27:7F:E7:DF`, NIC3 `08:00:27:F8:E5:55`; still match them to RouterOS interface names inside the guest before issuing IP commands. VirtualBox DHCP on management is off. Initial login is performed by the student in the **MikroTik console**, using `admin` with an initially blank password, then setting a strong private password when prompted. At the license question, type `n` and Enter to skip displaying the license text. Do not share or document the password. After login, use `/interface ethernet print detail` to map the MACs.

**Actual management/WinBox verification:** RouterOS output matched ether1=NIC1 NAT, ether2=NIC2 internal LAN, ether3=NIC3 host-only. The student set `192.168.56.10/24` on ether3 from the authenticated **MikroTik console**. Windows PowerShell `ping -n 4 192.168.56.10` returned 4/4 and `arp -a` associated `.10` with ether3 MAC. WinBox v4.5 connected privately to that IP using `admin` and the student-set password; no password was stored in project files. RouterOS WinBox IP service was restricted to management using `/ip service set winbox address=192.168.56.0/24`. RouterOS displayed a deprecation warning for the old `address` keyword, but readback `/ip service print detail where name=winbox` showed `available-from=192.168.56.0/24`; Windows TCP 8291 remained reachable. For future RouterOS versions, check `/ip service` help for the preferred `available-from` syntax before repeating the setting. This does not configure LAN DHCP, DNS, NAT rules or REST.

**Actual Ubuntu VM creation:** the following were run in **Windows PowerShell** after checking storage and guest type. The VM is under ignored `lab-vms`; its only NIC is the isolated internal network. The dynamic VDI has 12 GiB virtual capacity and occupied only 2 MiB before installation. Do not rerun `createvm` or `createmedium` against this existing VM. The initial 2 vCPU setting was later changed to **1 vCPU** after the Ubuntu installer stalled; use `--cpus=1` when reproducing on this host.

```powershell
$v = 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
& $v createvm --name 'NetRevive-Client' --ostype 'Ubuntu_64' --basefolder 'D:\SNA LAB PROJECT\lab-vms' --register
& $v modifyvm 'NetRevive-Client' --memory=2048 --cpus=2 --firmware=bios --nic1=intnet --intnet1='NetRevive-LAN' --nic2=none --nic3=none --nic4=none
& $v createmedium disk --filename 'D:\SNA LAB PROJECT\lab-vms\NetRevive-Client\NetRevive-Client.vdi' --size 12288 --format VDI --variant Standard
& $v storagectl 'NetRevive-Client' --name 'SATA' --add sata --controller IntelAhci
& $v storageattach 'NetRevive-Client' --storagectl 'SATA' --port 0 --device 0 --type hdd --medium 'D:\SNA LAB PROJECT\lab-vms\NetRevive-Client\NetRevive-Client.vdi'
& $v storageattach 'NetRevive-Client' --storagectl 'SATA' --port 1 --device 0 --type dvddrive --medium emptydrive
& $v modifyvm 'NetRevive-Client' --boot1=dvd --boot2=disk --boot3=none --boot4=none
& $v showvminfo 'NetRevive-Client' --details
```

**Ubuntu ISO acquisition completed:** BITS job `NetRevive Ubuntu Server ISO` downloaded `ubuntu-24.04.5-live-server-amd64.iso` from [Ubuntu's official release directory](https://releases.ubuntu.com/24.04/) to Windows Downloads. After completion, its SHA-256 matched [Ubuntu's SHA256SUMS](https://releases.ubuntu.com/24.04/SHA256SUMS): `97f3d7ffb032c3eb3b23d2c8be9cc76e60c2c1f2c0146ba5ba9fe01cafae0fd8`. The existing Desktop ISO was not used.

**Actual installation stage:** after checksum verification, attached the Server ISO to `NetRevive-Client` DVD port 1 in **Windows PowerShell** and started the VM:

```powershell
$v = 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
$iso = 'C:\Users\OMEN 16\Downloads\ubuntu-24.04.5-live-server-amd64.iso'
& $v storageattach 'NetRevive-Client' --storagectl 'SATA' --port 1 --device 0 --type dvddrive --medium $iso
& $v startvm 'NetRevive-Client' --type gui
```

**Actual installer choices and result:** [Canonical's screen-by-screen guide](https://canonical-subiquity.readthedocs-hosted.com/en/latest/tutorial/screen-by-screen.html) was used as reference. Selected English/US keyboard, standard Server, continued without a network lease, blank proxy, default mirror, no online installer update, and the entire **12 GiB VirtualBox disk shown inside the VM** with ext4 `/`, no LVM/encryption. Created local `netrevive` account and `netrevive-client` hostname; password was given to the student in chat only. Skipped Ubuntu Pro and optional SSH. Installation completed. At the reboot prompt, ejected ISO from the running VM with `VBoxManage storageattach 'NetRevive-Client' --storagectl 'SATA' --port 1 --device 0 --type dvddrive --medium emptydrive`, then pressed Enter. Ubuntu 24.04.5 LTS booted and local login succeeded. With 2 vCPUs, the installer had stalled at `Loading essential drivers`; 1 vCPU resolved it without changing host settings. The installed guest initially had `enp0s3` down because no DHCP existed during installation; the persistent fix and test are below.

**Actual isolated LAN setup:** after rechecking no host route for `10.77.20.0/24` and confirming host-only DHCP disabled, read-only CHR queries showed no pre-existing ether2 address, DHCP server, pool, or NAT rule. In the authenticated RouterOS console, configured:

```routeros
/ip address add address=10.77.20.1/24 interface=ether2
/ip pool add name=netrevive-pool ranges=10.77.20.100-10.77.20.200
/ip dhcp-server network add address=10.77.20.0/24 gateway=10.77.20.1 dns-server=1.1.1.1
/ip dhcp-server add name=netrevive-dhcp interface=ether2 address-pool=netrevive-pool lease-time=1h disabled=no
/ip firewall nat add chain=srcnat src-address=10.77.20.0/24 out-interface=ether1 action=masquerade comment=netrevive-managed-nat
```

These commands are the historical setup record; check for existing objects before repeating them. DHCP is confined to the internal `NetRevive-LAN` interface. The RouterOS DNS service itself was not opened to remote requests; Ubuntu uses the DHCP-supplied external resolver. In Ubuntu, created `/etc/netplan/01-netrevive.yaml` with mode 600:

```yaml
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: true
```

Ran `sudo netplan generate` and `sudo netplan apply`. Ubuntu `ip -br address` showed `10.77.20.200/24`; `ip route` showed default via `10.77.20.1`. CHR `/ip dhcp-server lease print` showed a bound lease for `netrevive-client` at `.200` and MAC `08:00:27:68:90:3E`. Ubuntu gateway and `1.1.1.1` pings each succeeded 3/3, and `getent ahostsv4 example.com` returned IPv4 records. Windows management ping to `192.168.56.10` remained 4/4. Actual VDI file length was 2.991 GiB after installation; D: had 13.27 GiB free.

Oracle's [network mode reference](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/networkingdetails.html) explains why internal networking is guest-to-guest only and host-only networking provides a separate host/guest path. After creation, use `VBoxManage showvminfo "NetRevive-Router"` and `VBoxManage showvminfo "NetRevive-Client"` in **Windows PowerShell** to check adapter modes and MAC addresses. In the **MikroTik terminal** use `/interface ethernet print detail` and match observed MAC addresses; do not assume `ether1/2/3` meanings. Record the mapping before any IP or DHCP commands.

## 5. Recheck subnets before assigning IPs

Proposed management: `192.168.56.1/24` host and `.10/24` router. Proposed LAN: `10.77.20.1/24` router, DHCP `10.77.20.100-200`. Current active host routes did not overlap, but after VirtualBox installation rerun `ipconfig /all` and `route print -4` in **Windows PowerShell**, inspect VirtualBox's host-only network and DHCP settings, and compare any existing VM/VPN routes. If conflict appears, choose new subnets and update documentation before configuration. Ensure VirtualBox host-only DHCP does not interfere with management addressing and that the RouterOS LAN DHCP is confined to `NetRevive-LAN`.

## 6. Router REST and Python read-only probe

Initial router management should use the isolated host-only link. The [RouterOS REST API reference](https://help.mikrotik.com/docs/spaces/ROS/pages/47579162/REST%2BAPI) says REST requires the RouterOS web service (`www-ssl`, or `www` from v7.9). Prefer HTTPS with a validated certificate; if HTTP is necessary during isolated development, restrict it to host-only and never expose it on WAN/client LAN. Verify actual version, service access restrictions and API credentials before coding. Do not paste credentials into commands or docs.

**Actual REST setup (2026-12-15):** CHR 7.24.8 already had `www` active with no source restriction. In the authenticated RouterOS console, set `available-from=192.168.56.0/24` on `www` and confirmed readback. Under `/ip service webserver`, disabled `index-plain`, `webfig-plain`, `graphs-plain`, `crl-plain`, `scep-plain` and `acme-plain`; `rest-plain=yes` remained. A host-only HTTP REST identity request returned `CHR`. Per the [current MikroTik REST guide](https://manual.mikrotik.com/docs/developer-guides/rest-api/), created a custom group with **read,api,rest-api** only, then a `netrevive-monitor` user limited to `192.168.56.1/32`. A random account password is in the ignored local `.env`; it is never in this guide or source. The user read all required live menus. HTTP Basic is temporary on the isolated host-only link; add a trusted HTTPS certificate before any broader access.

The project-local Python environment was created with the existing Python 3.12.10 executable, then Requests 2.34.2, python-dotenv 1.2.4 and Pytest 9.2.0 were installed. The current read-only probe runs from **Windows PowerShell** in `D:\SNA LAB PROJECT`:

```powershell
& '.\.venv\Scripts\python.exe' -m netrevive.probe
& '.\.venv\Scripts\python.exe' -m pytest -q
```

Expected from the verified lab: Router `CHR`, RouterOS `7.24.8 (long-term)`, live uptime/CPU/memory, resource counts, and `Live read-only REST probe completed`. The current suite passes 18 focused/mock tests. The probe performs no writes. `.env.example` lists the needed settings; copy it to `.env` only when reproducing and create a dedicated account on that router. `.env`, `.venv`, downloads and VMs are ignored by Git. The project has local commits and has not been pushed.

## 7. Capture a baseline candidate (Phase 5)

From **Windows PowerShell** in `D:\SNA LAB PROJECT`, with CHR running and the restricted REST account configured in ignored `.env`:

```powershell
& '.\.venv\Scripts\python.exe' -m netrevive.capture
& '.\.venv\Scripts\python.exe' -m pytest -q
```

The capture makes read-only REST calls, selects only named nonsecret resources, checks the lab identities and managed properties, and stores a numbered snapshot in ignored `netrevive.sqlite3`. The capture does not test client connectivity, perform repairs, or approve a baseline. If RouterOS is unreachable, it reports the connection failure and does not create a snapshot. An enabled NAT rule may omit `disabled=false` in REST; the snapshot normalizes that known behavior. The first live capture on 2026-12-15 was candidate #1. After explicit student approval, a fresh matching live capture became approved snapshot #2. [BASELINE_REVIEW.md](BASELINE_REVIEW.md) records the exact selected values. Any future baseline replacement requires a fresh review, healthy latest snapshot, and explicit approval note. Automatic recovery remains disabled.

The read-only detector can be run with `& '.\.venv\Scripts\python.exe' -m netrevive.monitor`. It compares against approved snapshot #2. A successful live read can open, refresh, or resolve deduplicated observation incidents; it does not repair settings or test client connectivity. Blocked reads and router outages leave incidents unchanged. Mocked tests cover the four supported faults, safety blockers, simulated router outage, and incident lifecycle; the suite passes 21 tests. The first live monitor pass after approval reported router reachable, configuration healthy, and zero incidents.

## 8. Local dashboard and guarded recovery code

Flask 3.1.3 is pinned in `requirements.txt` and installed only in the project `.venv`. From PowerShell at `D:\SNA LAB PROJECT`, run `& '.\.venv\Scripts\python.exe' -m netrevive.dashboard`, then open `http://127.0.0.1:5000/`. The server binds to localhost, with debug and reloader disabled. A background loop reads the real router every ten seconds; the page refreshes its display every five seconds. The page shows router reachability, selected configuration health, and client connectivity separately, plus topology, metrics, managed services, snapshots, incidents, controls, and operator-imported Ubuntu diagnostics. A client report is current for two minutes and then marked stale; no guest agent is installed.

The SQLite default remains `monitor_only`. Manual or automatic repair code permits only the four named resources and properties from approved baseline #2. It rechecks the live router before PATCH, enforces a cooldown and attempt cap, then reads back the configuration and records an incident verification. Pause and emergency stop block repair. The dashboard requires a session request token for state-changing POST requests and rejects nonlocal Host headers. Automatic mode requires an exact confirmation phrase and a separately configured recovery account. The browser cannot submit a RouterOS path or arbitrary command.

The student specifically approved a custom `netrevive-repair` group with `read,write,api,rest-api` only and `netrevive-recovery` user limited to source `192.168.56.1/32`. The random distinct password exists only in ignored `.env` under `ROUTEROS_RECOVERY_USERNAME` and `ROUTEROS_RECOVERY_PASSWORD`; never paste it into source or documentation. RouterOS group write permission is broad, so the application's fixed PATCH allowlist is a separate guardrail. Host-only REST login and restricted group/user readbacks were verified. All four named manual fault/repair paths passed live tests on CHR, with four configuration-verified incidents and final baseline health. Independent post-repair client lease, route, gateway/internet ping, and DNS checks also passed. Automatic mode remains off; the dashboard can display a fresh operator-imported client report without changing past incident verification. See [DEMO_GUIDE.md](DEMO_GUIDE.md) for the reproducible demo and [VIVA_GUIDE.md](VIVA_GUIDE.md) for a plain-English explanation.

## 9. Restart the existing lab after Windows shuts down

In VirtualBox, start `NetRevive-Router` and start or resume `NetRevive-Client`. Then run the dashboard command from section 8 in an open PowerShell window. If starting it as a hidden Windows process, redirect both standard output and standard error to files. Redirecting only standard error caused Flask to exit while printing its startup banner during a verified restart.

Open `http://127.0.0.1:5000/` and wait for a complete router poll. On this laptop, confirm the router shows **available**, configuration shows **healthy**, the approved baseline is **#2**, and the mode is **Monitor only**. On a fresh setup, use the baseline number from that installation's reviewed capture. A saved Ubuntu client report may show **stale** after restart. Run the independent checks in [DASHBOARD_OPERATING_GUIDE.md](DASHBOARD_OPERATING_GUIDE.md) for a current result.

## 10. Prepare a separate lab installation

The Git checkout contains the application, tests and guides. The VM images, Python environment, credentials and SQLite state are local to each installation.

1. Provision the isolated topology in sections 2–5. Confirm the WAN, internal LAN and host-only interface roles by matching the VM NIC MAC addresses to RouterOS. Keep recovery in Monitor only during setup.
2. Create the two source-restricted RouterOS accounts described in sections 6 and 8. Set their local credentials in `.env`. Install the pinned Python requirements and run the read-only `netrevive.probe`.
3. Review the interface MAC constants in `netrevive/snapshot.py` and the exact record IDs and property allowlist in `netrevive/routeros.py`. Compare them with the new lab's read-only RouterOS records. A newly created router can allocate different IDs and MAC addresses. Any differences require reviewed lab-specific configuration before recovery.
4. Run `netrevive.capture` against the new router. Review the sanitized records and all 12 configuration checks, then establish independent Ubuntu gateway, internet and DNS results. After the student explicitly approves that snapshot, use `netrevive.database.approve_baseline` with its actual ID and the approval note. The function accepts only the most recent healthy capture. See [BASELINE_REVIEW.md](BASELINE_REVIEW.md) for the approval record from this lab.
5. Start the dashboard and confirm healthy monitoring. The existing live demo helpers require this project's management address and approved baseline #2, so recheck their preconditions before using them on a separate installation.

### Approve a reviewed capture

For a new lab, capture the router configuration and review the printed snapshot ID and all 12 checks. Confirm Ubuntu traffic independently before asking the student to approve that exact capture. After approval, run these commands in the project directory. Use the ID from your own capture.

```powershell
$reviewedId = Read-Host 'Approved snapshot ID'
$approvalNote = Read-Host 'Record the explicit approval for this snapshot'
& '.\.venv\Scripts\python.exe' -c 'import sys; from netrevive.database import connect, approve_baseline; db = connect(); approve_baseline(db, int(sys.argv[1]), approval_note=sys.argv[2]); db.close()' $reviewedId $approvalNote
& '.\.venv\Scripts\python.exe' -m netrevive.monitor
```

### Reproducibility result

On 2026-12-16 a tracked-source export installed its dependencies in a new Python 3.12 environment. `pip check` and all 46 tests passed. The fresh dashboard served all four sections and its assets over loopback. A new SQLite database started in Monitor only and left the healthy first capture unapproved. To verify the approved path against the same CHR, the check reused the already approved baseline #2 in the new database and obtained healthy live status. The test used the existing read-only account in memory. Provisioning new router and Ubuntu VMs remains a separate test.

Future **VS Code PowerShell terminal** commands after Phase 2/3, from `D:\SNA LAB PROJECT`:

```powershell
& 'C:\Users\OMEN 16\AppData\Local\Programs\Python\Python312\python.exe' -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
```

Expected: Python 3.12.x from the virtual environment. If activation is blocked by execution policy, use `.\.venv\Scripts\python.exe` directly; do not weaken system policy. Install Flask, Requests, python-dotenv and Pytest only when implementing the application, pin recorded versions, and keep `.venv`, `.env`, SQLite data and VM images out of Git.
