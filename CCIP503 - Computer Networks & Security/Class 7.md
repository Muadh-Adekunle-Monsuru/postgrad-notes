# Week 8: The Network Layer - Data Plane

## 1. Overview of the Network Layer

The primary role of the network layer is deceptively simple: **to move packets (datagrams) from a sending host to a receiving host**. Network layer protocols are implemented in every single host and router across the Internet.

### 1.1 Data Plane vs. Control Plane

The network layer is split into two distinct, interacting functions:

| Feature | Data Plane | Control Plane |
| :--- | :--- | :--- |
| **Scope** | Local, per-router functions. | Network-wide logic. |
| **Primary Task** | **Forwarding:** Moving an incoming packet from an input link interface to the appropriate output link interface. | **Routing:** Determining the end-to-end path taken by packets from source to destination. |
| **Execution** | Implemented primarily in **hardware** (nanosecond timescale). | Implemented primarily in **software** (millisecond/second timescale). |
| **Logic** | Evaluates header fields of arriving packets against a local forwarding table. | Runs routing algorithms (e.g., OSPF, BGP) to build and update local forwarding tables. |

```
                       +------------------------------------+
                       |           Control Plane            |
                       |  (Routing Algorithms / Protocols)  |
                       +-----------------+------------------+
                                         | Installs Forwarding Tables
  +--------------------------------------v--------------------------------------+
  |                                 Data Plane                                  |
  |  Arriving Packet ---> [Input Port] ---> [Switching Fabric] ---> [Output Port]  |
  +-----------------------------------------------------------------------------+
```

### 1.2 Key Functions & Terminology

*   **Encapsulation (Sender Side):** Takes transport-layer segments (TCP/UDP) and encapsulates them into IP datagrams by adding a network-layer header.
*   **Decapsulation (Receiver Side):** Processes the IP datagram header, strips it off, and delivers the payload segment up to the transport layer.
*   **Router Processing:** Routers examine **only** the network-layer header fields in all IP datagrams passing through them (they do not inspect transport/application payloads).
*   **Forwarding vs. Routing Analogy:**
    *   *Forwarding* is like getting through a single intersection ("Which exit do I take right now?").
    *   *Routing* is like planning a full road trip ("Which highways connect Istanbul to Ankara?").

### 1.3 Service Model: Best-Effort Delivery

The Internet's network layer provides a **Best-Effort Service**. This means IP makes a maximum effort to deliver datagrams, but provides **no guarantees**:

1.  **No Delivery Guarantee:** Packets may be dropped/lost due to congestion.
2.  **No Ordering Guarantee:** Packets may arrive out of sequence.
3.  **No Delay Guarantee:** End-to-end latency is unbounded.
4.  **No Bandwidth Guarantee:** No minimum bit rate is reserved for flows.

*Note: Higher layer protocols (such as TCP) are responsible for handling packet loss, reordering, and congestion control.*

---

## 2. What's Inside a Router?

A router consists of four main architectural components:

```
  +-----------------------------------------------------------------+
  |                        Routing Processor                        |
  |                 (Control Plane / Software Logic)                |
  +-----------------------------------------------------------------+
          |                                                 ^
          v                                                 |
  +---------------+       +------------------+       +--------------+
  |  Input Ports  | ----> | Switching Fabric | ----> | Output Ports |
  | (Rx / Lookup) |       |  (CrossConnect)  |       | (Tx / Queue) |
  +---------------+       +------------------+       +--------------+
  <----------------------- Data Plane (Hardware) ------------------->
```

1.  **Input Ports:** Perform physical line termination, data link layer receiving (e.g., Ethernet), and decentralized forwarding table lookups.
2.  **Switching Fabric:** The internal hardware network connecting input ports to output ports.
3.  **Output Ports:** Buffer packets received from the switching fabric and transmit them onto the outgoing line link.
4.  **Routing Processor:** Runs control plane software (routing algorithms, network management), maintains routing tables, and computes local forwarding tables.

### 2.1 Hardware vs. Software Performance Requirements
*   **Data Plane Speed:** A $10\text{ Gbps}$ link receiving $64\text{-byte}$ IP datagrams leaves only **$51.2\text{ ns}$** per packet for lookup, processing, and switching. If $N$ ports are combined on a single line card, processing must be $N$ times faster. Thus, data plane lookup and forwarding **must be implemented in dedicated hardware (ASICs / FPGAs)**.
*   **Control Plane Speed:** Operates in software on the order of milliseconds to seconds.

---

### 2.2 Input Port Processing & Longest Prefix Matching (LPM)

Input port processing handles physical bits, link-layer frames, and network-layer destination lookups.

```
Incoming Link ---> [ Line Termination ] ---> [ Link Layer Protocol ] ---> [ Lookup & Queueing ] ---> Switching Fabric
                      (Physical Layer)           (Data Link Layer)          (Network Layer)
```

#### Forwarding Styles:
*   **Destination-Based Forwarding:** Decisions are based strictly on the destination IP address (Traditional IP forwarding).
*   **Generalized Forwarding (Match + Action):** Decisions are based on a combination of header fields across multiple layers (Source/Destination IP, Protocol, Source/Destination Ports). Used in Software-Defined Networking (SDN) and OpenFlow.

#### Longest Prefix Match (LPM) Rule
Because there are over $4 \text{ billion}$ ($2^{32}$) IPv4 addresses, forwarding tables store **address prefixes** rather than individual host addresses. When an arriving packet's destination IP address matches multiple prefix entries in the table, the router forwards the packet to the link corresponding to the **longest matching prefix** (the most specific route).

---

#### 💡 Deep Dive & Example: Longest Prefix Matching
Suppose a router has the following simplified forwarding table:

| Prefix Entry | Network / Mask | Outgoing Interface |
| :--- | :--- | :--- |
| **Entry 1** | $200.23.16.0/20$ | Interface 0 |
| **Entry 2** | $200.23.18.0/23$ | Interface 1 |
| **Entry 3** | $200.23.18.128/25$ | Interface 2 |
| **Entry 4** | Otherwise (Default) | Interface 3 |

**Scenario:** A packet arrives with Destination Address: **`200.23.18.200`**

1.  **Binary Conversion of Destination Address:**
    *   $200 = 11001000$
    *   $23 = 00010111$
    *   $18 = 00010010$
    *   $200 = 11001000$
    *   **Destination in Binary:** `11001000.00010111.00010010.11001000`

2.  **Evaluate Entries:**
    *   **Entry 1 ($200.23.16.0/20$):** Checks the first 20 bits.
        *   Range: `200.23.16.0` to `200.23.31.255`.
        *   *Does it match?* **Yes** (Matches first 20 bits).
    *   **Entry 2 ($200.23.18.0/23$):** Checks the first 23 bits.
        *   Range: `200.23.18.0` to `200.23.19.255`.
        *   *Does it match?* **Yes** (Matches first 23 bits).
    *   **Entry 3 ($200.23.18.128/25$):** Checks the first 25 bits.
        *   Range: `200.23.18.128` to `200.23.18.255`.
        *   *Does it match?* **Yes** (Matches first 25 bits: $200 \ge 128$).

3.  **Apply LPM Rule:**
    *   Matches are found for prefix lengths $/20$, $/23$, and $/25$.
    *   The longest matching prefix is **/25** (Entry 3).
    *   **Result:** Packet is forwarded to **Interface 2**.

---

### 2.3 Switching Fabrics

The switching fabric moves packets from input buffers to output buffers. Three primary architectures exist:

```
  1. Switching via Memory       2. Switching via Bus       3. Interconnection Network
     +---------------+            +---------------+           +---------------+
     | Input  -> CPU |            | Input  -> BUS |           | Crossbar Mesh |
     | Memory -> Out |            | Shared -> Out |           | Parallel Link |
     +---------------+            +---------------+           +---------------+
```

1.  **Switching via Memory:**
    *   Used in early, general-purpose computers acting as routers.
    *   Packet is copied from input port buffer into CPU memory via interrupt. CPU extracts destination, looks up port, and copies packet to output port buffer.
    *   **Limitation:** Speed is limited by memory bandwidth (max throughput $< \frac{\text{Memory Bandwidth}}{2}$). Two packets cannot be switched simultaneously.
2.  **Switching via a Bus:**
    *   Input port transfers a packet directly to the output port over a shared bus, adding an internal label/header.
    *   **Limitation:** Bus contention. All output ports receive the frame, but only the matching port keeps it. Switching speed is strictly limited by bus bandwidth. Only one packet can traverse the bus at a time.
3.  **Switching via Interconnection Network (Crossbar):**
    *   Uses a 2D grid of $2N$ buses to connect $N$ input ports to $N$ output ports.
    *   Crosspoints can be opened/closed dynamically by a fabric controller.
    *   **Advantage:** Multiple packets can cross the fabric **in parallel**, provided they are destined for **different** output ports.

---

### 2.4 Queuing, Congestion, and HOL Blocking

Queuing can occur at both **input ports** and **output ports**.

#### Input Port Queuing & Head-of-the-Line (HOL) Blocking
Occurs when the switching fabric is slower than the combined input port arrival rates, or when output port contention occurs.

*   **Head-of-the-Line (HOL) Blocking:** A queued packet at the front of an input queue is waiting for a busy output port. This packet **blocks all subsequent packets behind it** in the same queue from moving forward, even if their target output ports are completely free!

```
Input Queue 1: [ Packet A (Target: Output 1) ] [ Packet B (Target: Output 2) ]
Input Queue 2: [ Packet C (Target: Output 1) ]

Time t: Packet A and Packet C contend for Output 1. Only Packet A crosses.
Time t+1: Packet C is still waiting for Output 1. Packet B (behind C) is blocked 
          from reaching Output 2, even though Output 2 is idle! (HOL Blocking)
```

#### Output Port Queuing
Occurs when packets arrive from the switching fabric faster than the transmission rate of the outgoing link.
*   Requires **Buffering** to hold packets during burst arrivals.
*   If buffers overflow, packet drop policies (e.g., Drop Tail, Random Early Detection) are triggered.

---

### 2.5 Packet Scheduling Disciplines

When multiple packets are waiting in an output buffer, the **scheduling discipline** determines which packet is transmitted next:

1.  **First-In-First-Out (FIFO) / FCFS:**
    *   Transmits packets strictly in order of arrival.
2.  **Priority Queuing:**
    *   Packets are classified into priority queues (e.g., VoIP/Real-time video = High Priority; SMTP/IMAP = Low Priority).
    *   Always transmits the highest priority non-empty queue packet first.
3.  **Round Robin (RR):**
    *   Scans through class queues sequentially, transmitting one packet from each active class queue per pass.
4.  **Weighted Fair Queuing (WFQ):**
    *   A generalized version of Round Robin where each class $i$ is assigned a service weight $w_i$.
    *   Class $i$ is guaranteed a minimum fraction of link bandwidth equal to:
        $$\text{Bandwidth Share} = \frac{w_i}{\sum w_k}$$

---

## 3. IP: Internet Protocol & IPv4 Datagrams

### 3.1 IPv4 Datagram Header Structure

An IPv4 datagram header has a standard base length of **20 bytes** (without options).

```
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|Version|  IHL  |Type of Service|          Total Length         |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|         Identification        |Flags|     Fragment Offset     |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|  Time to Live |    Protocol   |        Header Checksum        |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                       Source IP Address                       |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                    Destination IP Address                     |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                    Options (if any, padded)                   |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                                                               |
|                            Payload                            |
|                                                               |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

#### Field Explanations:
*   **Version (4 bits):** IP protocol version (e.g., `0100` for IPv4).
*   **Header Length (IHL - 4 bits):** Length of IP header in 32-bit words (Default = 5, representing $5 \times 4 = 20\text{ bytes}$).
*   **Type of Service (ToS - 8 bits):** Differentiates traffic types (QoS, ECN bits).
*   **Total Length (16 bits):** Total length of IP datagram (header + payload) in bytes. Maximum size = $65,535\text{ bytes}$.
*   **Identification (16 bits), Flags (3 bits), Fragment Offset (13 bits):** Used for IPv4 datagram fragmentation and reassembly.
    *   *Flags:* Reserved bit, **DF** (Don't Fragment), **MF** (More Fragments).
*   **Time to Live (TTL - 8 bits):** Decremented by 1 at each router hop. If TTL reaches 0, the datagram is dropped (prevents infinite routing loops).
*   **Protocol (8 bits):** Indicates upper-layer protocol payload (e.g., `6` for TCP, `17` for UDP).
*   **Header Checksum (16 bits):** Error detection for the IP header only. Recomputed at every router since TTL changes.
*   **Source / Destination IP Addresses (32 bits each):** IP addresses of original sender and final destination.

#### Overhead Calculation:
A standard TCP segment wrapped in an IPv4 datagram incurs **40 bytes of header overhead** ($20\text{ bytes IP header} + 20\text{ bytes TCP header}$) before application data.

---

### 3.2 Datagram Fragmentation and Reassembly

Different link-layer protocols have different physical frame size limits, known as the **Maximum Transmission Unit (MTU)**. (e.g., Ethernet MTU = $1500\text{ bytes}$).

When a router receives an IP datagram larger than the outgoing link's MTU:
1.  The router breaks the IP datagram payload into smaller chunks called **fragments**.
2.  Each fragment gets its own IP header.
3.  Reassembly occurs **only at the final destination host** (not intermediate routers).

#### Key Offset Rule:
The **Fragment Offset** field measures payload position in **units of 8-byte blocks** ($64\text{ bits}$). Therefore:
$$\text{Offset Value} = \frac{\text{Bytes of Original Data Preceding this Fragment}}{8}$$

---

#### 💡 Worked Problem: IP Fragmentation
**Problem Statement:**  
An IPv4 datagram of size **$4000\text{ bytes}$** ($20\text{ bytes header} + 3980\text{ bytes payload}$) arrives at a router. It must be forwarded over a link with an MTU of **$1500\text{ bytes}$**.

**Step-by-Step Solution:**

1.  **Determine Available Data Per Fragment:**
    *   $\text{MTU} = 1500\text{ bytes}$.
    *   $\text{IP Header} = 20\text{ bytes}$.
    *   Maximum data per fragment = $1500 - 20 = 1480\text{ bytes}$.
    *   Must verify that data size is divisible by 8: $\frac{1480}{8} = 185$ (Valid!).

2.  **Calculate Number of Fragments Needed:**
    *   Total payload = $3980\text{ bytes}$.
    *   Fragment 1 payload = $1480\text{ bytes}$. (Remaining data = $3980 - 1480 = 2500\text{ bytes}$)
    *   Fragment 2 payload = $1480\text{ bytes}$. (Remaining data = $2500 - 1480 = 1020\text{ bytes}$)
    *   Fragment 3 payload = $1020\text{ bytes}$. (Remaining data = $0$)

3.  **Construct Fragment Table:**

| Fragment | Total Length | Data Bytes | Identification | MF Flag | Fragment Offset Calculation | Offset Value |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Fragment 1** | $1500\text{ B}$ | $1480\text{ B}$ | `x` | `1` | $\frac{0}{8}$ | **0** |
| **Fragment 2** | $1500\text{ B}$ | $1480\text{ B}$ | `x` | `1` | $\frac{1480}{8}$ | **185** |
| **Fragment 3** | $1040\text{ B}$ | $1020\text{ B}$ | `x` | `0` | $\frac{1480 + 1480}{8} = \frac{2960}{8}$ | **370** |

*   *Note: Identification `x` is identical across all fragments of the same original packet.*
*   *MF = 1 means more fragments follow; MF = 0 signals the final fragment.*

---

## 4. IP Addressing, Subnetting, and VLSM

### 4.1 IPv4 Basics & Subnets

An IPv4 address consists of **32 bits** (4 bytes), represented in dotted-decimal notation (e.g., `193.32.216.9`).
*   **Interface:** Connection between host/router and physical link. Routers have multiple interfaces (one per link).
*   **Subnet:** A isolated network segment whose host interfaces can physically reach each other without passing through an intervening router.

#### Subnet Mask Notation:
Written as `/x` (e.g., `/24`), where $x$ represents the number of leftmost bits defining the **Network/Subnet Portion**. The remaining $(32 - x)$ bits represent the **Host Portion**.

For any subnet with $h$ host bits:
*   Total IP Addresses = $2^h$
*   Usable Host Addresses = $2^h - 2$
    *   *Subnet Network Address:* All host bits set to `0`.
    *   *Broadcast Address:* All host bits set to `1`.

---

### 4.2 Classful Addressing vs. CIDR

#### Traditional Classful Addressing (Obsolete):
*   **Class A:** Prefix `/8` (`0.0.0.0` to `127.255.255.255`) $\rightarrow 2^{24}$ hosts.
*   **Class B:** Prefix `/16` (`128.0.0.0` to `191.255.255.255`) $\rightarrow 2^{16} = 65,534$ usable hosts.
*   **Class C:** Prefix `/24` (`192.0.0.0` to `223.255.255.255`) $\rightarrow 2^{8} = 254$ usable hosts.
*   **Class D:** Multicast (`224.0.0.0` to `239.255.255.255`).
*   **Class E:** Reserved (`240.0.0.0` to `255.255.255.255`).

*Inefficiency:* A Class C network with 254 hosts was often too small, while a Class B with 65,534 hosts wasted massive amounts of IP addresses.

#### Classless Inter-Domain Routing (CIDR):
Generalized subnetting allowing arbitrary prefix lengths $a.b.c.d/x$. Addresses are allocated efficiently based on exact size requirements.

---

### 4.3 Subnetting Methodology (Fixed-Length)

To divide a single block of IP addresses into equal subnets, follow these 5 steps:

1.  **Determine baseline class and prefix:** Identify original prefix length $P$.
2.  **Calculate required subnet bits ($n$):** Find smallest $n$ such that $2^n \ge \text{Number of required subnets}$.
3.  **Compute new subnet prefix:** $\text{New Prefix} = P + n$.
4.  **Compute remaining host bits ($h$):** $h = 32 - \text{New Prefix}$.
5.  **Calculate block size:** Increment between subnets in the changing octet $= 2^h$ (or $2^{h \pmod 8}$).

---

#### 💡 Solved Example: Fixed Subnetting
https://gemini.google.com/u/1/app/8a07213215446145?pageId=none
**Problem Statement:**  
A university is assigned the Class B address space **$130.50.0.0/16$**. The university needs to create subnets for **35 departments**. Allocate the subnet mask, first/last host address for Subnet 2.

**Step-by-Step Solution:**

1.  **Find Subnet Bits ($n$):**
    *   We need 35 subnets.
    *   $2^5 = 32 < 35$ (Insufficient).
    *   $2^6 = 64 \ge 35$. Thus, borrow **$n = 6$ bits** from the host portion.

2.  **Calculate New Subnet Mask:**
    *   Original prefix = `/16`.
    *   New subnet prefix = $16 + 6 = \mathbf{/22}$.
    *   Binary Mask: `11111111.11111111.11111100.00000000` $\rightarrow$ **`255.255.252.0`**.

3.  **Host Bits & Capacity:**
    *   Host bits $h = 32 - 22 = 10\text{ bits}$.
    *   Hosts per subnet = $2^{10} - 2 = 1024 - 2 = \mathbf{1022\text{ usable hosts}}$.

4.  **Subnet Address Ranges (Increment = $2^{10-8} = 2^2 = 4$ in 3rd octet):**
    *   *Subnet 0:* `130.50.0.0/22`
    *   *Subnet 1:* `130.50.4.0/22`
    *   *Subnet 2:* `130.50.8.0/22`

5.  **Address Allocation for Subnet 2 (`130.50.8.0/22`):**
    *   *Network Address:* `130.50.8.0`
    *   *First Usable Host:* **`130.50.8.1`**
    *   *Last Usable Host:* **`130.50.11.254`**
    *   *Broadcast Address:* `130.50.11.255`

---

### 4.4 Variable Length Subnet Masking (VLSM)

Fixed-length subnetting wastes space when requirements vary significantly. **VLSM** allows subnets of different sizes by applying sub-subnetting.

#### VLSM Allocation Rule:
1.  **Sort network requirements in descending order** (largest to smallest).
2.  Allocate blocks for the largest requirement first.
3.  Ensure every allocated subnet starts on an IP address boundary that is a multiple of its block size ($2^h$).

---

#### 💡 Solved Example: VLSM Address Allocation
**Problem Statement:**  
Given the block **$194.24.0.0/19$** (Total addresses = $2^{32-19} = 8192$), allocate subnets for:
*   **Oxford:** 4000 addresses
*   **Cambridge:** 2000 addresses
*   **Edinburgh:** 1000 addresses

**Step-by-Step Solution:**

1.  **Sort Requirements Descending:**
    1.  Oxford (4000)
    2.  Cambridge (2000)
    3.  Edinburgh (1000)

2.  **Allocate Oxford (Needs 4000 addresses):**
    *   Next power of 2: $2^{12} = 4096 \ge 4000$.
    *   Host bits $h = 12$. Prefix = $32 - 12 = \mathbf{/20}$.
    *   Start address: `194.24.0.0/20`.
    *   Range: `194.24.0.0` to `194.24.15.255`.

3.  **Allocate Cambridge (Needs 2000 addresses):**
    *   Next power of 2: $2^{11} = 2048 \ge 2000$.
    *   Host bits $h = 11$. Prefix = $32 - 11 = \mathbf{/21}$.
    *   Start address (next available): `194.24.16.0/21`.
    *   Range: `194.24.16.0` to `194.24.23.255`.

4.  **Allocate Edinburgh (Needs 1000 addresses):**
    *   Next power of 2: $2^{10} = 1024 \ge 1000$.
    *   Host bits $h = 10$. Prefix = $32 - 10 = \mathbf{/22}$.
    *   Start address (next available): `194.24.24.0/22`.
    *   Range: `194.24.24.0` to `194.24.27.255`.

5.  **Remaining Unallocated Space:**
    *   `194.24.28.0` to `194.24.31.255` (`194.24.28.0/22` - 1024 addresses free).

#### Summary Table:

| Institution | Requested | Allocated Block Size | Prefix | First Address | Last Address |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Oxford** | 4000 | 4096 | `/20` | `194.24.0.0` | `194.24.15.255` |
| **Cambridge** | 2000 | 2048 | `/21` | `194.24.16.0` | `194.24.23.255` |
| **Edinburgh** | 1000 | 1024 | `/22` | `194.24.24.0` | `194.24.27.255` |
| *(Available)* | - | 1024 | `/22` | `194.24.28.0` | `194.24.31.255` |

---

## 5. Dynamic Configuration and Translation Services

### 5.1 Dynamic Host Configuration Protocol (DHCP)

DHCP allows a host to automatically obtain an IP address, subnet mask, default gateway, and DNS server address from a DHCP server upon joining a network ("plug-and-play").

#### The 4-Step DORA Exchange:

```
  Client (New Host)                                    DHCP Server
         |                                                   |
         | --- 1. DISCOVER (Broadcast: 255.255.255.255) ---> |
         | <--- 2. OFFER (Broadcast / Unicast) ------------- |
         |                                                   |
         | --- 3. REQUEST (Broadcast: "I accept IP x") ----> |
         | <--- 4. ACK (Broadcast / Unicast) --------------- |
         v                                                   v
```

1.  **Discover (D):** Client broadcasts `DHCP Discover` message (`255.255.255.255`) to find available DHCP servers.
2.  **Offer (O):** Server responds with `DHCP Offer` suggesting an IP address (`yiaddr`), subnet mask, lease time, and server ID.
3.  **Request (R):** Client broadcasts `DHCP Request` formally accepting the offered IP configuration (notifying all potential servers of its choice).
4.  **ACK (A):** Server confirms configuration with `DHCP ACK` datagram.

---

### 5.2 Network Address Translation (NAT)

NAT allows an entire private local network (e.g., home network `10.0.0.0/8` or `192.168.0.0/16`) to share a **single public IP address** visible to the outside Internet.

#### Motivation:
*   Mitigates IPv4 address exhaustion.
*   Enables local IP changes without notifying ISP.
*   Enables ISP changes without altering local IP scheme.
*   **Security:** Internal devices are not directly addressable or visible from the public Internet.

#### NAT Operation & Translation Table:
NAT uses a **translation table** mapping `(Internal IP, Internal Port)` $\leftrightarrow$ `(NAT Public IP, Assigned NAT Port)`.

```
  [ Local Device: 10.0.0.1:3345 ]
               |
               v (Datagram out: Src=10.0.0.1:3345, Dst=128.119.40.186:80)
      [ NAT Router (Public IP: 138.76.29.7) ]
               |  Replaces Src IP:Port with 138.76.29.7:5001
               v (Datagram to Internet: Src=138.76.29.7:5001, Dst=128.119.40.186:80)
     [ Web Server: 128.119.40.186:80 ]
```

*   **Outbound:** NAT router translates Source IP `10.0.0.1:3345` $\rightarrow$ `138.76.29.7:5001`.
*   **Inbound Response:** Web server replies to `138.76.29.7:5001`. NAT router looks up port `5001` in its table and rewrites Destination IP to `10.0.0.1:3345`.

---

## 6. IPv6 Protocol & Transition Mechanics

### 6.1 IPv6 Features & Address Formatting
*   **128-bit Address Space:** $2^{128} \approx 3.4 \times 10^{38}$ addresses.
*   Fixed 40-byte header (streamlines processing, removes header checksum).
*   Format: 8 groups of 16-bit hexadecimal values separated by colons (`:`).

#### Compression Rules:
1.  **Omit leading zeros** in any 16-bit block:
    *   `3FFE:0000:0000:0001:0200:F8FF:FE75:50DF` $\rightarrow$ `3FFE:0:0:1:200:F8FF:FE75:50DF`
2.  **Compress consecutive zero blocks** to `::` (**Only once per address!**):
    *   `3FFE:0:0:1:200:F8FF:FE75:50DF` $\rightarrow$ `3FFE::1:200:F8FF:FE75:50DF`

---

### 6.2 Transition Mechanism: IPv6 Tunneling

Since not all routers can be upgraded to IPv6 simultaneously, **Tunneling** is used to carry IPv6 datagrams across legacy IPv4 routers.

```
  +-------------+                                                  +-------------+
  | IPv6 Node A |                                                  | IPv6 Node B |
  +------+------+                                                  +------+------+
         | (IPv6 Datagram)                                                ^
         v                                                                |
  +------+------+      +------------------------------------+      +------+------+
  | IPv6 Router | ---> |  IPv4 Tunnel (Encapsulated in IPv4) | ---> | IPv6 Router |
  +-------------+      +------------------------------------+      +-------------+
```
*   **Inside the Tunnel:** The entire IPv6 packet is encapsulated as the payload inside an IPv4 datagram (`Protocol type = 41`).
*   **At Tunnel Exit:** The outer IPv4 header is stripped off, and the original IPv6 packet continues to its destination.

---

## 7. Sample Practice & Exam Questions

### Question 1: Longest Prefix Matching
A router has the following forwarding table:

| Prefix | Interface |
| :--- | :--- |
| `140.10.128.0/17` | Interface A |
| `140.10.160.0/19` | Interface B |
| `140.10.168.0/21` | Interface C |
| Default | Interface D |

**For each of the following arriving destination addresses, determine which interface the router will choose:**
1.  `140.10.170.5`
2.  `140.10.162.10`
3.  `140.10.200.1`

#### Solution:
1.  **`140.10.170.5`:**
    *   Binary of 3rd octet ($170$): `10101010`.
    *   Matches `140.10.128.0/17` (checks 17 bits: 3rd octet starts with `1`).
    *   Matches `140.10.160.0/19` (3rd octet `101` matches `160` = `10100000`).
    *   Matches `140.10.168.0/21` (3rd octet `10101` matches `168` = `10101000`).
    *   *Longest Prefix Match:* `/21` $\rightarrow$ **Interface C**.

2.  **`140.10.162.10`:**
    *   Binary of 3rd octet ($162$): `10100010`.
    *   Matches `/17` (`10...`) and `/19` (`101...`).
    *   Does NOT match `/21` (Prefix requires `10101...`, address has `10100...`).
    *   *Longest Prefix Match:* `/19` $\rightarrow$ **Interface B**.

3.  **`140.10.200.1`:**
    *   Binary of 3rd octet ($200$): `11001000`.
    *   Does not match 3rd octet bit patterns for $/17$, $/19$, or $/21$.
    *   *Match:* **Default (Interface D)**.

---

### Question 2: Subnetting & Host Address Calculation
An ISP assigns your company the block **`198.51.100.0/24`**. You need to divide this network into **8 equal subnets**.

1.  What is the new subnet mask (both prefix and dotted-decimal)?
2.  How many usable host addresses are available per subnet?
3.  What are the Network ID, First Host, Last Host, and Broadcast address for **Subnet 3**?

#### Solution:
1.  **New Subnet Mask:**
    *   $2^n \ge 8 \rightarrow n = 3\text{ bits}$.
    *   New Prefix $= 24 + 3 = \mathbf{/27}$.
    *   Dotted decimal $= \mathbf{255.255.255.224}$.

2.  **Usable Hosts per Subnet:**
    *   Host bits $h = 32 - 27 = 5\text{ bits}$.
    *   Usable hosts $= 2^5 - 2 = 32 - 2 = \mathbf{30\text{ hosts}}$.

3.  **Subnet 3 Allocation (Increment = $2^5 = 32$):**
    *   *Subnet 0:* `198.51.100.0`
    *   *Subnet 1:* `198.51.100.32`
    *   *Subnet 2:* `198.51.100.64`
    *   *Subnet 3:* `198.51.100.96`
    *   **Network ID:** `198.51.100.96/27`
    *   **First Usable Host:** `198.51.100.97`
    *   **Last Usable Host:** `198.51.100.126`
    *   **Broadcast Address:** `198.51.100.127`

---

### Question 3: IP Fragmentation
An IP datagram of length **$3000\text{ bytes}$** ($20\text{ bytes header} + 2980\text{ bytes payload}$) arrives at a router and must be forwarded onto a link with an MTU of **$1000\text{ bytes}$**.

Specify the **Total Length**, **MF Flag**, and **Fragment Offset** for each generated fragment.

#### Solution:
*   $\text{MTU} = 1000\text{ bytes} \rightarrow \text{Max Data} = 1000 - 20 = 980\text{ bytes}$.
*   Check 8-byte alignment: $\frac{980}{8} = 122.5$ (Not an integer!).
*   Largest multiple of 8 $\le 980$ is **$976\text{ bytes}$** ($\frac{976}{8} = 122$).
*   Therefore, maximum payload per non-final fragment $= 976\text{ bytes}$.

**Breakdown of Data (Total = $2980\text{ B}$):**
*   Fragment 1: $976\text{ bytes}$ data (Remaining $= 2004\text{ B}$)
*   Fragment 2: $976\text{ bytes}$ data (Remaining $= 1028\text{ B}$)
*   Fragment 3: $976\text{ bytes}$ data (Remaining $= 52\text{ B}$)
*   Fragment 4: $52\text{ bytes}$ data (Remaining $= 0$)

| Fragment | Total Length ($20 + \text{Data}$) | Data Bytes | MF Flag | Fragment Offset ($\frac{\text{Accumulated Data}}{8}$) |
| :--- | :--- | :--- | :--- | :--- |
| **Frag 1** | $996\text{ B}$ | $976\text{ B}$ | `1` | $\frac{0}{8} = \mathbf{0}$ |
| **Frag 2** | $996\text{ B}$ | $976\text{ B}$ | `1` | $\frac{976}{8} = \mathbf{122}$ |
| **Frag 3** | $996\text{ B}$ | $976\text{ B}$ | `1` | $\frac{1952}{8} = \mathbf{244}$ |
| **Frag 4** | $72\text{ B}$ | $52\text{ B}$ | `0` | $\frac{2928}{8} = \mathbf{366}$ |