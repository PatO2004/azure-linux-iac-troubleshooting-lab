# Azure Linux IaC Troubleshooting Lab

A personal cloud operations lab deploying a Linux web server on Microsoft Azure using Bicep (Infrastructure as Code), Azure Key Vault with RBAC, and a Python health check script—including a documented failure simulation, root-cause investigation, recovery, and full resource teardown.

## Prerequisites
- Azure CLI and Bicep CLI
- Python 3 (standard library)
- An SSH key pair (`~/.ssh/id_rsa.pub`)

## Architecture Overview
- **Compute:** Ubuntu 22.04 LTS Linux VM (`Standard_B1s`) with a System-Assigned Managed Identity
- **Networking:** Virtual Network (`10.0.0.0/16`), Subnet (`10.0.0.0/24`), Static Public IP, and Network Security Group (NSG) allowing inbound SSH (`22`) and HTTP (`80`)
- **Security & IAM:** Azure Key Vault configured with RBAC authorization (`enableRbacAuthorization: true`). Only the VM's Managed Identity is granted the Key Vault Secrets User role—no hard-coded secrets or overly broad access policies.
- **Monitoring / Health Check:** Lightweight Python script (`health_check.py`) using standard libraries to verify HTTP status codes and measure response latency.

## Files in This Repository

| File | Purpose |
| :--- | :--- |
| `main.bicep` | Defines the VNet, NSG, Public IP, NIC, Linux VM, Managed Identity, Key Vault, and RBAC role assignment |
| `health_check.py` | Pings an HTTP endpoint, logs UTC timestamp, status (`HEALTHY` / `DEGRADED` / `UNHEALTHY` / `UNREACHABLE`), and response time in ms |

## How to Deploy

```bash
# 1. Log in to Azure
az login

# 2. Create a resource group
az group create --name rg-iac-lab --location eastus

# 3. Deploy the Bicep template
az deployment group create \
  --resource-group rg-iac-lab \
  --template-file main.bicep \
  --parameters sshPublicKey="$(cat ~/.ssh/id_rsa.pub)"
```

## Architecture & Troubleshooting Lab

Deployed an Azure Linux lab (`rg-iac-lab`) with Bicep (VNet, NSG, Public IP, Key Vault, and Ubuntu VM), fixed a `publicIp.properties.ipAddress` output mismatch, and verified drift recovery with `health_check.py`.

### Live Verification Results

| Stage | Status | Output |
| :--- | :--- | :--- |
| **1. Baseline** | Healthy | `[2026-12-24 19:00:58 UTC] HEALTHY \| http://20.42.18.89 \| HTTP 200 \| 100.7 ms` |
| **2. Simulated Outage** (`AllowHTTP` NSG rule deleted) | Unreachable | `[2026-12-24 19:06:36 UTC] UNREACHABLE \| http://20.42.18.89 \| Error: timed out \| 5039.7 ms` |
| **3. Declarative Recovery** (`main.bicep` redeployed) | Recovered | `[2026-12-24 19:23:12 UTC] HEALTHY \| http://20.42.18.89 \| HTTP 200 \| 104.2 ms` |

### Root-Cause Fix & Cleanup
- **IaC Fix:** Resolved a `publicIp.properties.ipAddress` output mismatch in `main.bicep` prior to verification.
- **Teardown Command:** `az group delete --name rg-iac-lab --yes --no-wait`
- **Verification:** Confirmed `az group exists --name rg-iac-lab` returned `false`, verified zero remaining `iaclab` resources, and purged soft-deleted Key Vault `iaclab-kv-7kcpjl` (`eastus`).
