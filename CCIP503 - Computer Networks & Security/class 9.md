# Comprehensive Summary: The Link Layer and Local Area Networks

---

## Section 1: Introduction & Link-Layer Terminology

### 1. Fundamental Terminology
* **Nodes:** Any device that runs a link-layer protocol (Layer 2). Examples include end-system hosts, routers, switches, and Wi-Fi access points.
* **Links:** The physical or wireless communication channels connecting adjacent nodes along a communication path.
* **Frames:** The link-layer protocol data unit (PDU). A sending node encapsulates a network-layer IP datagram inside a link-layer frame.

---

### 2. End-to-End Hop Mechanism
* An IP datagram travels **end-to-end** from the source host to the destination host.
* The link-layer frame carrying the datagram is **rebuilt at each hop** (link-by-link).
* **IP Datagram vs. Link-Layer Frame:**
  * **IP Datagram Header:** Contains permanent source/destination IP addresses ($IP_A \to IP_B$).
  * **Link Frame Header:** Contains hop-specific source/destination Media Access Control (MAC) addresses ($MAC_{current} \to MAC_{next}$).

---

### 3. Services Provided by the Link Layer
1. **Framing:** Encloses the network-layer packet with a link-layer header and trailer.
2. **Medium Access Control (MAC):** Specifies rules by which a node can transmit frames over shared links.
3. **Error Detection:** Identifies bit errors caused by signal attenuation or noise using parity bits, checksums, or Cyclic Redundancy Checks (CRC).
4. **Reliable Delivery:** Guarantees error-free link-level delivery via local retransmissions (commonly used on high-error wireless links).

---

### 4. Implementation Location
* The Link Layer is primarily implemented in a **Network Interface Controller (NIC)** (also called a network adapter) integrated on a hardware chip.
* **Sending Adapter:** Receives a datagram from upper layers, wraps it into a frame, appends error-checking bits, flow control, and Reliable Data Transfer (RDT) info, and pushes it onto the link.
* **Receiving Adapter:** Extracts the frame, checks for errors, executes RDT/flow control, strips the link header, and passes the datagram up to the network layer.

---

## Section 2: Error Detection and Correction Techniques

Data $D$ is augmented with Error Detection and Correction bits ($EDC$). The receiver receives $D'$ and $EDC'$, which may differ from $D$ and $EDC$ due to bit flips during transmission.

```
       Sending Node                             Receiving Node
+-----------------------+                 +-----------------------+
| Datagram D | EDC bits |  ===========>   | Datagram D' | EDC'    |
+-----------------------+   Bit error-    +-----------------------+
                            prone link               |
                                                     v
                                          Check: Is D' identical to D?
```

---

### 1. Parity Checks
* **1-Bit Even Parity:** A single bit is appended to ensure the total number of `1`s in the payload + parity bit is **even**.
  * **Example:**
    * Data $D$: `0111000110101011` (Total `1`s = 8, which is even).
    * Even Parity Bit = `0`. Frame sent: `0111000110101011 0`.
    * If $D$: `011100011010101` (Total `1`s = 7, odd), Even Parity Bit = `1`.
  * **Limitation:** Fails if an even number of bit errors occur simultaneously.
* **2-Dimensional Even Parity:** Data bits are organized into a matrix of $i$ rows and $j$ columns. Parity bits are calculated for each row and each column.
  * **Detection & Correction:** Can **detect and correct** a single-bit error by identifying the intersecting row and column with parity failures.

---

### 2. Forward Error Correction (FEC)
* **Definition:** The ability of the receiver to both **detect and correct** bit errors without requesting retransmission.
* **Benefits:** 
  1. Reduces sender retransmissions.
  2. Avoids Round-Trip Time (RTT) delay required for NAKs (Negative Acknowledgments) and retransmissions (essential for real-time applications and audio CD playback).

---

### 3. Checksumming Methods
* Data bits are treated as a sequence of $k$-bit integers.
* **Internet Checksum:** Bytes are treated as 16-bit integers and added using 1s-complement addition. The 1s-complement of the final sum forms the checksum.
* **Layer Applications:**
  * **TCP/UDP:** Calculated over both the header and data.
  * **IPv4:** Calculated only over the IP header.

---

### 4. Cyclic Redundancy Check (CRC)
* Also known as **Polynomial Codes**.
* **Algorithm Steps:**
  1. Sender and receiver agree on an $(r+1)$-bit pattern called the **Generator ($G$)**, where the most significant bit must be `1`.
  2. For a $d$-bit data field ($D$), the sender appends $r$ zero bits: $D \cdot 2^r$.
  3. Divide $D \cdot 2^r$ by $G$ using **modulo-2 arithmetic** (XOR operations without carries/borrows).
  4. The remainder $R$ ($r$ bits) is appended to $D$.
  5. The frame transmitted is $D \cdot 2^r \text{ XOR } R$.
  6. The receiver divides the incoming frame by $G$. If the remainder is $0$, the frame is accepted; otherwise, an error is flagged.

---

## Section 3: Multiple Access Links and Protocols

### 1. Link Classification
* **Point-to-Point Link:** Single sender at one end and single receiver at the other (e.g., PPP, HDLC).
* **Broadcast Link:** Multiple sending and receiving nodes connected to a single shared physical channel (e.g., Ethernet, Wi-Fi, Satellite). If two nodes transmit simultaneously, a **collision** occurs.

---

### 2. Categorization of Multiple Access Protocols

```
                       Multiple Access Protocols
                                  |
     +----------------------------+----------------------------+
     |                            |                            |
Channel Partitioning         Random Access                 Taking Turns
 (TDMA, FDMA, CDMA)       (ALOHA, CSMA, CSMA/CD)        (Polling, Token Passing)
```

#### A. Channel Partitioning Protocols
* **TDMA (Time Division Multiple Access):** Access is divided into rounds, and each node receives a fixed-length time slot per round.
  * **Drawback:** Inefficient if a node has no data; slot remains idle. A single active node is constrained to a rate of $R/N$ (where $R$ is link bandwidth and $N$ is the number of nodes).
* **FDMA (Frequency Division Multiple Access):** Spectrum is divided into distinct frequency bands assigned to each node.
  * **Drawback:** Unused frequency bands remain idle, limiting single active nodes to $R/N$ bandwidth.

#### B. Random Access Protocols
Nodes transmit at full link capacity ($R$ bps). When collisions occur, affected nodes wait a random backoff delay before retransmitting.
* **CSMA (Carrier Sense Multiple Access):** "Listen before talk." If the channel is sensed busy, transmission is deferred.
  * *Why Collisions Still Occur:* **Propagation Delay**. Two distant nodes may sense an idle channel before another node's signal reaches them.
* **CSMA/CD (Collision Detection):**
  * Used in **wired half-duplex Ethernet**.
  * Listens while transmitting. If a collision is detected, transmission halts immediately, and the node enters exponential backoff to minimize channel waste.
* **CSMA/CA (Collision Avoidance):**
  * Used in **Wireless LANs (Wi-Fi 802.11)**.
  * Avoids collisions using explicitly structured frame exchanges (ACKs, RTS/CTS) because collision detection during transmission is unfeasible over wireless media.

#### C. Taking-Turns Protocols
* **Polling:** A master node invites slave nodes to transmit sequentially.
  * *Drawbacks:* High polling overhead, latency, and single point of failure (master node).
* **Token Passing:** A small control frame (the token) is passed sequentially from node to node. A node can transmit only while holding the token.
  * *Drawbacks:* Token propagation overhead, delay, and failure vulnerability if a token is lost.

---

## Section 4: Switched Local Area Networks

### 1. Addressing Mechanics: MAC vs. IP Addresses
| Property | IP Address | MAC Address |
| :--- | :--- | :--- |
| **Layer** | Network Layer (Layer 3) | Link Layer (Layer 2) |
| **Size** | 32-bit (IPv4) / 128-bit (IPv6) | 48-bit (6 bytes) |
| **Structure** | Hierarchical (Subnet + Host) | Flat / Permanent |
| **Function** | Identifies node location globally | Identifies specific interface locally |
| **Portability** | Non-portable (depends on attached subnet) | Fully portable (hardware bound) |
| **Analogy** | Postal Address | Social Security Number |

---

### 2. Address Resolution Protocol (ARP)
Translates an IPv4 address to its corresponding MAC address on a local broadcast link.

* **ARP Table:** A local cache stored by each host/router containing mapping entries: `< IP address; MAC address; TTL >`.
  * **Time-to-Live (TTL):** Time after which an entry is purged (typically 20 minutes).
* **Operation:**
  1. If Target IP is missing from the ARP Table, Host A broadcasts an **ARP Request**: `"Who has 192.0.2.20?"` (Destination MAC: `FF-FF-FF-FF-FF-FF`).
  2. Host B identifies its IP address and sends an **ARP Reply** directly to Host A: `"192.0.2.20 is at 00:11:22:33:44:55"`.

---

### 3. End-to-End Routing Walkthrough Across Subnets

#### Scenario
Host A (`111.111.111.111`, MAC: `74-29-9C-E8-FF-55`) sends a datagram to Host B (`222.222.222.222`, MAC: `49-BD-D2-C7-56-2A`) through Router R.

```
Subnet 1 (111.111.111.x)                      Subnet 2 (222.222.222.x)
+-----------------------+   Interface 1       +-----------------------+
|  Host A               |====================>|  Host B               |
| IP: 111.111.111.111   |   IP:111.111.111.110| IP: 222.222.222.222   |
| MAC:74-29-9C-E8-FF-55 |   MAC:E6-E9-00-17-..| MAC:49-BD-D2-C7-56-2A |
+-----------------------+        | Router R   +-----------------------+
                                 | Interface 2
                                 IP: 222.222.222.220
                                 MAC: 1A-23-F9-CD-06-9B
```

#### Step-by-Step Framing Process

1. **Host A Framing:**
   * **IP Header:** Source: `111.111.111.111` $\to$ Destination: `222.222.222.222`
   * **Link Frame Header:** Source MAC: `74-29-9C-E8-FF-55` $\to$ Destination MAC: `E6-E9-00-17-BB-4B` (Router R's Subnet 1 interface).
2. **Router R Receives & Processes Frame:**
   * Router R strips the link frame, extracts the IP datagram, checks the IP routing table, and determines that Host B is reached via Interface 2.
3. **Router R Re-Framing:**
   * **IP Header:** Remains unchanged ($IP_A \to IP_B$).
   * **Link Frame Header:** Source MAC: `1A-23-F9-CD-06-9B` (Router R's Subnet 2 interface) $\to$ Destination MAC: `49-BD-D2-C7-56-2A` (Host B's MAC).

---

### 4. Ethernet Technology
* **Market Position:** Dominant wired LAN standard due to low cost, simplicity, and continuous speed upgrades (10 Mbps to 10 Gbps+).
* **Physical Topologies:**
  * **Bus Topology (Legacy):** All nodes connected to a shared coaxial cable; single collision domain.
  * **Star Topology (Modern):** Nodes connect to a central active **Ethernet Switch**. Each link forms an independent collision domain running full-duplex.

---

### 5. Ethernet Switches vs. Routers

```
+-----------------------------------------------------------------+
|                        Host Application                         |
+-----------------------------------------------------------------+
|                           Transport                             |
+-----------------------------------------------------------------+
|                    Network Layer (Datagram)                     | <--- Router Operates Here
+-----------------------------------------------------------------+
|                     Link Layer (Frame)                          | <--- Switch Operates Here
+-----------------------------------------------------------------+
|                           Physical                              |
+-----------------------------------------------------------------+
```

#### Switches (Layer 2)
* **Function:** Store-and-forward link-layer frames based on destination MAC addresses.
* **Key Properties:**
  * **Transparent:** Hosts are unaware of switches on the LAN.
  * **Self-Learning / Plug-and-Play:** Builds forwarding tables automatically using flooding and source MAC address association. No manual configuration required.

#### Routers (Layer 3)
* **Function:** Store-and-forward network-layer datagrams based on destination IP addresses.
* **Key Properties:**
  * Require routing algorithms (e.g., RIP, OSPF, BGP) to calculate paths across subnets.