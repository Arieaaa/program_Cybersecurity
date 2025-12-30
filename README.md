# 基于 VirtualBox 的网络攻防基础环境搭建

## 实验目的
* 掌握 VirtualBox 虚拟机的安装与使用；
* 掌握 VirtualBox 的虚拟网络类型和按需配置；
* 掌握 VirtualBox 的虚拟硬盘多重加载；

## 实验环境
以下是本次实验需要使用的网络节点说明和主要软件举例：
* VirtualBox 虚拟机
* 攻击者主机（Attacker）：Kali Rolling 2019.2
* 网关（Gateway, GW）：Debian Buster
* 靶机（Victim）：From Sqli to shell / xp-sp3 / Kali

## 实验要求
* 虚拟硬盘配置成多重加载，效果如下图所示；
![alt text](./pics/vb-exp-layout.jpg)
* 搭建满足如下拓扑图所示的虚拟机网络拓扑；
![alt text](./pics/vb-multi-attach.jpg)
* 完成以下网络连通性测试；
    * [√] 靶机可以直接访问攻击者主机
    * [√] 攻击者主机无法直接访问靶机
    * [√] 网关可以直接访问攻击者主机和靶机
    * [√] 靶机的所有对外上下行流量必须经过网关
    * [√] 所有节点均可以访问互联网

## 实验内容

### 虚拟硬盘配置成多重加载
![alt text](./pics/多重挂载.jpg)
* 将debian，kali，xp的硬盘均如上图配置，方便之后新建多个虚拟机节省内存空间。

### 搭建满足如下拓扑图所示的虚拟机网络拓扑
![alt text](./pics/vb-exp-layout.jpg)
* 将原有的kali配置为攻击者主机，网卡设置为
![alt text](./pics/攻击者主机.jpg)
![alt text](./pics/攻击机ip.jpg)
* 将原有的debian配置为网关，网卡设置为：
![alt text](./pics/网关.jpg)
![alt text](./pics/网关ip.jpg)
* 将原有的windowsxp配置为子网1里的靶机xp：
![alt text](./pics/内网1xp.jpg)
![alt text](./pics/内网1xp_ip.jpg)
* 新建子网2靶机xp，子网2靶机debian和子网1靶机kali，介质选择已经配置好多重加载的对应磁盘，网卡配置如下：
![alt text](./pics/内网2xp.jpg)
![alt text](./pics/内网2xp_ip.jpg)
![alt text](./pics/内网2debian.jpg)
![alt text](./pics/靶机debian的ip.jpg)
![alt text](./pics/内网1kali.jpg)
![alt text](./pics/靶机kali的ip.jpg)
* <b>ip地址汇总<b>：

    | 设备名称 | IP地址 | 系统 | 角色 |
    | --- | --- | --- | --- |
    | 攻击者主机 | 10.0.2.4 | Kali-Linux-2024.2 | 攻击者 |
    | 网关 (子网1)| 172.16.111.1 | Debian10 | 网关 |
    | 网关 (子网2)| 172.16.222.1 | Debian10 | 网关 |
    | 网关 (NAT网络)| 10.0.2.15 | Debian10 | 网关 |
    | 靶机1(子网1) | 172.16.111.144 | Windows XP | 靶机 |
    | 靶机2(子网1) | 172.16.111.131| Kali-Linux-2024.2 | 靶机 |
    | 靶机1(子网2) | 172.16.222.143| Windows XP | 靶机 |
    | 靶机2(子网2) | 172.16.222.120 | Debian10 | 靶机 |

### 启动各靶机、网关和攻击者主机进行连通性测试
* 测试：靶机可以直接访问攻击者主机
    * 靶机xp访问攻击者主机：<br>
    ![alt text](./pics/靶机可以ping通攻击者主机.jpg)
    * 靶机debian访问攻击者主机<br>
    ![alt text](./pics/靶机debian连通攻击者.jpg)
    * 靶机kali访问攻击者主机<br>
    ![alt text](./pics/靶机kali连通攻击者主机.jpg)
* 测试：攻击者主机无法直接访问靶机
    * 攻击者无法直接访问靶机xp<br>
    ![alt text](./pics/攻击者主机无法ping通靶机.jpg)
    * 攻击者无法直接访问靶机debian<br>
    ![alt text](./pics/攻击者无法连通debian靶机.jpg)
    * 攻击者无法直接访问靶机kali<br>
    ![alt text](./pics/攻击者无法连通kali主机.jpg)
* 测试：网关可以访问攻击者主机和靶机
    * 网关可以访问攻击者主机<br>
    ![alt text](./pics/网关可以访问攻击者主机.jpg)
    * 网关可以访问靶机xp<br>
    ![alt text](./pics/网关可以访问靶机.jpg)
    * 网关可以访问靶机debian<br>
    ![alt text](./pics/网关可以连通debian靶机.jpg)
    * 网关可以访问靶机kali<br>
    ![alt text](./pics/网关可以连通kali靶机.jpg)
* 测试：靶机的所有对外上下行流量必须经过网关
    * 使用命令
    ```
    echo 1 > /proc/sys/net/ipv4/ip_forward
    ```
    * 或者编辑 /etc/sysctl.conf 文件，添加或修改以下行：
    ```
    net.ipv4.ip_forward=1
    ```
    * 然后执行`sysctl -p`应用更改，来启用debian的ip转发
    * 执行网络抓包工具`tcpdump -i enp0s9/enp0s10 -n`来监听通过enp0s9子网1或enp0s10子网2的数据包
    ![alt text](./pics/监控命令.jpg)
    ![alt text](./pics/网关监控靶机上下行流量.jpg)
    ![alt text](./pics/网关监控内网2靶机的上下行流量.jpg)
* 测试：所有节点均可以访问互联网
    * 攻击者可以访问互联网<br>
    ![alt text](./pics/攻击者主机可以连通外网.jpg)
    * 网关可以访问互联网
    ![alt text](./pics/网关可以访问外网.jpg)
    * 靶机xp可以访问互联网
    ![alt text](./pics/靶机可以连通外网.jpg)
    * 靶机debian可以访问互联网
    ![alt text](./pics/靶机debian连通外网.jpg)
    * 靶机kali可以访问互联网<br>
    ![alt text](./pics/靶机kali连通外网.jpg)

### kali中的docker网络连通性实验

#### docker环境配置
* 在 Kali Linux 上安装 docker
    ```
    sudo apt update

    sudo apt install -y docker.io

    sudo systemctl enable docker --now

    ```
    ![alt text](pics/docker安装.jpg)
* 检测是否已经正确安装docker<br>
![alt text](pics/docker安装检测.jpg)

#### 实验准备
* 将容器仓库克隆到本地
    ```git clone https://github.com/c4pr1c3/cyberrangeslim```
    ![alt text](pics/赋予权限并克隆仓库.jpg)
* 执行`bash up.sh`部署docker,之后执行`docker ps`检测四台容器是否正常启动<br>
![alt text](pics/更新加速源并拉取.jpg)
![alt text](pics/容器运行状态.jpg)
* 安装 docker-network-graph 子模块并进行容器网络拓扑可视化
    * 参照[附录2](https://github.com/c4pr1c3/cyberrangeslim?tab=readme-ov-file#%E9%99%84%E5%BD%95-2docker-network-graph-%E5%AD%90%E6%A8%A1%E5%9D%97%E4%BD%BF%E7%94%A8%E6%96%B9%E6%B3%95)安装 docker-network-graph 子模块
    ![alt text](pics/拉取子模块源码并安装pipenv.jpg)
    ![alt text](pics/安装graphviz.jpg)
    * 查看渲染的容器网络图<br>
    ![alt text](pics/渲染图.jpg)

#### 实验内容
* 查看各docker容器的ip
![alt text](<pics/查看docker ip.jpg>)
* 开始进行连通性测试
    * 靶机可以直接访问攻击者主机<br>
    ![alt text](pics/靶机可以访问攻击者主机.jpg)
    * 攻击者主机无法直接访问靶机<br>
    ![alt text](pics/攻击者主机无法直接访问靶机.jpg)
    * 网关可以直接访问攻击者主机和靶机<br>
    ![alt text](pics/网关可以直接访问攻击者主机和靶机.jpg)
    * 靶机的所有对外上下行流量必须经过网关
        * 想要使用tcpdump监听上下行流量需要先修改cyberrangeslim目录下的yml文件
        ![alt text](pics/修改yml文件.jpg)
        * 执行`tcpdump -i inner-0`监听inner-0网络的上下流量
        ![alt text](pics/上下行流量经过网关.jpg)
    * 所有节点均可以访问互联网
    ![alt text](pics/主机均能连通外网.jpg)

## 遇到的问题及解决方案
* 一开始启动xp虚拟机时，在命令行中运行`ipconfig`命令，返回的ip地址只有0，0，0，0。
解决方案：关闭xp防火墙,防火墙阻止了网卡的dhcp服务获取ip，导致xp无法正确获取ip地址。
* 执行`bash up.sh`时报错，网络请求超时无法部署docker
解决方案：执行`vim /etc/docker/daemon.json`命令,在daemon.json文件中添加镜像加速配置
![alt text](pics/镜像源.jpg)
刷新配置文件并重启docker服务后部署成功<br>
![alt text](pics/更新加速源并拉取.jpg)