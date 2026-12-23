# Chapter 7: Deadlocks

*Source: Operating System Concepts – 8th Edition (Silberschatz, Galvin, and Gagne, ©2009)*

---

## 1. Objectives & Outline

### Chapter Objectives
- To develop a description of **deadlocks**, which prevent sets of concurrent processes from completing their tasks.
- To present different methods for **preventing**, **avoiding**, **detecting**, and **recovering** from deadlocks in a computer system.

### Module Outline
1. The Deadlock Problem
2. System Model
3. Deadlock Characterization
4. Methods for Handling Deadlocks
5. Deadlock Prevention
6. Deadlock Avoidance
7. Deadlock Detection
8. Recovery from Deadlock

---

## 2. The Deadlock Problem

A **deadlock** occurs when a set of blocked processes are each holding a resource and waiting to acquire a resource held by another process in the set.

### Examples
1. **Disk Drives:** A system has 2 disk drives. $P_1$ and $P_2$ each hold one disk drive and each needs another one.
2. **Semaphores:** Let `A` and `B` be semaphores initialized to `1`:

   | Process $P_0$ | Process $P_1$ |
   |---|---|
   | `wait(A);` | `wait(B);` |
   | `wait(B);` | `wait(A);` |
   
3. **Bridge Crossing Example:**
   - Traffic flows in only one direction.
   - Each section of the bridge can be viewed as a resource.
   - If a deadlock occurs, it can be resolved if one car backs up (**preempt resources and rollback**).
   - Several cars may have to be backed up if a deadlock occurs.
   - **Starvation** is possible.

*Note:* Most operating systems do not prevent or deal with deadlocks.

---

## 3. System Model

- Resource types: $R_1, R_2, \dots, R_m$ (e.g., CPU cycles, memory space, I/O devices).
- Each resource type $R_i$ has $W_i$ instances.
- Each process utilizes a resource in the following sequence:
  1. **Request**
  2. **Use**
  3. **Release**

---

## 4. Deadlock Characterization

### Four Necessary Conditions
Deadlock can arise if the following **four conditions hold simultaneously**:
1. **Mutual exclusion:** Only one process at a time can use a resource.
2. **Hold and wait:** A process holding at least one resource is waiting to acquire additional resources held by other processes.
3. **No preemption:** A resource can be released only voluntarily by the process holding it, after that process has completed its task.
4. **Circular wait:** There exists a set $\{P_0, P_1, \dots, P_n\}$ of waiting processes such that:
   - $P_0$ is waiting for a resource held by $P_1$,
   - $P_1$ is waiting for a resource held by $P_2$, $\dots$,
   - $P_{n-1}$ is waiting for a resource held by $P_n$, and
   - $P_n$ is waiting for a resource held by $P_0$.

### Resource-Allocation Graph (RAG)
A directed graph with a set of vertices $V$ and a set of edges $E$:
- $V$ is partitioned into two types:
  - $P = \{P_1, P_2, \dots, P_n\}$: all processes in the system (drawn as circles).
  - $R = \{R_1, R_2, \dots, R_m\}$: all resource types in the system (drawn as rectangles, with dots inside indicating the number of instances).
- Directed edges:
  - **Request edge:** $P_i \to R_j$ (process $P_i$ has requested an instance of $R_j$ and is waiting for it).
  - **Assignment edge:** $R_j \to P_i$ (an instance of $R_j$ has been allocated to $P_i$).

### Basic Facts About RAGs
- **If the graph contains no cycles** $\implies$ **no deadlock**.
- **If the graph contains a cycle:**
  - If there is only **one instance** per resource type $\implies$ **deadlock**.
  - If there are **several instances** per resource type $\implies$ **possibility of deadlock** (not guaranteed, because a process outside the cycle may release an instance and break the wait).

---

## 5. Methods for Handling Deadlocks

There are three general approaches to handling deadlocks:
1. **Ensure that the system will never enter a deadlock state** (Deadlock Prevention or Deadlock Avoidance).
2. **Allow the system to enter a deadlock state and then recover** (Deadlock Detection and Recovery).
3. **Ignore the problem** and pretend that deadlocks never occur in the system (used by most operating systems, including UNIX).

---

## 6. Deadlock Prevention

Deadlock prevention restrains the ways requests can be made so that **at least one** of the four necessary conditions cannot hold:

| Condition | Prevention Strategy | Drawbacks / Notes |
| :--- | :--- | :--- |
| **Mutual Exclusion** | Not required for sharable resources (e.g., read-only files). | Must hold for nonsharable resources; cannot generally be eliminated. |
| **Hold and Wait** | Guarantee that whenever a process requests a resource, it does not hold any other resources. Require a process to request and be allocated all its resources before execution begins, *or* allow a process to request resources only when it has none. | Low resource utilization; starvation is possible. |
| **No Preemption** | If a process holding some resources requests another resource that cannot be immediately allocated, all currently held resources are released (preempted) and added to the list of resources the process is waiting for. The process restarts only when it can regain its old resources plus the new ones. | Practical for resources whose state can be easily saved and restored (e.g., CPU registers, memory); difficult for others (e.g., mutex locks, printers). |
| **Circular Wait** | Impose a **total ordering** of all resource types and require that each process requests resources in an **increasing order of enumeration**. | May be inconvenient or reduce flexibility for programmers. |

---

## 7. Deadlock Avoidance

Deadlock avoidance requires additional **a priori** information about how resources will be requested.
- Simplest and most useful model: each process declares the **maximum number** of resources of each type that it may need.
- The deadlock-avoidance algorithm dynamically examines the **resource-allocation state** to ensure there can never be a circular-wait condition.
- The **resource-allocation state** is defined by:
  - The number of available resources,
  - The number of allocated resources, and
  - The maximum demands of the processes.

### Safe State
When a process requests an available resource, the system must decide if immediate allocation leaves the system in a **safe state**.

A system is in a **safe state** if there exists a **safe sequence** $\langle P_1, P_2, \dots, P_n \rangle$ of *all* processes in the system such that for each $P_i$, the resources that $P_i$ can still request can be satisfied by:
$$\text{currently available resources} + \text{resources held by all } P_j \text{ with } j < i$$

- If $P_i$'s resource needs are not immediately available, $P_i$ waits until all $P_j$ ($j < i$) finish.
- When $P_j$ finishes, $P_i$ obtains needed resources, executes, returns allocated resources, and terminates.
- When $P_i$ terminates, $P_{i+1}$ can obtain its needed resources, and so on.

### Basic Facts About Safe States
- **Safe state** $\implies$ **no deadlocks**.
- **Unsafe state** $\implies$ **possibility of deadlock** (deadlock is a subset of unsafe states).
- **Avoidance goal:** Ensure that the system will **never** enter an unsafe state.

### Avoidance Algorithms
1. **Single instance of each resource type:** Use a **Resource-Allocation Graph** (with claim edges).
2. **Multiple instances of a resource type:** Use the **Banker's Algorithm**.

---

### 7.1 Resource-Allocation Graph Algorithm (Single Instance)
- Introduces a **claim edge** $P_i \to R_j$ (dashed line) indicating that process $P_i$ *may* request resource $R_j$ in the future.
- Edge lifecycle:
  - Claim edge $\to$ **Request edge** when a process requests a resource.
  - Request edge $\to$ **Assignment edge** when the resource is allocated.
  - Assignment edge $\to$ **Claim edge** when the resource is released.
- Resources must be claimed *a priori* in the system.
- **Allocation Rule:** A request for $R_j$ by $P_i$ can be granted **only if** converting the request edge $P_i \to R_j$ to an assignment edge $R_j \to P_i$ does **not** result in the formation of a cycle in the graph.

---

### 7.2 Banker's Algorithm (Multiple Instances)
- Each process must *a priori* claim its maximum use.
- When a process requests a resource, it may have to wait.
- When a process gets all its resources, it must return them in a finite amount of time.

#### Data Structures
Let $n$ = number of processes, $m$ = number of resource types:
- **`Available`:** Vector of length $m$. If $\text{Available}[j] = k$, there are $k$ instances of resource type $R_j$ available.
- **`Max`:** $n \times m$ matrix. If $\text{Max}[i,j] = k$, then process $P_i$ may request at most $k$ instances of $R_j$.
- **`Allocation`:** $n \times m$ matrix. If $\text{Allocation}[i,j] = k$, then $P_i$ is currently allocated $k$ instances of $R_j$.
- **`Need`:** $n \times m$ matrix. If $\text{Need}[i,j] = k$, then $P_i$ may need $k$ more instances of $R_j$ to complete its task.
  $$\text{Need}[i, j] = \text{Max}[i, j] - \text{Allocation}[i, j]$$

#### Safety Algorithm
1. Let `Work` and `Finish` be vectors of length $m$ and $n$, respectively. Initialize:
   - $\text{Work} = \text{Available}$
   - $\text{Finish}[i] = \text{false}$ for $i = 0, 1, \dots, n - 1$
2. Find an $i$ such that both:
   - (a) $\text{Finish}[i] == \text{false}$
   - (b) $\text{Need}_i \le \text{Work}$
   If no such $i$ exists, go to Step 4.
3. $\text{Work} = \text{Work} + \text{Allocation}_i$
   $\text{Finish}[i] = \text{true}$
   Go to Step 2.
4. If $\text{Finish}[i] == \text{true}$ for all $i$, then the system is in a **safe state**.

#### Resource-Request Algorithm for Process $P_i$
Let $\text{Request}_i$ be the request vector for process $P_i$. If $\text{Request}_i[j] = k$, then $P_i$ wants $k$ instances of $R_j$:
1. If $\text{Request}_i \le \text{Need}_i$, go to Step 2. Otherwise, raise an **error condition** (process exceeded its maximum claim).
2. If $\text{Request}_i \le \text{Available}$, go to Step 3. Otherwise, $P_i$ **must wait** (resources are not available).
3. **Pretend** to allocate the requested resources to $P_i$ by modifying the state:
   - $\text{Available} = \text{Available} - \text{Request}_i$
   - $\text{Allocation}_i = \text{Allocation}_i + \text{Request}_i$
   - $\text{Need}_i = \text{Need}_i - \text{Request}_i$
   - Run the **Safety Algorithm**:
     - If **safe** $\implies$ resources are allocated to $P_i$.
     - If **unsafe** $\implies$ $P_i$ must wait, and the old resource-allocation state is restored.

#### Worked Example (Time $T_0$)
- 5 processes: $P_0$ through $P_4$.
- 3 resource types: `A` (10 instances), `B` (5 instances), `C` (7 instances).

| Process | Allocation (A B C) | Max (A B C) | Need (A B C) | Available (A B C) |
| :--- | :---: | :---: | :---: | :---: |
| $P_0$ | `0 1 0` | `7 5 3` | `7 4 3` | `3 3 2` |
| $P_1$ | `2 0 0` | `3 2 2` | `1 2 2` | |
| $P_2$ | `3 0 2` | `9 0 2` | `6 0 0` | |
| $P_3$ | `2 1 1` | `2 2 2` | `0 1 1` | |
| $P_4$ | `0 0 2` | `4 3 3` | `4 3 1` | |

- The system is in a **safe state** because the sequence $\langle P_1, P_3, P_4, P_2, P_0 \rangle$ satisfies the safety criteria.

**Request Check: $P_1$ requests `(1, 0, 2)`**
- $\text{Request}_1 \le \text{Need}_1$: $(1,0,2) \le (1,2,2)$ (true).
- $\text{Request}_1 \le \text{Available}$: $(1,0,2) \le (3,3,2)$ (true).
- New state: `Available = (2, 3, 0)`, $P_1$ `Allocation = (3, 0, 2)`, $P_1$ `Need = (0, 2, 0)`.
- Safety algorithm finds safe sequence $\langle P_1, P_3, P_4, P_0, P_2 \rangle$ $\implies$ **Request can be granted**.
- *Follow-up questions posed in slides:*
  - Can request for `(3, 3, 0)` by $P_4$ be granted? *(No, exceeds `Available = (2, 3, 0)`.)*
  - Can request for `(0, 2, 0)` by $P_0$ be granted? *(No, although available, resulting state would be unsafe.)*

---

## 8. Deadlock Detection

If a system does not employ either deadlock prevention or deadlock avoidance, it may enter a deadlock state. In this case, it needs:
1. A **detection algorithm** to determine whether a deadlock has occurred.
2. A **recovery scheme** to recover from the deadlock.

### 8.1 Single Instance of Each Resource Type
- Maintain a **wait-for graph** (obtained from the RAG by removing resource nodes and collapsing edges):
  - Nodes are processes.
  - Directed edge $P_i \to P_j$ exists if $P_i$ is waiting for $P_j$.
- Periodically invoke an algorithm that searches for a **cycle** in the graph.
  - If a cycle exists $\implies$ **deadlock exists**.
- Time complexity: $O(n^2)$ operations, where $n$ is the number of vertices (processes).

### 8.2 Several Instances of a Resource Type
#### Data Structures
- **`Available`:** Vector of length $m$ indicating the number of available resources of each type.
- **`Allocation`:** $n \times m$ matrix defining the number of resources of each type currently allocated to each process.
- **`Request`:** $n \times m$ matrix indicating the current request of each process. If $\text{Request}[i][j] = k$, then $P_i$ is requesting $k$ more instances of $R_j$.

#### Detection Algorithm
1. Let `Work` and `Finish` be vectors of length $m$ and $n$, respectively. Initialize:
   - (a) $\text{Work} = \text{Available}$
   - (b) For $i = 1, 2, \dots, n$: if $\text{Allocation}_i \ne 0$, then $\text{Finish}[i] = \text{false}$; otherwise $\text{Finish}[i] = \text{true}$.
2. Find an index $i$ such that both:
   - (a) $\text{Finish}[i] == \text{false}$
   - (b) $\text{Request}_i \le \text{Work}$
   If no such $i$ exists, go to Step 4.
3. $\text{Work} = \text{Work} + \text{Allocation}_i$
   $\text{Finish}[i] = \text{true}$
   Go to Step 2.
4. If $\text{Finish}[i] == \text{false}$ for some $i$ ($1 \le i \le n$), then the system is in a **deadlock state**. Moreover, every process $P_i$ with $\text{Finish}[i] == \text{false}$ is **deadlocked**.

- Time complexity: $O(m \times n^2)$ operations.

#### Worked Example (Time $T_0$)
- 5 processes: $P_0$ through $P_4$; 3 resource types: `A` (7 instances), `B` (2 instances), `C` (6 instances).

| Process | Allocation (A B C) | Request (A B C) | Available (A B C) |
| :--- | :---: | :---: | :---: |
| $P_0$ | `0 1 0` | `0 0 0` | `0 0 0` |
| $P_1$ | `2 0 0` | `2 0 2` | |
| $P_2$ | `3 0 3` | `0 0 0` | |
| $P_3$ | `2 1 1` | `1 0 0` | |
| $P_4$ | `0 0 2` | `0 0 2` | |

- Sequence $\langle P_0, P_2, P_3, P_1, P_4 \rangle$ results in $\text{Finish}[i] = \text{true}$ for all $i$ $\implies$ **no deadlock**.
- **If $P_2$ requests an additional instance of `C`** ($P_2$ `Request` becomes `0 0 1`):
  - The system can reclaim resources held by $P_0$ (`Work = (0, 1, 0)`), but that is insufficient to fulfill any other process's request.
  - **Deadlock exists**, consisting of processes $P_1, P_2, P_3,$ and $P_4$.

### 8.3 Detection-Algorithm Usage
When and how often to invoke the detection algorithm depends on:
1. How often a deadlock is likely to occur.
2. How many processes will need to be rolled back (one for each disjoint cycle).

*Note:* If the detection algorithm is invoked arbitrarily, there may be many cycles in the resource graph, making it impossible to determine which of the deadlocked processes "caused" the deadlock.

---

## 9. Recovery from Deadlock

### 9.1 Process Termination
Two options:
1. **Abort all deadlocked processes.**
2. **Abort one process at a time** until the deadlock cycle is eliminated.

Factors considered when choosing which process to abort:
- Priority of the process.
- How long the process has computed, and how much longer to completion.
- Resources the process has used.
- Resources the process needs to complete.
- How many processes will need to be terminated.
- Whether the process is interactive or batch.

### 9.2 Resource Preemption
Three key issues to address:
1. **Selecting a victim:** Choose which resources and processes to preempt to **minimize cost**.
2. **Rollback:** Return the preempted process to some **safe state** and restart it from that state.
3. **Starvation:** Ensure the same process is not always picked as the victim (e.g., include the **number of rollbacks** in the cost factor).