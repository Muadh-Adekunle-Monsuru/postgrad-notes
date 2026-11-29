# Comprehensive Study Guide: CPU Scheduling

---

## 1. Fundamental Concepts & CPU Execution Dynamics

### 1.1 Multiprogramming & The CPU-I/O Burst Cycle
The primary objective of a multiprogrammed operating system is to maximize **CPU utilization** by keeping the processor busy at all times. In a single-program system, whenever an application requests an I/O operation (such as reading from a disk or waiting for user input), the CPU sits idle. Multiprogramming overcomes this inefficiency by holding multiple processes in memory simultaneously: when one process must wait, the operating system takes the CPU away from that process and assigns it to another.

Process execution consists of an alternating cycle of **CPU execution** (CPU burst) and **I/O wait** (I/O burst):
- **CPU Burst:** The duration during which the process actively executes instructions on the CPU (e.g., `load`, `store`, `add`, `increment`).
- **I/O Burst:** The period during which the process waits for an I/O device to complete data transfer or an event to occur.

An execution sequence typically begins with a CPU burst, followed by an I/O burst, followed by another CPU burst, and so on, terminating with a final CPU burst that requests system shutdown.

```
+------------------+------------------+------------------+------------------+
|    CPU Burst     |    I/O Burst     |    CPU Burst     |    I/O Burst     | ...
| (load, add, etc.)| (wait for disk)  | (store, inc, etc)| (wait for net)   |
+------------------+------------------+------------------+------------------+
```

### 1.2 Histogram of CPU-Burst Durations
Empirical data collected across diverse workloads reveals an exponential distribution of CPU-burst durations:
- **Short CPU Bursts:** Very high frequency. Most CPU bursts are short (typically 1 to 8 milliseconds). These are characteristic of I/O-bound programs or interactive applications that frequently yield control.
- **Long CPU Bursts:** Very low frequency. Few CPU bursts are long (30+ milliseconds). These are characteristic of CPU-bound tasks such as scientific computing or video rendering.

---

## 2. CPU Scheduler & Dispatcher Mechanics

### 2.1 The CPU Scheduler
The **CPU Scheduler** (also known as the short-term scheduler) selects a process from among the ready processes in memory and allocates the CPU to it. The **Ready Queue** contains all processes waiting to run; it is not necessarily a First-In, First-Out (FIFO) queue and can be structured as a FIFO queue, priority queue, tree, or linked list.

#### CPU Scheduling Decision Triggers
CPU scheduling decisions take place under four distinct process state transitions:
1. **Running $\rightarrow$ Waiting State:** When a process requests I/O or calls a wait primitive (e.g., waiting for a child process to terminate).
2. **Running $\rightarrow$ Ready State:** When an interrupt occurs (e.g., timer interrupt in time-sharing systems).
3. **Waiting $\rightarrow$ Ready State:** When I/O completes or an event for which the process was waiting occurs.
4. **Terminates:** When execution finishes.

### 2.2 Preemptive vs. Non-Preemptive Scheduling
- **Non-Preemptive Scheduling (Cooperative):** Once the CPU has been allocated to a process, the process keeps the CPU until it either terminates or yields control by switching to a waiting state (Triggers 1 and 4 only).
  - *Advantage:* Simple to design; avoids race conditions on kernel data structures.
  - *Disadvantage:* A rogue or infinite-loop process can freeze the entire system.
- **Preemptive Scheduling:** The OS can interrupt a currently running process and move it back to the ready state even if it has not requested I/O or terminated (Triggers 2 and 3).
  - *Advantage:* Ensures fair sharing, high responsiveness for interactive tasks, and strict real-time guarantees.
  - *Disadvantage:* Introduces race conditions when processes share data, requiring synchronization mechanisms (locks, mutexes, semaphores).

#### Preemption Considerations in System Design
1. **Shared Data Access:** If Process $A$ is preempted while updating a shared structure and Process $B$ reads that structure, data corruption occurs.
2. **Kernel Mode Preemption:** If a system call is executing inside kernel space on behalf of Process $A$ and is preempted to run Process $B$, kernel data structures must be maintained in a consistent state.
3. **Interrupt Processing:** Interrupts can occur at arbitrary points. Critical sections of OS code must disable interrupts to prevent catastrophic corruption.

### 2.3 The Dispatcher & Dispatch Latency
The **Dispatcher** is the module that gives control of the CPU to the process selected by the short-term scheduler. It performs three critical operations:
1. **Context Switching:** Saving the state (registers, program counter, stack pointer) of the old process into its Process Control Block (PCB) and loading the saved state of the new process.
2. **Switching to User Mode:** Changing CPU privilege level from kernel/supervisor mode to user mode.
3. **Jumping to Restart Instruction:** Setting the program counter to the exact instruction address where the newly selected process should resume.

**Dispatch Latency:** The time required by the dispatcher to stop one process and start another running. This context switch overhead represents pure lost CPU capability, so minimizing dispatch latency is a major OS design goal.

```
Time ------------------------------------------------------------------------>
[ Process A Running ] -> | Dispatch Latency | -> [ Process B Running ]
                         | - Save A state   |
                         | - Load B state   |
                         | - Switch to User |
```

---

## 3. Scheduling Optimization Criteria

To evaluate and compare scheduling algorithms, operating systems rely on five core criteria:

| Metric | Definition | Optimization Goal |
| :--- | :--- | :--- |
| **CPU Utilization** | Percentage of time the CPU is actively executing user or kernel tasks. | **Maximize** (Ideally $40\%$ under light load to $90\%+$ under heavy load) |
| **Throughput** | Number of completed processes per unit of time (e.g., processes/sec). | **Maximize** |
| **Turnaround Time** | Total elapsed time from process submission to its complete termination. Includes time spent waiting in ready queue, executing on CPU, and doing I/O. | **Minimize** |
| **Waiting Time** | Cumulative time spent by a process sitting in the ready queue waiting to be allocated the CPU. | **Minimize** |
| **Response Time** | Time elapsed from submission of a request until the **first response** is produced (crucial in interactive/time-sharing environments). | **Minimize** |

---

## 4. Single-Processor CPU Scheduling Algorithms

### 4.1 First-Come, First-Served (FCFS) Scheduling
- **Mechanism:** The CPU is allocated to processes in the exact order of their arrival (FIFO ready queue implementation).
- **Type:** Non-preemptive.

#### Example & The Convoy Effect
Consider three processes arriving at time $t = 0$:

| Process | Burst Time |
| :---: | :---: |
| $P_1$ | $24$ |
| $P_2$ | $3$ |
| $P_3$ | $3$ |

**Case A: Arrival Order $P_1, P_2, P_3$**

Gantt Chart:
```
+-----------------------------------+-------+-------+
|                P1                 |  P2   |  P3   |
+-----------------------------------+-------+-------+
0                                  24      27      30
```
- Waiting Times: $P_1 = 0$, $P_2 = 24$, $P_3 = 27$
- **Average Waiting Time:** $\frac{0 + 24 + 27}{3} = \frac{51}{3} = 17 \text{ ms}$

**Case B: Arrival Order $P_2, P_3, P_1$**

Gantt Chart:
```
+-------+-------+-----------------------------------+
|  P2   |  P3   |                P1                 |
+-------+-------+-----------------------------------+
0       3       6                                  30
```
- Waiting Times: $P_1 = 6$, $P_2 = 0$, $P_3 = 3$
- **Average Waiting Time:** $\frac{6 + 0 + 3}{3} = \frac{9}{3} = 3 \text{ ms}$

> **Concept Explanation — The Convoy Effect:**
> The **Convoy Effect** occurs when a long CPU-bound process holds the CPU while numerous short I/O-bound processes wait in the ready queue. As a result, I/O devices sit idle while waiting for short processes to execute their brief CPU bursts, leading to inefficient resource usage across the entire system.

---

### 4.2 Shortest-Job-First (SJF) Scheduling
- **Mechanism:** Associates each process with the length of its next CPU burst. The process with the shortest next burst length is selected.
- **Properties:** Provably **optimal** for minimizing average waiting time for a given set of stationary processes.
- **Implementations:**
  - **Non-Preemptive SJF:** Once a process starts running, it cannot be interrupted until its burst completes.
  - **Preemptive SJF (Shortest-Remaining-Time-First - SRTF):** If a new process arrives with a CPU burst shorter than the remaining time of the currently executing process, the current process is preempted.

#### Predicting the Length of the Next CPU Burst
Because future CPU burst lengths cannot be known in advance, the OS estimates them based on previous performance using **Exponential Averaging**:

$$\tau_{n+1} = \alpha t_n + (1 - \alpha)\tau_n$$

Where:
- $t_n = \text{actual length of the } n\text{-th CPU burst}$
- $\tau_n = \text{predicted value for the } n\text{-th CPU burst}$
- $\tau_{n+1} = \text{predicted value for the next } (n+1)\text{-th CPU burst}$
- $\alpha = \text{relative weighting parameter } (0 \le \alpha \le 1)$

##### Mathematical Expansion & Weight Decay
Expanding the recurrence relation reveals how older history is exponentially discounted:

$$\tau_{n+1} = \alpha t_n + (1 - \alpha)\alpha t_{n-1} + \dots + (1 - \alpha)^j \alpha t_{n-j} + \dots + (1 - \alpha)^{n+1} \tau_0$$

Since both $\alpha$ and $(1 - \alpha)$ are $\le 1$, each successive term has less weight than its predecessor.

- **If $\alpha = 0$:** $\tau_{n+1} = \tau_n$. Recent history has no impact; predictions stay static.
- **If $\alpha = 1$:** $\tau_{n+1} = t_n$. Only the most recent burst matters; older history is ignored.
- **Standard Setting ($\alpha = 0.5$):** Gives equal weight to the most recent observation and accumulated historical predictions.

#### Preemptive SJF (SRTF) Worked Example
Consider four processes arriving at different times:

| Process | Arrival Time | Burst Time |
| :---: | :---: | :---: |
| $P_1$ | $0$ | $8$ |
| $P_2$ | $1$ | $4$ |
| $P_3$ | $2$ | $9$ |
| $P_4$ | $3$ | $5$ |

**Execution Timeline Step-by-Step:**
- **$t = 0$:** Only $P_1$ arrives. Starts running (remaining time $8$).
- **$t = 1$:** $P_2$ arrives (burst $4$). Remaining time of $P_1$ is $7$. Since $4 < 7$, $P_1$ is preempted and $P_2$ starts running.
- **$t = 2$:** $P_3$ arrives (burst $9$). $P_2$ remaining time is $3$. $P_2$ continues.
- **$t = 3$:** $P_4$ arrives (burst $5$). $P_2$ remaining time is $2$. $P_2$ continues.
- **$t = 5$:** $P_2$ finishes. Ready queue has $P_1(7), P_3(9), P_4(5)$. Shortest is $P_4(5)$. $P_4$ starts.
- **$t = 10$:** $P_4$ finishes. Ready queue has $P_1(7), P_3(9)$. Shortest is $P_1(7)$. $P_1$ resumes.
- **$t = 17$:** $P_1$ finishes. Ready queue has $P_3(9)$. $P_3$ starts.
- **$t = 26$:** $P_3$ finishes.

Gantt Chart:
```
+----+-------+------------+----------------+-------------------+
| P1 |  P2   |     P4     |       P1       |        P3         |
+----+-------+------------+----------------+-------------------+
0    1       5            10               17                  26
```

**Calculation of Waiting Times:**
$$\text{Waiting Time} = \text{Completion Time} - \text{Arrival Time} - \text{Burst Time}$$

- $P_1$: $17 - 0 - 8 = 9 \text{ ms}$ (Executed $[0,1]$ and $[10,17]$, waited $[1,10]$)
- $P_2$: $5 - 1 - 4 = 0 \text{ ms}$ (Executed $[1,5]$ immediately)
- $P_3$: $26 - 2 - 9 = 15 \text{ ms}$ (Waited $[2,17]$)
- $P_4$: $10 - 3 - 5 = 2 \text{ ms}$ (Waited $[3,5]$)

$$\text{Average Waiting Time} = \frac{9 + 0 + 15 + 2}{4} = \frac{26}{4} = 6.5 \text{ ms}$$

---

### 4.3 Priority Scheduling
- **Mechanism:** Each process is assigned a priority rank (typically an integer). The CPU is allocated to the process with the highest priority.
  - *Convention Note:* In many systems (including UNIX/Linux), a **smaller integer indicates a higher priority**.
- **Relation to SJF:** SJF is a special case of priority scheduling where the priority is defined as the inverse of the predicted next CPU burst time.

#### The Problem of Starvation (Indefinite Blocking)
Low-priority processes may wait indefinitely in a heavily loaded system if high-priority processes continue to arrive.

> **Solution — Aging:**
> **Aging** is a technique that gradually increases the priority of processes that wait in the system for long periods. For instance, if priorities range from $0$ (highest) to $127$ (lowest), the OS might decrease the priority number of a waiting process by $1$ every $15$ minutes. Eventually, even a low-priority process becomes the highest-priority process in the system and executes.

---

### 4.4 Round-Robin (RR) Scheduling
- **Mechanism:** Designed for time-sharing systems. The ready queue is treated as a circular queue. The CPU scheduler allocates a small time slice called a **Time Quantum** ($q$), typically $10$ to $100$ milliseconds.
- **Execution Flow:**
  - The process executes until $q$ expires or it performs an I/O operation.
  - If $q$ expires, the process is preempted by a hardware timer interrupt and appended to the tail of the ready queue.
- **Properties:** If there are $n$ processes in the ready queue and the time quantum is $q$:
  - Each process gets $\frac{1}{n}$ of the CPU time in chunks of at most $q$ units at once.
  - No process waits more than $(n - 1)q$ time units until its next time slice.

#### Impact of Time Quantum Size ($q$)
- **If $q$ is extremely large ($q \rightarrow \infty$):** RR behaves identically to FCFS.
- **If $q$ is extremely small ($q \approx 0$):** RR produces **processor sharing**, giving the illusion that each of $n$ processes runs on its own CPU at $\frac{1}{n}$-th speed.
- **Context Switch Overhead Trade-off:** If $q$ is set too small relative to context switch time, context switching consumes a large portion of total CPU execution time.

```
Process Time = 10 units

Case 1: Quantum = 12
+---------------------------------------------------+  (0 Context Switches)
|                      P1 (10)                      |
+---------------------------------------------------+

Case 2: Quantum = 6
+-----------------------+ +-------------------------+  (1 Context Switch)
|        P1 (6)         | |         P1 (4)          |
+-----------------------+ +-------------------------+

Case 3: Quantum = 1 (Excessive Overhead)
+-+-+-+-+-+-+-+-+-+-+                                 (9 Context Switches)
|P|P|P|P|P|P|P|P|P|P|
+-+-+-+-+-+-+-+-+-+-+
```

> **Rule of Thumb:** Approximately **$80\%$ of CPU bursts** should be shorter than the time quantum $q$. Standard modern system quantum values range from $10 \text{ ms}$ to $100 \text{ ms}$, while context switch latencies are $< 10 \text{ }\mu\text{s}$.

---

### 4.5 Multilevel Queue Scheduling
When processes are easily classified into distinct groups, the ready queue is partitioned into separate queues (e.g., Interactive/Foreground vs. Batch/Background):
- Each queue has its own internal scheduling algorithm (e.g., Foreground uses Round-Robin; Background uses FCFS).
- **Inter-Queue Scheduling:** Determines how CPU time is divided among the queues:
  1. **Fixed Priority Preemptive Scheduling:** Highest-priority queue is served first. Lower queues execute only if all higher queues are empty. *(Risk: Starvation).*
  2. **Time-Slice Scheduling:** Each queue receives a fixed percentage of CPU time. For example: $80\%$ of CPU time to Foreground (RR), $20\%$ to Background (FCFS).

```
Highest Priority  +-----------------------------------+  (RR)
                  |        System Processes           |
                  +-----------------------------------+
                  +-----------------------------------+  (RR)
                  |      Interactive Processes        |
                  +-----------------------------------+
                  +-----------------------------------+  (FCFS)
Lowest Priority   |        Batch Processes            |
                  +-----------------------------------+
```

---

### 4.6 Multilevel Feedback Queue (MLFQ) Scheduling
Unlike standard Multilevel Queue scheduling, **Multilevel Feedback Queue** allows processes to move between queues based on their past execution behavior.

#### Defining Parameters of MLFQ
1. The number of queues.
2. The scheduling algorithm for each queue.
3. The method used to **upgrade** a process to a higher-priority queue (preventing starvation).
4. The method used to **demote** a process to a lower-priority queue (preventing CPU-bound tasks from starving interactive tasks).
5. The method used to determine which queue a process will enter upon arrival.

#### Detailed Operation of an Example MLFQ

```
Queue 0 (RR, q = 8 ms)   ====> [Unfinished] ====> Demoted to Q1
Queue 1 (RR, q = 16 ms)  ====> [Unfinished] ====> Demoted to Q2
Queue 2 (FCFS)           ====> Serviced when Q0 and Q1 are empty
```

1. **New Arrival:** A new process enters Queue $Q_0$ (Round-Robin, $q = 8\text{ ms}$).
2. **First Run:** If it finishes within $8\text{ ms}$, it leaves the system.
3. **Demotion Step 1:** If it exhausts its full $8\text{ ms}$ quantum without yielding, it is preempted and demoted to Queue $Q_1$ (Round-Robin, $q = 16\text{ ms}$).
4. **Second Run:** When $Q_0$ is empty, processes in $Q_1$ run. If the process does not complete within its $16\text{ ms}$ quantum, it is preempted and demoted to Queue $Q_2$ (FCFS).
5. **Final Stage:** Queue $Q_2$ runs only when both $Q_0$ and $Q_1$ are completely empty.

> **Why MLFQ is Effective:** It automatically separates processes by CPU-burst length. Short interactive processes quickly execute in high-priority queues, while long CPU-bound tasks naturally sink to low-priority queues.

---

## 5. Thread Scheduling

Modern operating systems schedule kernel-level threads rather than entire processes.

### 5.1 Contention Scopes
- **Process-Contention Scope (PCS):** Applies to systems using Many-to-One or Many-to-Many thread models. The thread library schedules user-level threads onto an available **Lightweight Process (LWP)**. Competition for CPU time takes place **among threads belonging to the same process**.
- **System-Contention Scope (SCS):** Direct kernel-level thread scheduling. Competition for CPU time takes place **among all threads in the system**. Systems using the One-to-One thread model (e.g., Linux, Windows) use SCS exclusively.

### 5.2 POSIX Pthread Scheduling API
The POSIX standard allows programmers to select PCS or SCS during thread attribute initialization:

```c
#include <pthread.h>
#include <stdio.h>

#define NUM_THREADS 5

int main(int argc, char *argv[]) {
    int i;
    pthread_t tid[NUM_THREADS];
    pthread_attr_t attr;

    /* Initialize default thread attributes */
    pthread_attr_init(&attr);

    /* Set contention scope to SYSTEM (SCS) */
    pthread_attr_setscope(&attr, PTHREAD_SCOPE_SYSTEM);

    /* Set scheduling policy (SCHED_FIFO, SCHED_RR, or SCHED_OTHER) */
    pthread_attr_setschedpolicy(&attr, SCHED_OTHER);

    /* Create threads */
    for (i = 0; i < NUM_THREADS; i++)
        pthread_create(&tid[i], &attr, runner, NULL);

    /* Join threads */
    for (i = 0; i < NUM_THREADS; i++)
        pthread_join(tid[i], NULL);
}

void *runner(void *param) {
    printf("Executing POSIX thread\n");
    pthread_exit(0);
}
```
*Note:* Linux and macOS only support `PTHREAD_SCOPE_SYSTEM`.

---

## 6. Multiple-Processor & Multicore Scheduling

### 6.1 Multiprocessor System Architectures
- **Asymmetric Multiprocessing:** A single master processor handles all system data structures, I/O processing, and scheduling; secondary processors execute only user code. Eliminates data sharing and locking overhead, but the master processor can become a bottleneck.
- **Symmetric Multiprocessing (SMP):** Each processor is self-scheduling. Processors pull tasks from a **common ready queue** or from their **private ready queues**. Private ready queues avoid locking contention on a shared queue and are standard in modern systems.

### 6.2 Processor Affinity & NUMA
- **Processor Affinity:** Because a running process populates processor caches with its working set, moving a process to a different CPU invalidates cache state and incurs high memory fetch penalties. Systems strive to keep a process running on the same processor.
  - **Soft Affinity:** The OS attempts to keep a process on the same CPU, but may move it during load balancing.
  - **Hard Affinity:** The application explicitly restricts itself to run on a specific subset of processors (e.g., using `sched_setaffinity()` in Linux).

#### Non-Uniform Memory Access (NUMA) Considerations
In NUMA architectures, a CPU can access its local system memory faster than non-local memory attached to other CPU sockets. NUMA-aware schedulers assign processes to CPUs located physically closest to the memory regions holding the process's data.

```
+--------------------------+          +--------------------------+
|       NUMA Node 0        |          |       NUMA Node 1        |
| +-------+   +----------+ |          | +-------+   +----------+ |
| | CPU 0 |<->| Local Mem| |          | | CPU 1 |<->| Local Mem| |
| +-------+   +----------+ |          | +-------+   +----------+ |
+--------------^-----------+          +--------------^-----------+
               |              Slow Access            |
               +-------------------------------------+
```

### 6.3 Multicore Processors & Hardware Multithreading
Modern CPU chips contain multiple physical processing **cores**. A physical core may also feature hardware multithreading (e.g., Intel Hyper-Threading), exposing multiple **logical CPUs** to the OS.

#### The Memory Stall Phenomenon
When a hardware thread accesses system memory, it frequently experiences a **Memory Stall**—waiting hundreds of clock cycles for data retrieval.

```
Single-Threaded Execution:
+-----------+-----------------------+-----------+-----------------------+
| Compute C |    Memory Stall M     | Compute C |    Memory Stall M     |
+-----------+-----------------------+-----------+-----------------------+

Hardware Multithreaded Execution (Interleaved):
Thread 0: | Compute C | Memory Stall M | Compute C | Memory Stall M |
Thread 1: | Idle      | Compute C      | Idle      | Compute C      |
```
By placing multiple hardware threads per core, when Thread 0 stalls for memory, the core hardware switches instantly to Thread 1, maximizing hardware throughput.

---

## 7. Virtualization and Scheduling Challenges

When running a Hypervisor/Virtual Machine (VM) architecture:
1. The **Hypervisor** schedules physical CPUs among various Guest Operating Systems.
2. Each **Guest OS** schedules its own internal processes onto virtual CPUs, unaware that it does not own the physical hardware.
3. **Performance Impact:** A Guest OS scheduler might expect a time quantum of $10\text{ ms}$, but the hypervisor may preempt the entire VM mid-quantum. This can distort virtual time-of-day clocks, increase response latency, and undermine the guest OS's scheduling optimizations.

---

## 8. Real-World Operating System Examples

### 8.1 Solaris Scheduling
Solaris relies on priority-based thread scheduling organized into 6 distinct classes:
1. **Real-Time (RT):** Highest priority; guaranteed response time.
2. **System (SYS):** Kernel threads (e.g., memory management, disk I/O daemons).
3. **Interactive (IA):** Optimized for window management and user applications.
4. **Time Sharing (TS):** Default class; dynamic priority adjustment.
5. **Fair Share (FSS):** Schedules based on assigned resource shares rather than individual priorities.
6. **Fixed Priority (FX):** Fixed static priorities that do not change dynamically.

```
Global Priority  Class-Specific Priorities
160 - 169       Real-Time Threads  (Highest Priority, run first)
100 - 159       Interrupt & System Threads
60 - 99         Fixed Priority / Fair Share
0 - 59          Time-Sharing / Interactive Threads (Lowest Priority)
```

Solaris uses a configurable **Dispatch Table** for the Time-Sharing class to adjust priorities based on CPU usage and wait conditions:

| Global Priority | Time Quantum ($q$) | Quantum Expired Priority | Return from Sleep Priority |
| :---: | :---: | :---: | :---: |
| $0$ | $200\text{ ms}$ | $0$ | $50$ |
| $20$ | $120\text{ ms}$ | $10$ | $52$ |
| $50$ | $40\text{ ms}$ | $40$ | $58$ |
| $59$ | $20\text{ ms}$ | $49$ | $59$ |

> **Key Takeaway from Table:** Processes using their entire time quantum are demoted to lower priorities with longer quanta (CPU-bound). Processes returning from I/O sleep are boosted to higher priorities with shorter quanta (interactive).

---

### 8.2 Windows XP Scheduling
Windows uses a **32-level priority-based preemptive scheduling engine**:
- **Real-Time Priorities ($16 - 31$):** Fixed priorities; cannot be dynamically adjusted by the OS.
- **Variable Priorities ($1 - 15$):** Dynamically adjusted based on thread activity.
- **Idle Priority ($0$):** Reserved for system memory management/zero-page thread.

#### Priority Structure
Win32 API exposes **Priority Classes** for processes combined with **Relative Priorities** for internal threads:

| Priority Class | Thread Relative Priority | Numeric Base Priority |
| :--- | :--- | :---: |
| `REALTIME_PRIORITY_CLASS` | `TIME_CRITICAL` | $31$ |
| `HIGH_PRIORITY_CLASS` | `HIGHEST` | $15$ |
| `NORMAL_PRIORITY_CLASS` | `NORMAL` | $8$ |
| `IDLE_PRIORITY_CLASS` | `IDLE` | $1$ |

- **Dynamic Priority Boosting:** When a variable-priority thread finishes a wait operation (e.g., disk I/O, keyboard input), Windows boosts its priority. Keyboard/mouse events yield large boosts; disk I/O yields moderate boosts.
- **Foreground Window Boosting:** The active window process currently in focus receives a $3\times$ time-quantum boost to deliver smooth user interaction.

---

### 8.3 Linux Scheduling ($O(1)$ Scheduler)
The Linux $O(1)$ scheduler (used in Linux kernel 2.6) guarantees constant-time scheduling operations regardless of the total number of tasks in the system.

#### Priority Ranges
- **Real-Time Range ($0 - 99$):** Configured via POSIX real-time specifications.
- **Time-Sharing / Nice Range ($100 - 140$):** Controlled by user **nice values** ranging from $-20$ (highest priority $\rightarrow 100$) to $+19$ (lowest priority $\rightarrow 140$).

```
Numeric Priority 0 ------------------- 99 100 ------------------- 140
Priority Tier    [ Real-Time Tasks      ] [ Other Tasks (Nice Values) ]
Time Quantum     [ 200 ms               ] [ 10 ms                     ]
```

#### Dual Priority Array Mechanism
Each CPU has its own `runqueue` containing two priority arrays:
1. **Active Array:** Holds tasks that still have time remaining in their current time slice.
2. **Expired Array:** Holds tasks that have exhausted their time slice.

Tasks are indexed directly by priority via bit maps for instant lookup. When a task in the Active Array expires, it is assigned a new time quantum and placed in the Expired Array.

> **Array Swap Optimization:** When the Active Array becomes empty, the scheduler simply **swaps the pointers** of the Active and Expired arrays. This instantly makes all expired tasks active again in $O(1)$ time without re-sorting.

```
Active Array Pointer ---->  [ Task Priority Lists (0..140) ]
Expired Array Pointer --->  [ Task Priority Lists (0..140) ]
                            
                            ( Pointer Swap when Active is empty )
```

---

### 8.4 Java Thread Scheduling
The Java Virtual Machine (JVM) relies on a **preemptive, priority-based scheduling algorithm**.
- If multiple runnable threads share the same priority, the JVM executes them in a FIFO queue.
- **Execution Triggers:** The JVM schedules a thread when:
  1. The currently running thread exits the `Runnable` state (blocks, sleeps, or dies).
  2. A higher-priority thread enters the `Runnable` state.

#### Controlling Java Thread Execution
- **Thread Yielding:** Because JVM implementations do not guarantee time-slicing across all platforms, long CPU-bound loops should explicitly yield control to equal-priority threads:
```java
while (running) {
    // Perform intensive CPU calculations
    Thread.yield(); // Yield control to threads of equal priority
}
```
- **Priority Range:** Integer values ranging from `Thread.MIN_PRIORITY` ($1$) to `Thread.MAX_PRIORITY` ($10$), with `Thread.NORM_PRIORITY` ($5$) as default.
```java
Thread myThread = new Thread(task);
myThread.setPriority(Thread.NORM_PRIORITY + 2); // Priority set to 7
```

---

## 9. Algorithm Evaluation Methodologies

### 9.1 Deterministic Modeling
A type of analytic evaluation that takes a predetermined static workload and calculates the exact performance metrics of each algorithm for that specific workload.
- *Advantage:* Simple, fast, produces exact numeric comparisons.
- *Disadvantage:* Valid only for the specific input workload analyzed.

---

### 9.2 Queueing Models & Little's Law
Treats the computer system as a network of servers with queues of waiting processes. If arrival rates and service rates are known, performance metrics can be computed mathematically.

#### Little's Law Definition
In any steady-state queueing system, the average number of processes in the queue ($n$) equals the average arrival rate ($\lambda$) multiplied by the average waiting time in the queue ($W$):

$$n = \lambda \times W$$

Where:
- $n = \text{Average queue length}$
- $\lambda = \text{Average process arrival rate (processes/sec)}$
- $W = \text{Average waiting time in queue (sec)}$

##### Application Example
If processes arrive in a ready queue at an average rate of $\lambda = 7 \text{ processes/sec}$, and the ready queue holds an average of $n = 14 \text{ processes}$:

$$14 = 7 \times W \implies W = \frac{14}{7} = 2 \text{ seconds}$$

---

### 9.3 Simulations & Trace Tapes
Queueing models rely on simplifying mathematical assumptions. Simulations provide higher accuracy by building a software model of the system:
- **Synthetic Workloads:** Generated using random-number distributions (exponential, uniform).
- **Trace Tapes:** Monitored recordings of actual events on real operating systems (recording exact sequence of CPU and I/O burst durations). Trace tapes yield highly realistic performance predictions.

```
Actual Execution ---> [ Trace Tape ] ---> [ Simulation Engine (FCFS, SJF, RR) ]
                                                          |
                                                          v
                                               Performance Statistics
```

---

### 9.4 Direct Implementation
The most accurate evaluation approach: construct the scheduling algorithm inside the actual operating system kernel and test it in production environments.
- *Trade-off:* Extremely costly, high risk of system instability, and performance varies widely depending on user workloads.

---

## 10. Comprehensive Practice Problems & Solutions

### Problem 1: Exponential Averaging Prediction
**Question:** Given initial prediction $\tau_0 = 10 \text{ ms}$, weight factor $\alpha = 0.5$, and actual CPU burst durations $t_0 = 6 \text{ ms}$, $t_1 = 4 \text{ ms}$, $t_2 = 8 \text{ ms}$, calculate predicted burst times $\tau_1, \tau_2, \tau_3$.

**Solution:**
Using the formula $\tau_{n+1} = \alpha t_n + (1 - \alpha)\tau_n$:
1. $\tau_1 = (0.5 \times t_0) + (0.5 \times \tau_0) = (0.5 \times 6) + (0.5 \times 10) = 3 + 5 = 8 \text{ ms}$
2. $\tau_2 = (0.5 \times t_1) + (0.5 \times \tau_1) = (0.5 \times 4) + (0.5 \times 8) = 2 + 4 = 6 \text{ ms}$
3. $\tau_3 = (0.5 \times t_2) + (0.5 \times \tau_2) = (0.5 \times 8) + (0.5 \times 6) = 4 + 3 = 7 \text{ ms}$

---

### Problem 2: Comparative Algorithm Analysis
Consider the following process dataset:

| Process | Arrival Time | Burst Time | Priority (1 = Highest) |
| :---: | :---: | :---: | :---: |
| $P_1$ | $0$ | $10$ | $3$ |
| $P_2$ | $0$ | $1$ | $1$ |
| $P_3$ | $0$ | $2$ | $4$ |
| $P_4$ | $0$ | $1$ | $5$ |
| $P_5$ | $0$ | $5$ | $2$ |

#### Part A: Non-Preemptive Priority Scheduling
Execution Order by Priority ($P_2, P_5, P_1, P_3, P_4$):
- $P_2$: $[0, 1]$
- $P_5$: $[1, 6]$
- $P_1$: $[6, 16]$
- $P_3$: $[16, 18]$
- $P_4$: $[18, 19]$

Waiting Times:
- $W(P_2) = 0$
- $W(P_5) = 1$
- $W(P_1) = 6$
- $W(P_3) = 16$
- $W(P_4) = 18$

$$\text{Average Waiting Time} = \frac{0 + 1 + 6 + 16 + 18}{5} = \frac{41}{5} = 8.2 \text{ ms}$$

#### Part B: Round-Robin ($q = 2\text{ ms}$)
Ready Queue Order: $P_1, P_2, P_3, P_4, P_5$

Execution Timeline:
- $P_1$: $[0, 2]$ (rem: $8$)
- $P_2$: $[2, 3]$ (finishes)
- $P_3$: $[3, 5]$ (finishes)
- $P_4$: $[5, 6]$ (finishes)
- $P_5$: $[6, 8]$ (rem: $3$)
- $P_1$: $[8, 10]$ (rem: $6$)
- $P_5$: $[10, 12]$ (rem: $1$)
- $P_1$: $[12, 14]$ (rem: $4$)
- $P_5$: $[14, 15]$ (finishes)
- $P_1$: $[15, 19]$ (finishes)

Completion Times:
- $C(P_2) = 3 \implies W(P_2) = 3 - 1 = 2 \text{ ms}$
- $C(P_3) = 5 \implies W(P_3) = 5 - 2 = 3 \text{ ms}$
- $C(P_4) = 6 \implies W(P_4) = 6 - 1 = 5 \text{ ms}$
- $C(P_5) = 15 \implies W(P_5) = 15 - 5 = 10 \text{ ms}$
- $C(P_1) = 19 \implies W(P_1) = 19 - 10 = 9 \text{ ms}$

$$\text{Average Waiting Time} = \frac{9 + 2 + 3 + 5 + 10}{5} = \frac{29}{5} = 5.8 \text{ ms}$$

---

### Problem 3: Little's Law Application
**Question:** An operating system monitoring tool reports that the average process wait time in the ready queue is $W = 0.05 \text{ seconds}$. The system throughput is $\lambda = 120 \text{ processes/second}$. Calculate the average number of processes sitting in the ready queue ($n$).

**Solution:**
Applying Little's Law:

$$n = \lambda \times W = 120 \text{ processes/sec} \times 0.05 \text{ sec} = 6 \text{ processes}$$

---

## 11. Core Terminology Reference Summary

- **Convoy Effect:** Severe bottleneck in FCFS where short processes wait for a long CPU-bound process to release the CPU.
- **Starvation:** Indefinite blocking of a process due to continuous arrival of higher-priority processes.
- **Aging:** Progressive escalation of waiting process priority to prevent starvation.
- **Dispatch Latency:** Total CPU overhead time to suspend one process and start another running.
- **NUMA Affinity:** Memory-aware CPU scheduling that schedules tasks near their assigned physical RAM sockets.
- **Active / Expired Arrays:** Dual array mechanism used in the Linux $O(1)$ scheduler to provide constant-time execution selection.