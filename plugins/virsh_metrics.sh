#!/bin/bash

# Plugin to collect KVM/VM metrics using virsh
# Outputs in Prometheus Exposition Format

# 1. Host-level Metrics
echo "# HELP kvm_total_vms Total number of VMs defined"
echo "# TYPE kvm_total_vms gauge"
echo "kvm_total_vms $(virsh list --all --name | wc -l)"

echo "# HELP kvm_running_vms Number of running VMs"
echo "# TYPE kvm_running_vms gauge"
echo "kvm_running_vms $(virsh list --state-running --name | wc -l)"

# 2. Per-VM Metrics
# We iterate over all defined VMs
for vm in $(virsh list --all --name); do
    # Get domain info
    # Note: virsh dominfo can be slow if many VMs exist.
    
    # State (running=1, shutoff=5, etc.)
    state=$(virsh domstate "$vm" | awk '{print $1}')
    
    # CPU count
    cpu=$(virsh dominfo "$vm" | grep "CPU(s):" | awk '{print $2}')
    
    # Memory (in KiB, converted to bytes for standard Prometheus units)
    mem_kib=$(virsh dominfo "$vm" | grep "Used memory:" | awk '{print $3}')
    mem_bytes=$((mem_kib * 1024))
    
    # Metrics output
    # Using labels for VM identification
    echo "kvm_vm_cpu{vm=\"$vm\"} $cpu"
    echo "kvm_vm_memory_bytes{vm=\"$vm\"} $mem_bytes"
    
    # State mapping (simple approach: 1 for running, 0 for others)
    [ "$state" == "running" ] && status=1 || status=0
    echo "kvm_vm_running{vm=\"$vm\"} $status"
done
