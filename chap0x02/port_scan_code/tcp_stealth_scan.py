from scapy.all import sr1, send, IP, TCP

def tcp_stealth_scan(target_ip, target_ports):
    open_ports = []
    print(f"Stealth scanning {target_ip} for open ports...")
    
    for port in target_ports:
        pkt = IP(dst=target_ip)/TCP(dport=port, flags="S")  # SYN Packet
        response = sr1(pkt, timeout=1, verbose=0)
        
        if response:
            if response.haslayer(TCP):
                if response[TCP].flags == "SA":  # SYN-ACK (Port Open)
                    print(f"Port {port} is OPEN")
                    open_ports.append(port)
                    # Send RST to terminate
                    rst_pkt = IP(dst=target_ip)/TCP(dport=port, flags="R")
                    send(rst_pkt, verbose=0)
                elif response[TCP].flags == "RA":  # RST-ACK (Port Closed)
                    print(f"Port {port} is CLOSED")
            elif response.haslayer(ICMP):
                print(f"Port {port} is FILTERED")
        else:
            print(f"Port {port} is FILTERED or no response")
    
    return open_ports

# Example usage
target_ip = "172.16.111.131"  # Replace with Kali Victim's IP
target_ports = range(8080, 8083)  # Ports to scan (20-29)
open_ports = tcp_stealth_scan(target_ip, target_ports)

print(f"Open ports: {open_ports}")
