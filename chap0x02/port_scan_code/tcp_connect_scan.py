from scapy.all import sr1, IP, TCP

def tcp_connect_scan(target_ip, target_ports):
    open_ports = []
    print(f"Scanning {target_ip} for open ports...")
    
    for port in target_ports:
        pkt = IP(dst=target_ip)/TCP(dport=port, flags="S")
        response = sr1(pkt, timeout=1, verbose=0)
        
        if response:
            if response.haslayer(TCP):
                if response[TCP].flags == "SA":  # SYN-ACK
                    print(f"Port {port} is OPEN")
                    open_ports.append(port)
                elif response[TCP].flags == "RA":  # RST-ACK
                    print(f"Port {port} is CLOSED")
            elif response.haslayer(ICMP):
                print(f"Port {port} is FILTERED")
        else:
            print(f"Port {port} is FILTERED or no response")
    
    return open_ports

# Example usage
target_ip = "172.16.111.131"  # Replace with Kali Victim's IP
target_ports = range(8080, 8083)  # Ports to scan (20-29)
open_ports = tcp_connect_scan(target_ip, target_ports)

print(f"Open ports: {open_ports}")
