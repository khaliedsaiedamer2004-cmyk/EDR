# 01 — Phase 01 and Phase 02: isolated virtual environment

## Network contract

| Item | Original local baseline |
|---|---|
| Kali | 10.10.250.5/24, interface eth0 |
| Windows | VIP-WKS01, 10.10.250.20/24 |
| Subnet | 10.10.250.0/24 |
| Network type | VirtualBox Internal Network |
| Internal network name | Must match on both VMs; P25-LAB was proposed, actual name needs owner verification |
| Default gateway / external DNS | None on isolated lab interfaces |
| HTTP service | Kali 10.10.250.5:8080 |

### Phase 01: create the machines

1. Install VirtualBox on the physical host. Put VM storage on a drive with adequate free space.
2. Import/install Kali and a licensed Windows 10 VM. Use the owner-provided VM configuration and exact installation media if available. Record VBox version, guest OS build, RAM, CPU, disk allocation and ISO SHA256. The original Kali reported 8.4 GiB usable RAM and a 30G root filesystem (13G available at the last check); that is not an exact VirtualBox allocation specification. Do not copy that allocation blindly to a weaker host.
3. Power off each VM before changing VirtualBox settings. In Settings > Network, attach the intended adapter to **Internal Network**, select the same network name on both. Disable other adapters for the isolated lab. Avoid Bridged and NAT adapters in the protected/vulnerable environment. Disable permanent shared folders, shared clipboard and drag-and-drop. Temporarily use an authorized shared folder only for file transfer, then remove it.
4. Boot Windows. In administrator PowerShell on the **guest**, set hostname if different and reboot:

```powershell
Rename-Computer -NewName "VIP-WKS01" -Restart
```

5. Use an administrator account for configuration and a standard lab account `vipuser` where needed. On a fresh guest, create it using a prompted password, not a hardcoded password:

```powershell
$pw = Read-Host "Set a unique lab-only password" -AsSecureString
New-LocalUser -Name "vipuser" -Password $pw
Get-LocalGroupMember -Group Administrators
```

If it already exists, do not recreate it. Confirm `vipuser` is not an administrator. Original account was enabled and non-admin; an interactive login as `vipuser` was not verified. Record account names locally; never publish passwords.
6. Create the Windows directory and snapshots after configuration. Use descriptive snapshot names. The original Kali snapshot was confirmed; full Windows snapshot history was not confirmed.

```powershell
New-Item -ItemType Directory -Force -Path C:\EdrSim
```

### Phase 02: network configuration

**Kali terminal** — inspect the actual active internal connection before modifying it:

```bash
ip -br a
nmcli -t -f NAME,DEVICE connection show --active
```

Use NetworkManager (`nm-connection-editor` or `nmcli`) to set the internal adapter to manual IPv4 10.10.250.5/24, no gateway and no DNS. For the confirmed connection only, replace `YOUR_INTERNAL_CONNECTION` with its exact name:

```bash
sudo nmcli con mod 'YOUR_INTERNAL_CONNECTION' ipv4.method manual ipv4.addresses 10.10.250.5/24 ipv4.gateway '' ipv4.dns '' ipv4.never-default yes ipv6.never-default yes
sudo nmcli con up 'YOUR_INTERNAL_CONNECTION'
ip -br a
ip route
ip route get 1.1.1.1
```

Expected: only the internal IPv4 route and no route to the external test address. Link-local IPv6 may exist; verify no other default routes using `ip -6 route`. These checks are route inspection, not a proof of every possible isolation path.

**Windows guest administrator PowerShell** — inspect the internal adapter name:

```powershell
Get-NetAdapter
Get-NetIPConfiguration
```

Original adapter name was `Ethernet` at the isolated checkpoint. If your adapter name differs, substitute its confirmed name:

```powershell
netsh interface ipv4 set address name="Ethernet" static 10.10.250.20 255.255.255.0 none
Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ResetServerAddresses
ipconfig /all
route print -4
```

The Windows firewall remains enabled. If the narrowly scoped rule does not exist, create it once (administrator guest PowerShell):

```powershell
New-NetFirewallRule -DisplayName "P25 Lab ICMP" -Direction Inbound -Protocol ICMPv4 -IcmpType 8 -RemoteAddress 10.10.250.5 -Action Allow
```

Inspect `Get-NetFirewallRule -DisplayName "P25 Lab ICMP"` and `Get-NetFirewallProfile`. Do not disable the firewall or add broad inbound rules.

### Verify both directions

Kali: `ping -c 4 10.10.250.20`; Windows: `ping -n 4 10.10.250.5`. Expect replies and zero loss under normal local operation. Check `ip neigh` / `arp -a`, `ip route` / `route print -4`, and verify other NICs and shared folders are disabled. Save screenshots privately. Original Kali and Windows MAC addresses were different from those of a newly generated VM; do not require a MAC match unless using an authorized exact disk/VM copy.

### After a shutdown

Verify IP and routes before starting a service. Use Kali Terminal 1 for the local HTTP policy service and Terminal 2 for development. Windows guest PowerShell is a separate environment. `-c` is Linux ping count; `-n` is Windows ping count.
