#!/usr/bin/env python3
import libvirt
import sys

def get_libvirt_metrics():
    try:
        conn = libvirt.openReadOnly(None)
        if conn is None:
            print("# ERROR: Failed to open connection to the hypervisor")
            return

        domains = conn.listAllDomains()
        for domain in domains:
            name = domain.name()
            state, maxmem, mem, ncpu, cputime = domain.info()
            
            # Simple metrics output
            print(f'libvirt_domain_memory_bytes{{domain="{name}"}} {mem * 1024}')
            print(f'libvirt_domain_vcpu_count{{domain="{name}"}} {ncpu}')
            print(f'libvirt_domain_state{{domain="{name}"}} {state}')

        conn.close()
    except libvirt.libvirtError as e:
        print(f'# ERROR: libvirt error: {e}')
    except Exception as e:
        print(f'# ERROR: unexpected error: {e}')

if __name__ == "__main__":
    get_libvirt_metrics()
