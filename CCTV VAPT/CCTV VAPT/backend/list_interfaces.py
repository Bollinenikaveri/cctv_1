import netifaces
import ipaddress

def list_interfaces():
    print("Available Interfaces:")
    for interface in netifaces.interfaces():
        try:
            addrs = netifaces.ifaddresses(interface)
            if netifaces.AF_INET in addrs:
                for addr_info in addrs[netifaces.AF_INET]:
                    ip = addr_info['addr']
                    netmask = addr_info['netmask']
                    print(f"Interface: {interface}")
                    print(f"  IP: {ip}")
                    print(f"  Netmask: {netmask}")
                    try:
                        network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
                        print(f"  Network: {network}")
                    except:
                        pass
                    print("-" * 20)
        except Exception as e:
            print(f"Error reading {interface}: {e}")

if __name__ == "__main__":
    list_interfaces()
