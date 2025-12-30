from scapy.layers.inet import IP, UDP, ICMP, sr1

def udp_scan(target_ip, target_ports):
    print(f"Starting UDP scan on {target_ip}...")
    for port in target_ports:
        # 创建 UDP 数据包
        pkt = IP(dst=target_ip) / UDP(sport=12345,dport=port) / b"TEST"
        # 发送数据包并等待响应
        response = sr1(pkt, timeout=2, verbose=0)
        
        if response:
            # 如果收到响应并且是 ICMP "端口不可达" 错误
            if response.haslayer(ICMP) and response[ICMP].type == 3 and response[ICMP].code == 3:
                print(f"Port {port} is CLOSED (ICMP Port Unreachable)")
            else:
                # 收到其他类型的响应（可能是服务响应）
                print(f"Port {port} is OPEN or FILTERED (ICMP or other response received)")
        else:
            # 没有响应，端口开放或被过滤
            print(f"Port {port} is OPEN or FILTERED (no response received)")

# Example usage
udp_scan("172.16.111.131", range(8080, 8083))
