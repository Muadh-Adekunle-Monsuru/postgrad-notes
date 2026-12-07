

---

## 1. Introduction to the Control Plane

The network layer is split into two primary planes:
* **Data Plane:** Local, per-packet execution. Determines how a packet arriving on an input link is forwarded to an output link using local Forwarding Information Bases (FIB) / flow tables. Operates on a very fast, per-packet time scale.
* **Control Plane:** Network-wide logic. Determines the end-to-end path taken by packets from a source host to a destination host. Operates on an event-driven or periodic time scale.

### Comparison: Data Plane vs. Control Plane

| Dimension | Data Plane | Control Plane |
| :--- | :--- | :--- |
| **Primary Question** | Which output port should this packet use? | Which end-to-end path should reach the destination? |
| **Scope** | Single router; one packet at a time | Network-wide view; across multiple routers/destinations |
| **Inputs** | Packet header + Local FIB / Flow Table | Network topology, link metrics, policy constraints |
| **Action** | Lookup, queue, schedule, transmit | Topology discovery, exchange state, compute routes |
| **Time Scale** | Per packet (nanoseconds/microseconds) | Event-driven or periodic timers (seconds/minutes) |

### Control Plane Approaches
1. **Per-Router Control (Traditional):** Individual routing algorithm components exist in every single router and interact with each other via control plane protocols (e.g., OSPF, BGP) to compute local forwarding tables.
2. **Logically Centralized Control (SDN):** A centralized controller computes and installs forwarding/flow tables directly into the local Control Agents (CAs) of all network switches/routers.

---

## 2. Graph Abstraction & Routing Principles

A network of routers is abstracted as a weighted graph $G = (N, E)$:
* $N = \{u, v, w, x, y, z\}$: Set of routers (nodes).
* $E = \{(u,v), (u,x), \dots\}$: Set of physical links (edges).
* $c(x, y)$: Direct link cost between node $x$ and $y$ ($c(x, y) = \infty$ if $x$ and $y$ are not direct neighbors).

> **Link Cost Metrics:** Cost can represent physical distance, inverse of bandwidth, link delay, or current link congestion.

The total cost of a path $(x_1, x_2, \dots, x_p)$ is:
$$\text{Cost} = \sum_{i=1}^{p-1} c(x_i, x_{i+1})$$

The goal of a **routing algorithm** is to determine the least-cost path from a given source to a destination.

### Classification of Routing Algorithms
* **Global vs. Decentralized:**
  * **Global (Link State):** All nodes possess complete network topology and link-cost information.
  * **Decentralized (Distance Vector):** Nodes only know costs to direct neighbors; routes are computed iteratively through information exchanges with immediate neighbors.
* **Static vs. Dynamic:**
  * **Static:** Routes change slowly over time, typically through manual administrative configuration.
  * **Dynamic:** Routes update dynamically in response to topology or traffic cost changes.

---

## 3. Link-State (LS) Routing Algorithm: Dijkstra

In Link-State routing, every node broadcasts its local link information (Link-State Advertisements / LSAs) to the entire network so that all nodes build an identical topology database.

### Dijkstra’s Algorithm Notation
* $c(x, y)$: Direct cost from node $x$ to node $y$.
* $D(v)$: Current estimated least-cost path from source $u$ to destination $v$.
* $p(v)$: Predecessor node along the current best path from source $u$ to $v$.
* $N'$: Subset of nodes whose definitive least-cost path from the source is known.

### Algorithm Steps
1. **Initialization:**
   * $N' = \{u\}$ (source node)
   * For all nodes $v$:
     * If $v$ is a direct neighbor of $u$, $D(v) = c(u, v), p(v) = u$
     * Else, $D(v) = \infty$

2. **Loop:**
   * Find node $w \notin N'$ such that $D(w)$ is minimized.
   * Add $w$ to $N'$.
   * Update $D(v)$ for all neighbors $v$ of $w$ not yet in $N'$:
     $$D(v) = \min\big(D(v), D(w) + c(w, v)\big)$$
   * Until all network nodes are included in $N'$.

---

### Step-by-Step Numerical Example (Dijkstra)

#### Network Graph Topology:
* Nodes: $\{u, v, w, x, y, z\}$
* Direct Costs:
  * $c(u,v) = 2$, $c(u,x) = 1$, $c(u,w) = 5$
  * $c(v,x) = 2$, $c(v,w) = 3$
  * $c(x,w) = 3$, $c(x,y) = 1$
  * $c(w,y) = 1$, $c(w,z) = 5$
  * $c(y,z) = 2$

#### Execution Table (Source node $u$):

| Step | $N'$ | $D(v), p(v)$ | $D(w), p(w)$ | $D(x), p(x)$ | $D(y), p(y)$ | $D(z), p(z)$ | Notes / Selected Node |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | $\{u\}$ | $2, u$ | $5, u$ | $\mathbf{1, u}$ | $\infty$ | $\infty$ | Min $D(x)=1$, add $x$ |
| **1** | $\{u, x\}$ | $2, u$ | $4, x$ | $1, u$ | $\mathbf{2, x}$ | $\infty$ | $D(w)=\min(5, 1+3)=4$; $D(y)=1+1=2$. Min $D(v)=2, D(y)=2$. Pick $y$. |
| **2** | $\{u, x, y\}$ | $2, u$ | $\mathbf{3, y}$ | $1, u$ | $2, x$ | $4, y$ | $D(w)=\min(4, 2+1)=3$; $D(z)=2+2=4$. Min $D(v)=2$. Add $v$. |
| **3** | $\{u, x, y, v\}$ | $2, u$ | $\mathbf{3, y}$ | $1, u$ | $2, x$ | $4, y$ | No smaller path found via $v$. Min $D(w)=3$. Add $w$. |
| **4** | $\{u, x, y, v, w\}$| $2, u$ | $3, y$ | $1, u$ | $2, x$ | $\mathbf{4, y}$ | $D(z)=\min(4, 3+5)=4$. Add $z$. |
| **5** | $\{u, x, y, v, w, z\}$| $2, u$ | $3, y$ | $1, u$ | $2, x$ | $4, y$ | All nodes complete. |

#### Resulting Forwarding Table at Router $u$:

| Destination | Outgoing Next-Hop Link | Path Cost | Path |
| :---: | :---: | :---: | :--- |
| $v$ | $v$ | 2 | $u \to v$ |
| $w$ | $x$ | 3 | $u \to x \to y \to w$ |
| $x$ | $x$ | 1 | $u \to x$ |
| $y$ | $x$ | 2 | $u \to x \to y$ |
| $z$ | $x$ | 4 | $u \to x \to y \to z$ |

---

## 4. Distance-Vector (DV) Routing Algorithm

Distance-Vector algorithms are **distributed, iterative, and asynchronous**:
* **Distributed:** Nodes receive cost information only from direct neighbors, compute local updates, and re-distribute results.
* **Iterative:** Continues until no further updates are exchanged between neighbors (self-terminating).
* **Asynchronous:** Nodes do not need to operate in lockstep.

### Bellman-Ford Equation (Dynamic Programming)
Let $D_x(y)$ be the cost of the least-cost path from node $x$ to node $y$. The recurrence relation is:
$$D_x(y) = \min_{v} \Big\{ c(x, v) + D_v(y) \Big\}$$
where the minimum is calculated over all direct neighbors $v$ of node $x$.

---

### Step-by-Step Numerical Example (Bellman-Ford Computation)

Consider router $u$ trying to find the shortest path to destination $z$.
* Neighbors of $u$: $v, x, w$
* Direct link costs: $c(u,v) = 2$, $c(u,x) = 1$, $c(u,w) = 5$
* Reported neighbor estimates to $z$:
  * $D_v(z) = 5$
  * $D_x(z) = 3$
  * $D_w(z) = 3$

Applying Bellman-Ford at node $u$:
$$D_u(z) = \min \begin{cases} 
c(u,v) + D_v(z) = 2 + 5 = 7 \\ 
c(u,x) + D_x(z) = 1 + 3 = 4 \\ 
c(u,w) + D_w(z) = 5 + 3 = 8 
\end{cases} = 4$$

The minimum value is $4$, achieved via neighbor **$x$**. Node $x$ becomes the designated **next hop** for destination $z$.

---

### LS vs. DV Comparison

| Aspect | Link-State (LS) | Distance-Vector (DV) |
| :--- | :--- | :--- |
| **Message Complexity** | $O(|N|^2)$ messages broadcast network-wide | Local exchanges between direct neighbors only |
| **Convergence Speed** | Fast ($O(|N|^2)$ execution time); potential oscillations | Varies; can converge slowly or suffer from routing loops |
| **Robustness** | High: An errant node broadcasts bad link costs, but each router computes its own table independently. | Lower: Errant nodes can advertise incorrect path costs globally (e.g., black-holing or count-to-infinity). |
| **Primary Examples** | OSPF, IS-IS | RIP, EIGRP |

---

## 5. Hierarchical Routing & Scalable Internet Architecture

Running a single flat routing algorithm across the entire Internet is infeasible due to:
1. **Scale:** Billions of IP addresses cannot fit into a single router's memory table without overwhelming link capacity during route updates.
2. **Administrative Autonomy:** Each network provider (ISP, corporate network) needs sovereignty over internal network management and policies.

### Autonomous Systems (AS)
The Internet solves this by grouping routers into **Autonomous Systems (AS)** or domains.

* **Intra-AS (Intra-Domain) Routing:** Routing within a single AS. All routers inside the AS run the same intra-domain protocol (e.g., OSPF, RIP, EIGRP).
* **Inter-AS (Inter-Domain) Routing:** Routing between different ASes. Edge routers called **Gateway Routers** run inter-domain routing protocols (e.g., BGP).

```
 +------------------------+             +------------------------+
 |         AS 1           |             |         AS 2           |
 |  [Internal Routers]    |             |  [Internal Routers]    |
 |         |              |  eBGP Link  |         |              |
 | [Gateway Router 1c] <===================> [Gateway Router 2a] |
 +------------------------+             +------------------------+
```

### Key Intra-AS Protocols
* **RIP (Routing Information Protocol):** Classic DV, updates every 30s; legacy.
* **EIGRP (Enhanced Interior Gateway Routing Protocol):** Advanced DV algorithm.
* **OSPF (Open Shortest Path First):** Link-State protocol using Dijkstra's algorithm.
  * **Hierarchical OSPF:** Large ASes are structured into local **Areas** and a **Backbone Area** (Area 0) using *Area Border Routers* to summarize routes, limiting link-state floods within local boundaries.

---

## 6. Border Gateway Protocol (BGP)

BGP is the universal **inter-domain routing protocol** across the global Internet ("the glue of the Internet").

### BGP Sub-components
* **eBGP (External BGP):** Obtains destination subnet reachability information from neighboring ASes.
* **iBGP (Internal BGP):** Propagates learned reachability information to all internal routers within the local AS.

### BGP Mechanics & Path Attributes
BGP is a **Path-Vector Protocol**. Routes are advertised as a prefix along with critical policy attributes:
* **BGP Advertised Route:** `Prefix + Attributes`
* **AS-PATH:** Sequence of AS numbers through which the route advertisement has passed. Also serves to prevent routing loops.
* **NEXT-HOP:** IP address of the specific gateway router leading to the next AS.

#### Example Route Propagation:
1. AS3 advertises destination prefix $X$ to AS2 gateway $2c$: Route: `AS-PATH: [AS3], Prefix: X`.
2. AS2 accepts route, propagates inside AS2 via **iBGP**.
3. Gateway $2a$ advertises route to AS1 gateway $1c$ via **eBGP**: Route: `AS-PATH: [AS2, AS3], Prefix: X`.

### Autonomous System Numbers (ASNs)
* Globally unique 32-bit (formerly 16-bit) identifiers assigned by **IANA** through Regional Internet Registries (RIRs):
  * **ARIN** (North America)
  * **RIPE NCC** (Europe, Middle East, Central Asia)
  * **APNIC** (Asia/Pacific)
  * **LACNIC** (Latin America & Caribbean)
  * **AFRINIC** (Africa)

### Summary Comparison: Intra-AS vs. Inter-AS

| Property | Intra-AS Routing (e.g., OSPF) | Inter-AS Routing (BGP) |
| :--- | :--- | :--- |
| **Primary Goal** | Optimization & performance (shortest path, high bandwidth) | Policy enforcement & administrative control |
| **Policy** | Minimal; single administrative control | Critical; strict routing/transit policies between ISPs |
| **Scale** | Limited to single network domain | Global Internet scale (hundreds of thousands of ASes) |

---

## 7. Software-Defined Networking (SDN) Control Plane

Traditional networking couples data forwarding and control plane logic inside monolithic, proprietary router hardware (e.g., Cisco IOS).

### The SDN Paradigm
SDN separates the **Control Plane** from the underlying **Data Plane**:

```
+-----------------------------------------------------------+
|               Programmable Control Apps                   |  Application Layer
|         (Routing, Access Control, Load Balancing)        |
+-----------------------------------------------------------+
                             |
                             | OpenFlow / NBI
                             v
+-----------------------------------------------------------+
|          Logically Centralized Remote Controller           |  Control Plane
+-----------------------------------------------------------+
                             |
                             | Southbound Interface (SBI)
                             v
+-----------------------------------------------------------+
|     SDN-Enabled Data Plane Switches (Flow Tables)         |  Data Plane
+-----------------------------------------------------------+
```

### Key Characteristics of SDN
1. **Separation of Control & Data Planes:** Lightweight forwarding devices (switches) contain simple flow tables instead of complex per-router control software.
2. **Logically Centralized Control:** A remote SDN controller maintains a network-wide global view and computes optimized flow patterns.
3. **Flow-Based Forwarding:** Packet handling is dictated by generalized flow entries matching multiple header fields (e.g., OpenFlow standardizing rules like `Match -> Action`).
4. **Programmability:** Network behaviors (firewalls, routing algorithms, load balancers) are written as modular software applications running on top of the controller.