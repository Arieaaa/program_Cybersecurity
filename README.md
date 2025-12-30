# 第九章实验：入侵检测

## 实验目的
- 理解入侵检测的相关定义和基本原理，熟练掌握入侵检测的关键技术和工具

## 实验环境
- `kali-linux-2024.2-virtualbox`虚拟机
- `ssh`工具

## 实验要求
- [x] `IDS`与防火墙的联动防御方式相比`IPS`方式防御存在哪些缺陷？是否存在相比较而言的优势？
- [x] 使用`Suricata`代替`Snort`，重复本实验
- [x] 配置`Suricata`为`IPS`模式，重复`实验四`

## 实验内容

### Snort安装
```bash
# 禁止在apt安装时弹出交互式配置界面
export DEBIAN_FRONTEND=noninteractive

apt install snort
```
![alt text](pics/安装snort.png)
安装完成后，查看`snort`的版本：
![alt text](pics/snort版本.png)

### 网络拓扑
网络拓扑信息如下：
| 主机名称 | IP地址 | 网卡配置 | 执行操作 |
| ------ | ------ | ------ | ------ |
| kali_attacker | 192.168.56.104 |  HOST-ONLY | 运行`nmap`扫描 kali_victim |
| kali_victim | 192.168.56.105 | HOST-ONLY | 运行`snort`和`guardian.pl` |

### Snort
Snort（包括 Snort 3）仍然提供三种主要的运行模式：嗅探模式、入侵检测模式（IDS）和入侵防御模式（IPS），但是Snort3中，一些命令行参数的使用与Snort2不同。

#### **1. 嗅探模式（Sniffer Mode）**
- **功能**：嗅探模式下，Snort 只会捕获网络上的流量并将其显示到屏幕上，不进行任何检测或日志记录。
- **适用场景**：用于实时查看网络流量，调试或快速了解网络状况。
- **运行方式**：启动 Snort 时使用 `-v` 参数，例如：
  ```bash
  snort -i eth0 -v
  ```
  - `-i eth0` 指定网络接口。
  - `-v` 表示以嗅探模式显示数据包头信息。

如果需要查看完整的数据包（包括负载），可以加 `-d` 参数：
  ```bash
  snort -i eth0 -v -d
  ```

#### **2. 入侵检测模式（IDS Mode）**
- **功能**：Snort 在 IDS 模式下会捕获流量并对其进行分析，与规则库匹配，检测是否存在恶意行为或入侵活动。检测到的结果会记录到日志或生成警报。
- **适用场景**：适用于监控网络中的潜在威胁，不会主动拦截流量。
- **运行方式**：配置 Snort 规则并启动，例如：
  ```bash
  snort -c /path/to/snort.conf -i eth0
  ```
  - `-c /path/to/snort.conf` 指定配置文件路径。
  - `-i eth0` 指定监听的网络接口。

日志或警报会写入配置文件中指定的路径

#### **3. 入侵防御模式（IPS Mode）**
- **功能**：Snort 在 IPS 模式下不仅会检测流量，还可以通过主动阻止恶意流量来保护网络。
- **适用场景**：适合需要实时防护的网络环境，通常与防火墙或路由器配合使用。
- **运行方式**：IPS 模式需要使用 `-Q` 参数（启用内联模式）并与防火墙规则结合，例如：
  ```bash
  snort -c /path/to/snort.conf -Q --daq afpacket --daq-var interface=eth0
  ```
  - `-Q` 启用内联模式。
  - `--daq afpacket` 指定使用 DAQ（数据采集框架）驱动，如 `afpacket`。

Snort 会根据规则采取动作（如丢弃、修改或转发数据包）。

#### **不同模式对比**
| 模式         | 功能                  | 是否主动防护 | 适用场景                                |
|--------------|-----------------------|--------------|-----------------------------------------|
| 嗅探模式      | 仅捕获和显示流量       | 否           | 测试、调试、流量分析                    |
| 入侵检测模式  | 检测威胁并生成警报     | 否           | 被动检测，适合威胁监控                  |
| 入侵防御模式  | 检测威胁并拦截恶意流量 | 是           | 主动防护，适合需要实时安全防护的网络环境 |

Snort 的运行模式可以通过命令行参数动态选择

### 实验一:配置snort为嗅探模式
1. **以命令行模式输出嗅探结果**
    ```bash
    sudo snort -q -v -L dump -i eth1
    ```
    - **`-q`** 静默操作，不显示版本欢迎信息和初始化信息
    - **`-v`** 进入嗅探模式
    - **`-L dump`** 将嗅探到的数据包输出命令行中
    - **`-i eth1`** 指定监听的网卡
    ![alt text](pics/配置snort为嗅探模式（命令行输出）.png)
2. **以pcap文件模式输出嗅探结果**
    ```bash
    sudo snort -i eth1 -v -L pcap    
    ```
    - **`-i eth1`** 指定监听的网卡
    - **`-v`** 进入嗅探模式
    - **`-L pcap`** 将嗅探到的数据包输出到pcap文件中
    ![alt text](pics/配置snort为嗅探模式（日志输出）.png)
    - 还可以添加`-l`参数，指定日志输出路径，没有参数则直接输出到当前目录下
    ![alt text](pics/日志输出结果.png)

### 实验二:配置并启用snort内置规则
- 
   ```bash
   sudo snort -c /etc/snort/snort.lua -i eth1 -A alert_fast -s 65535 -k none
   ```
   - **`-c /etc/snort/snort.lua`**：
      - 指定 Snort 的主配置文件路径，这里是 `/etc/snort/snort.lua`。
      - `snort.lua` 是 Snort 3 使用的 Lua 脚本配置文件。

   - **`-i eth1`**：
      - 指定要监听的网络接口，`eth1` 是目标接口。

   - **`-A alert_fast`**：
      - 指定报警输出模式，这里选择 `alert_fast`，即快速报警格式。

   - **`-s 65535`**：
      - 设置捕获数据包的 Snap Length（抓包长度）。
      - `65535` 是最大值，确保捕获完整数据包，而不仅是头部。

   - **`-k none`**：
      - 关闭数据包校验和验证。
- 还可以加上`-l`参数加日志目录来输出日志文件

### 实验三:自定义snort规则
- 教学wiki中给的命令(以`$EXTERNAL_NET`和`$HTTP_SERVERS`等变量为例)是 Snort 2.x 的传统用法，而 Snort 3 引入了新的配置格式和规则管理方式，需要做一些调整以适配 Snort 3 的语法和使用方式。
   ```bash
   #适配Snort3的语法
   alert tcp any any -> any 80 (msg:"Access Violation has been detected on /etc/passwd"; flags:A+; content:"/etc/passwd"; sid:1000001; rev:1;)   #检测 HTTP 流量中是否存在尝试访问敏感文件 /etc/passwd 的行为，防止信息泄露。
   alert tcp any any -> any 80 (msg:"Possible too many connections toward my http server"; sid:1000002; rev:1;)   #检测短时间内大量连接尝试的行为，防范DOS攻击。
   ```
   ![alt text](pics/新建规则文件.png)
- 可以通过在命令中携带`-R`参数启用规则
   ```bash
   sudo snort -c /etc/snort/snort.lua -i eth1 -A alert_fast -s 65535 -k none -R /etc/snort/rules/cnss.rules -l /var/log/snort
   ```
- 也可以继续按照教学Wiki中的步骤，通过添加配置代码到 /etc/snort/snort.lua(在 Snort 3 中，snort.conf 被 snort.lua 替代)，启用规则
   ![alt text](pics/配置文件中添加规则.png)
- 使用攻击者主机(下个实验要用到的)对目标主机进行nmap扫描，命令为：
   ```bash
   nmap 192.168.56.104 -A -T4 -n -vv
   ``` 
   1. **`-A`**:
      - 这是 **高级扫描** 选项，它启用了多个扫描功能：
      - **操作系统探测**：尝试识别目标主机的操作系统。
      - **版本探测**：识别目标服务的版本号。
      - **脚本扫描**：运行一些常用的 Nmap 脚本进行漏洞扫描和信息收集。
      - **Traceroute**：尝试进行路由跟踪，显示数据包到达目标主机的路径。
   2. **`-T4`**:
      - 这是 **扫描速度调整** 选项，`-T4` 表示使用 **较快的扫描速度**。具体来说，`-T4` 提供相对较高的扫描速度。
   3. **`-n`**:
      - 禁止 **域名解析**。通常，Nmap 会尝试将目标的 IP 地址解析为主机名，使用 `-n` 选项则不会进行解析，速度会略微更快。
   4. **`-vv`**:
      - 这是 **详细输出** 选项，`-vv` 增加输出的详细程度，能看到Nmap执行的具体步骤和发现的细节。
- 报警如下：
   ![alt text](pics/报警截图.png)

### 实验四:和防火墙联动
- 下载完`guarding`的压缩包后进行解压,并安装必要的依赖：
   ```bash
   # 解压缩 Guardian-1.7.tar.gz
   tar zxf guardian.tar.gz
   # 安装 Guardian 的依赖 lib
   apt install libperl4-corelibs-perl
   ```
   ![alt text](pics/实验四准备.png)
- 网络拓扑搭建如下：
   | 主机名称 | IP地址 | 工具 |
   | - | - | - |
   | kali_victim | 192.168.56.104| snort、guardian.pl |
   | kali_attacker | 192.168.56.105| nmap |
- 进入`guardian`目录下，修改`guardian`的配置文件 `guardian.conf`，设置ip与网络接口并指定日志的输出路径（没有 `guardian.log` 日志文件需要创建，否则会进入调试debug模式）与警告监控路径
   ```bash
   vim guardian.conf
   ```
   ![alt text](pics/修改guardian配置.png)
- 直接运行snort出现alert_fast日志无法写入文件的问题。可以通过修改snort3的配置文件`snort.lua`来解决，首先备份`snort.lua`文件,之后修改文件中的`7. configure output`部分，将`--alert_fast = { } `修改为` alert_fast = { file=true }`即可将日志文件输出到alert_fast.txt文件中。
   ![alt text](pics/修改配置文件输出fast日志文件.png)
- 启动guardian.pl
   ```bash
   perl guardian.pl -c guardian.conf
   ```
- 启动snort
   ```bash
   sudo snort -q -A fast -i eth1 -c /etc/snort/snort.lua -l /var/log/snort/
   ```
- 都启动后，`attacker`主机进行`nmap`扫描(上文提到过)，结束扫描后，查看日志文件及防火墙规则：
   ![alt text](pics/alert_fast日志结果.png)
   ```bash
   #查看防火墙规则
   sudo iptables -L -n
   ```
   ![alt text](pics/实验四结果.png)
   会发现在`victim`主机中防火墙规则将`attacker`主机的ip地址屏蔽掉了。`guardian.conf` 中默认的来源IP被屏蔽时间是 60 秒（屏蔽期间如果黑名单上的来源IP再次触发`snort`报警消息，则屏蔽时间会继续累加60秒）,等到60秒：
   ![alt text](pics/实验四结果2.png)
   `guardian.pl` 删除了刚才添加的2条 `iptables` 规则
- `nmap`扫描结果的差异：
   - 结合`guardian`和`snort`后，攻击者对目标主机扫描时会出现与之前不同的结果
   ![alt text](pics/实验四结果3.png)
   推测该时间点为`guardian.conf`将攻击者主机IP封禁的时间点。

### 实验思考题

#### 1. IDS与防火墙的联动防御方式相比IPS方式防御存在哪些缺陷？是否存在相比较而言的优势？
- **IDS（入侵检测系统）**
   - **定义**：入侵检测系统（IDS）是一种网络安全技术，它用于监控网络流量并识别恶意活动或违反安全策略的行为。IDS 是一种被动防御系统，它只能检测入侵活动并生成警报，不能主动阻止攻击。IDS 系统主要依赖于签名检测和异常检测来识别潜在的攻击行为。
   - **工作原理**：IDS 会捕获和分析网络数据包，寻找已知的攻击模式（通过签名匹配）或异常行为（通过行为分析）。当检测到潜在的攻击时，IDS 会生成警报，通知管理员进行后续响应。
- **IPS（入侵防御系统）**
   - **定义**：入侵防御系统（IPS）是一种主动防御系统，它不仅能够检测入侵行为，还能够在检测到攻击时立即采取措施阻止攻击的进一步扩展。IPS 系统通常在 IDS 的基础上增加了主动防御能力，如丢弃恶意流量、重置连接或阻止特定 IP 地址 等。
   - **工作原理**：IPS 会在网络流量通过时实时分析数据包，当检测到攻击时，IPS 会自动采取措施来防止攻击继续，通常这些措施包括丢弃攻击数据包、断开恶意连接等。
- 比较：
   |  | **IDS（入侵检测系统）** | **IPS（入侵防御系统）** |
   |--------------------|--------------------|--------------------|
   | **防御模式** | 被动防御：仅检测、报警 | 主动防御：检测并采取措施阻断攻击 |
   | **反应速度** | 较慢，依赖人工干预 | 快速，自动采取防御措施 |
   | **误报/漏报** | 高误报率，尤其是针对复杂攻击 | 相对较低，但可能存在攻击绕过的风险 |
   | **对未知攻击的防御**| 只能通过规则检测已知攻击，难以检测未知攻击 | 更适应于实时检测和防御新型攻击 |
   | **集成与联动防御**  | 防火墙与 IDS 联动，但反应慢且主要基于日志和报警 | 与防火墙联动能够实现更快速的自动化防御响应 |
- 总结：
   - **IDS 的优势**：
      - 主要体现在**深入分析**和**日志记录**，对于**事件调查**和**入侵后分析**非常有用。适用于希望**收集详细数据**和进行**安全审计**的环境。
   - **IPS 的优势**：
      - 主要体现在**主动防御**上，能够快速响应**网络攻击**并采取措施，减少潜在的攻击损失，特别适用于**实时防御**和**防止攻击蔓延**的场景。

#### 2.使用 Suricata 代替 Snort ， 重复本实验。

##### 安装Suricata：
```bash
apt update && apt install suricata
```
验证suricata安装成功：
![alt text](pics/查看suricata版本.png)

##### 实验一：配置suricata为嗅探模式
- 若想要配置suricata以嗅探模式运行时能够生成pcap日志文件，必须先修改位于`/etc/suricata/suricata.yaml`的配置文件。
   ```bash
   sudo vim /etc/suricata/suricata.yaml
   ```
   ![alt text](pics/修改suricata配置文件使其能够生成pcap.png)
- 之后配置suricata为嗅探模式：
   ```bash
   sudo suricata -c /etc/suricata/suricata.yaml -i eth1
   ```
   - `-c`选项指定了 Suricata 配置文件的路径
   - `-i`选项指定了要监控的网络接口
- 运行成功后，查看日志文件（并没有让攻击机启动nmap扫描，因此只能捕获到ssh数据包）：
   ![alt text](pics/查看捕获的数据包.png)

##### 实验二：启用 Suricata 内置规则
- 首先执行以下命令来下载和更新suricata的内置规则：
   ```bash
   sudo suricata-update
   ```
   ![alt text](pics/suricata更新内置规则.png)
- 从执行结果中可以看出suricata的内置规则被放在了`etc/suricata/rules`目录下，查看该目录下的规则文件。
   ![alt text](pics/suricata默认的规则文件列举.png)
- 若想启用内置规则，需要修改suricata配置文件，将`default-rule-path`指向内置规则的路径，并且`rule-files`参数指向内置规则文件：
   ![alt text](pics/yaml文件配置规则.png)
- 可以用如下命令启用yaml配置文件现在指定的内置规则：
   ```bash
   suricata -c /etc/suricata/suricata.yaml -i eth1
   ```

##### 实验三：自定义 Suricata 规则
- 参考Snort实验3，在`/etc/suricata/rules`目录下创建规则文件`cnss.rules`，其中包含规则代码：
   ```ru
   alert tcp any any -> any 80 (msg:"Access Violation has been detected on /etc/passwd"; flags:A+; content:"/etc/passwd"; sid:1000001; rev:1;)   #检测 HTTP 流量中是否存在尝试访问敏感文件 /etc/passwd 的行为，防止信息泄露。
   alert tcp any any -> any 80 (msg:"Possible too many connections toward my http server"; sid:1000002; rev:1;)   #检测短时间内大量连接尝试的行为，防范DOS攻击。
   ```
- 对`/etc/suricata/suricata.yaml`配置文件进行修改，使其包含自定义规则和一些简单基础规则：
   ![alt text](pics/包含自定义规则.png)
- 修改后，启动`suricata`：
   ```bash
   sudo suricata -c /etc/suricata/suricata.yaml -i eth1
   ```
   ![alt text](pics/自定义规则启动suricata.png)
- 使用 `kali_attacker` nmap扫描主机后，查看`/var/log/suricata`目录下的`fast.log`:
   ![alt text](pics/自定义规则日志.png)
- 自定义规则成功触发

##### 实验四：和防火墙联动
- 修改`guardian.conf`中的`AlertFile`属性，将其改为`Suricata`的日志路径`/var/log/suricata/fast.log`
   ![alt text](pics/suricata修改guardian配置文件.png)
- 启动`guardian`和`suricata`
   ![alt text](pics/启动suricata和guardian.png)
- 使用攻击机nmap扫描后，查看防火墙规则
   ![alt text](pics/suricata与防火墙联动.png)
- `60s`后防火墙规则消失，成功联动
   ![alt text](pics/suricata实验防火墙规则消失.png)

#### 配置Suricata为IPS模式，重复`实验四`
- Suricata 在`IPS`模式下通常使用`af-packet`捕获模式来处理网络流量。因此，在`/etc/suricata/suricata.yaml`中找到`af-packet`部分，启用它：
   ```yaml
   af-packet:
   - interface: eth1  # 需要进行实验的网络接口
     threads: auto # 自动根据系统 CPU 核心数量设置线程数
     cluster-type: cluster_flow
     cluster-id: 99
     use-mmap: yes # 启用内存映射，提高性能
     mmap-locked: yes
   ```
   ![alt text](pics/af-packet配置.png)
- 修改之前的`cnss.rules`文件以适配`IPS`模式，将原来的警告行为改为直接丢弃包:
   ![alt text](pics/修改自定义规则文件.png)
- 以`IPS`模式启动suricata
   ```bash
   suricata -c /etc/suricata/suricata.yaml --af-packet 
   ```
- 攻击机扫描时发现扫描行为被过滤，同时查看防火墙规则
   ![alt text](pics/配置IPS模式结果.png)
- 配置`IPS`模式成功

## 遇到的问题及解决方案：
- 进行配置suricata为嗅探模式的实验时，执行`suricata -c /etc/suricata/suricata.yaml -i eth1  /var/log/suricata/`遇到报错：
   ![alt text](pics/suricata配置过程中问题截图.png)
   图中报错信息暴露出两个错误：
   1.  （第一个红框）表明 Suricata 没有加载任何规则文件。通常，Suricata 会依赖规则文件来进行网络流量分析。可以通过执行`sudo suricata-update`命令来自动下载和更新suricata的规则集。
   2. （第二个红框）表明在命令行或配置文件中给 af-packet (用于捕获数据包的网络接口) 指定了无效的 BPF 表达式。`/var/log/suricata/`是一个日志目录，而不是一个有效的 BPF 表达式或过滤器。可以直接将`/var/log/suricata/`部分去掉，因为Suricata会自动将日志输出到`/var/log/suricata/`。
- 教学wiki中使用的Snort版本为2.x，实际安装使用中使用的Snort版本为3.x：
   1. 使用大模型进行对话，探究Snort3中部分参数的用法
   2. 查看同学们的分享贴，进行学习

## 参考资料
- [网络空间安全教学实验wiki](https://c4pr1c3.github.io/cuc-ns/chap0x09/exp.html)
- [Suricata官方文档](https://suricata.readthedocs.io/en/suricata-6.0.2/)
- [Snort官方文档](https://www.snort.org/documentation)
- [大模型对话分享1](https://chatgpt.com/share/6767d225-fae0-8011-b192-1adda7cef5f2)
- [大模型对话分享2](https://chatgpt.com/share/6767f117-a454-8011-9713-f0ee43475a85)
- [大模型对话分享3](https://chatgpt.com/share/6767f128-567c-8011-972a-880737e3fd0e)