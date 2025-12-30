from scapy.all import IP, TCP, UDP, ICMP, sr1, send
import argparse


# 定义各类扫描方法并返回结果字符串
def tcp_connect_scan(target_ip, target_port):
    """
    执行TCP Connect扫描。
    :param target_ip: 目标IP地址
    :param target_port: 目标端口
    :return: 扫描结果字符串
    """
    response = sr1(IP(dst=target_ip)/TCP(dport=target_port, flags="S"), timeout=1, verbose=0)
    if response is None:
        return "filtered"
    elif response.haslayer(TCP):
        if response.getlayer(TCP).flags == 0x12:  # SYN-ACK
            send(IP(dst=target_ip)/TCP(dport=target_port, flags="R"), verbose=0)
            return "open"
        elif response.getlayer(TCP).flags == 0x14:  # RST-ACK
            return "closed"
    return "unknown"


def tcp_stealth_scan(target_ip, target_port):
    """
    执行TCP Stealth扫描。
    :param target_ip: 目标IP地址
    :param target_port: 目标端口
    :return: 扫描结果字符串
    """
    response = sr1(IP(dst=target_ip)/TCP(dport=target_port, flags="S"), timeout=1, verbose=0)
    if response is None:
        return "filtered"
    elif response.haslayer(TCP):
        if response.getlayer(TCP).flags == 0x12:  # SYN-ACK
            send(IP(dst=target_ip)/TCP(dport=target_port, flags="R"), verbose=0)
            return "open"
        elif response.getlayer(TCP).flags == 0x14:  # RST-ACK
            return "closed"
    return "unknown"


def tcp_xmas_scan(target_ip, target_port):
    """
    执行TCP Xmas扫描。
    :param target_ip: 目标IP地址
    :param target_port: 目标端口
    :return: 扫描结果字符串
    """
    response = sr1(IP(dst=target_ip)/TCP(dport=target_port, flags="FPU"), timeout=1, verbose=0)
    if response is None:
        return "filtered or open"
    elif response.haslayer(TCP) and response.getlayer(TCP).flags == 0x14:  # RST-ACK
        return "closed"
    return "unknown"


def tcp_fin_scan(target_ip, target_port):
    """
    执行TCP Fin扫描。
    :param target_ip: 目标IP地址
    :param target_port: 目标端口
    :return: 扫描结果字符串
    """
    response = sr1(IP(dst=target_ip)/TCP(dport=target_port, flags="F"), timeout=1, verbose=0)
    if response is None:
        return "filtered or open"
    elif response.haslayer(TCP) and response.getlayer(TCP).flags == 0x14:  # RST-ACK
        return "closed"
    return "unknown"


def tcp_null_scan(target_ip, target_port):
    """
    执行TCP Null扫描。
    :param target_ip: 目标IP地址
    :param target_port: 目标端口
    :return: 扫描结果字符串
    """
    response = sr1(IP(dst=target_ip)/TCP(dport=target_port, flags=""), timeout=1, verbose=0)
    if response is None:
        return "filtered or open"
    elif response.haslayer(TCP) and response.getlayer(TCP).flags == 0x14:  # RST-ACK
        return "closed"
    return "unknown"


def udp_scan(target_ip, target_port):
    """
    执行UDP扫描。
    :param target_ip: 目标IP地址
    :param target_port: 目标端口
    :return: 扫描结果字符串
    """
    response = sr1(IP(dst=target_ip)/UDP(dport=target_port), timeout=2, verbose=0)
    if response is None:
        return "open or filtered"
    elif response.haslayer(ICMP):
        if response.getlayer(ICMP).type == 3 and response.getlayer(ICMP).code == 3:
            return "closed"
        else:
            return "filtered"
    return "unknown"


def scan_all(target_ip, target_port):
    """
    执行所有类型的扫描。
    :param target_ip: 目标IP地址
    :param target_port: 目标端口
    :return: 包含所有扫描结果的字典
    """
    scan_types = {
        "TCP Connect Scan": tcp_connect_scan,
        "TCP Stealth Scan": tcp_stealth_scan,
        "TCP Xmas Scan": tcp_xmas_scan,
        "TCP FIN Scan": tcp_fin_scan,
        "TCP Null Scan": tcp_null_scan,
        "UDP Scan": udp_scan
    }

    results = {}
    for scan_name, scan_func in scan_types.items():
        print(f"Executing {scan_name} on port {target_port}...")
        result = scan_func(target_ip, target_port)
        results[scan_name] = result

    return results


def main():
    """
    主函数，解析命令行参数并执行扫描。
    """
    parser = argparse.ArgumentParser(description="Port scanner using different scan techniques")
    parser.add_argument('--target-ip', type=str, required=True, help='Target IP address for scanning')
    parser.add_argument('--target-ports', type=str, required=True, help='Target ports (comma separated)')
    args = parser.parse_args()

    target_ip = args.target_ip
    target_ports = [int(p) for p in args.target_ports.split(',')]

    print(f"Scanning {target_ip} on ports {target_ports} using multiple scan types...\n")

    results = {}
    for port in target_ports:
        print(f"Scanning port {port}...")
        port_results = scan_all(target_ip, port)
        results[port] = port_results
        for scan_type, result in port_results.items():
            print(f"  {scan_type}: {result}")
        print("-" * 40)

    print("\nCapture packets with Wireshark or tcpdump during scanning for analysis.")

    # 将扫描结果保存到文件
    with open('all_scan_results.txt', 'w') as f:
        f.write(f"Scan results for {target_ip}:\n")
        for port, port_results in results.items():
            f.write(f"Port {port}:\n")
            for scan_type, result in port_results.items():
                f.write(f"  {scan_type}: {result}\n")
            f.write("-" * 40 + "\n")
    print("\nResults saved to all_scan_results.txt")


if __name__ == "__main__":
    main()
