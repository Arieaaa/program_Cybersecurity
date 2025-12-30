from scapy.all import sr1, send, IP, TCP

def tcp_xmas_scan(target_ip, target_ports):
    print(f"Xmas scanning {target_ip} for open ports...")
    for port in target_ports:
        pkt = IP(dst=target_ip)/TCP(dport=port, flags="FPU")  # Xmas packet
        response = sr1(pkt, timeout=1, verbose=0)
        
        if response:
            if response.haslayer(TCP) and response[TCP].flags == "RA":
                print(f"Port {port} is CLOSED")
            else:
                print(f"Port {port} is FILTERED")
        else:
            print(f"Port {port} is OPEN or FILTERED")

# Example usage
tcp_xmas_scan("172.16.111.131", range(8080, 8083))
