#!/bin/bash

# Plugin to collect KVM/VM metrics using virsh
# Outputs in JSON format for the Custom Exporter

echo "["
first=true

# Helper to print objects
print_obj() {
    if [ "$first" = false ]; then echo ","; fi
    echo "$1"
    first=false
}

# 1. Host-level Metrics
total_vms=$(virsh list --all --name | sed '/^$/d' | wc -l)
running_vms=$(virsh list --state-running --name | sed '/^$/d' | wc -l)

print_obj '{"metric_name": "kvm_total_vms", "value": '$total_vms', "type": "gauge", "help": "Total number of VMs defined"}'
print_obj '{"metric_name": "kvm_running_vms", "value": '$running_vms', "type": "gauge", "help": "Number of running VMs"}'

# 2. Per-VM Metrics
for vm in $(virsh list --all --name); do
    state=$(virsh domstate "$vm" | awk '{print $1}')
    cpu=$(virsh dominfo "$vm" | grep "CPU(s):" | awk '{print $2}')
    mem_kib=$(virsh dominfo "$vm" | grep "Used memory:" | awk '{print $3}')
    mem_bytes=$((mem_kib * 1024))
    
    [ "$state" == "running" ] && status=1 || status=0
    
    print_obj '{"metric_name": "kvm_vm_cpu", "value": '$cpu', "type": "gauge", "help": "CPU cores", "labels": {"vm": "'$vm'"}}'
    print_obj '{"metric_name": "kvm_vm_memory_bytes", "value": '$mem_bytes', "type": "gauge", "help": "Memory usage in bytes", "labels": {"vm": "'$vm'"}}'
    print_obj '{"metric_name": "kvm_vm_running", "value": '$status', "type": "gauge", "help": "Running status (1=running, 0=other)", "labels": {"vm": "'$vm'"}}'
done

echo "]"
