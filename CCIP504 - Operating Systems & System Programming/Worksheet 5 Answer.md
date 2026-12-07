## 1 | From processes and threads to scheduling

### Question 1

* **Shared Resources:** Threads within the same process share the virtual address space (code segment, data segment, heap) and operating system resources (open file descriptors, network sockets, signal handlers, environment variables).
* **Execution State (Per-Thread):** Each thread requires its own Thread ID (TID), CPU register set (including Program Counter $\text{PC}$ and Stack Pointer $\text{SP}$), individual execution stack (for local variables and function call frames), and scheduling properties (priority/policy).
* **CPU Scheduler Selection:** In a 1-to-1 threading model, the kernel CPU scheduler selects individual **kernel-schedulable threads** (Kernel-Schedulable Entities) as the execution targets.

### Question 2

* **Scheduler vs. Dispatcher:**
* **Scheduler:** The algorithm that selects which ready thread should run next on the CPU based on the active scheduling policy.
* **Dispatcher:** The hardware/kernel mechanism that performs the physical execution handoff. It conducts context switches, switches the processor from kernel mode to user mode, and jumps to the target instruction location to resume execution.


* **System Call & Context Switch:** A system call does **not** always trigger a context switch to another task. It causes a *mode switch* (from user mode to kernel mode) to execute kernel services on behalf of the current thread. A context switch to a different thread occurs only if the system call causes the current thread to block (e.g., blocking I/O) or if a higher-priority thread becomes runnable.

### Question 3

* **(a) Running task blocks for I/O:** State change: $\text{Running} \rightarrow \text{Blocked/Waiting}$. Preemption: **No** (voluntary transition).
* **(b) Timer removes a still-runnable task from CPU:** State change: $\text{Running} \rightarrow \text{Ready}$. Preemption: **Yes** (involuntary CPU preempt).
* **(c) I/O completes:** State change: $\text{Blocked/Waiting} \rightarrow \text{Ready}$. Preemption: **No** (state change of the unblocked process, though it may trigger preemption of the currently running task).
* **(d) Running task finishes:** State change: $\text{Running} \rightarrow \text{Terminated}$. Preemption: **No** (voluntary exit).
* **(e) Running task voluntarily yields:** State change: $\text{Running} \rightarrow \text{Ready}$. Preemption: **No** (voluntary yield).

### Question 4

* **CPU Burst:** The time interval during which a process continuously executes on the CPU between I/O requests or termination.
* **CPU-Bound:** A process that spends most of its execution time performing active computation, characterized by a few long CPU bursts.
* **I/O-Bound:** A process that spends most of its time waiting for I/O operations, characterized by many short CPU bursts separated by frequent I/O waits.
* **Foreground Task & I/O-Bound:** No. Foreground execution refers to user interaction placement, not CPU resource utilization patterns. While interactive foreground applications are frequently I/O-bound (waiting for user input), a compute-heavy job (e.g., video rendering) running in the foreground remains CPU-bound.

### Question 5

* **Ready-Queue Waiting vs. Blocked Time:**
* **Ready-Queue Waiting:** Time a runnable process spends waiting in the ready queue because the CPU is occupied by another process.
* **Blocked Time:** Time a process spends waiting for an external event or I/O completion, during which it cannot execute on the CPU even if idle.


* **Starvation:** Indefinite delay experienced by a ready process because higher-priority tasks continuously monopolize CPU execution time.
* **Aging:** A scheduling technique that gradually increases the priority of processes waiting in the ready queue over time, guaranteeing they eventually reach a high enough priority to execute.



---

## 2 | Metrics and first-come, first-served

### Question 6

* Timeline: Arrival ($t=2$), Exec 1 ($5 \to 8$), I/O ($8 \to 12$), Ready ($12 \to 14$), Exec 2 ($14 \to 16$).
* **Response Time:** First execution start $-$ Arrival $= 5 - 2 = 3$.
* **Turnaround Time:** Completion time $-$ Arrival $= 16 - 2 = 14$.
* **Total CPU Time:** $(8 - 5) + (16 - 14) = 3 + 2 = 5$.
* **Blocked Time (I/O wait):** $12 - 8 = 4$.
* **Ready Waiting Time:** Waiting before 1st run ($5 - 2 = 3$) $+$ Waiting before 2nd run ($14 - 12 = 2$) $= 5$.
* **Total Verification:** $\text{Turnaround} = \text{CPU Time} + \text{Ready Waiting} + \text{Blocked Time} \implies 14 = 5 + 5 + 4$ (Verified).

### Question 7

**Gantt Chart:**
`| P1 (0 - 24) | P2 (24 - 27) | P3 (27 - 30) |`

| Task | Completion | Turnaround | Waiting | Response |
| --- | --- | --- | --- | --- |
| **P1** | 24 | 24 | 0 | 0 |
| **P2** | 27 | 27 | 24 | 24 |
| **P3** | 30 | 30 | 27 | 27 |

* **Average Waiting Time:** $\frac{0 + 24 + 27}{3} = \frac{51}{3} = 17$ time units.

### Question 8

**Gantt Chart (Order P2, P3, P1):**
`| P2 (0 - 3) | P3 (3 - 6) | P1 (6 - 30) |`

* **Metrics:**
* P2: Waiting $= 0$, Turnaround $= 3$
* P3: Waiting $= 3$, Turnaround $= 6$
* P1: Waiting $= 6$, Turnaround $= 30$


* **Average Waiting Time:** $\frac{0 + 3 + 6}{3} = \frac{9}{3} = 3$ time units.
* **Convoy Effect:** The performance drop in non-preemptive scheduling where short I/O-bound or short CPU processes queue up behind a long CPU-bound process (as in Q7), leading to high average wait times and poor resource utilization.
* **CPU Work Change:** Total CPU work **did not change** ($24 + 3 + 3 = 30$ units in both cases).



---

## 3 | SJF, SRTF and priority scheduling

### Question 9

Sorted by burst duration: P4 (3), P1 (6), P3 (7), P2 (8).

**Gantt Chart:**
`| P4 (0 - 3) | P1 (3 - 9) | P3 (9 - 16) | P2 (16 - 24) |`

* **Waiting Times:** P4 $= 0$, P1 $= 3$, P3 $= 9$, P2 $= 16$.
* **Average Waiting Time:** $\frac{0 + 3 + 9 + 16}{4} = \frac{28}{4} = 7.0$ time units.
* **Validity Assumptions:** Minimum average waiting for non-preemptive SJF holds assuming all tasks arrive simultaneously (or burst times of all available tasks are strictly known in advance), tasks execute to completion without I/O pauses, and context-switch overhead is zero.

### Question 10

* Execution trace:
* $t=0$: P1 starts (burst 8).
* $t=1$: P2 arrives (burst 4). P1 remaining $= 7$. Since $4 < 7$, P2 preempts P1.
* $t=3$: P4 arrives (burst 5). P2 remaining $= 2$. Since $2 < 5$, P2 continues (P4 does not preempt P2).
* $t=5$: P2 finishes. Ready tasks: P4 (rem 5), P1 (rem 7), P3 (rem 9). Shortest is P4.
* $t=10$: P4 finishes. Ready tasks: P1 (rem 7), P3 (rem 9). Shortest is P1.
* $t=17$: P1 finishes. P3 starts.
* $t=26$: P3 finishes.



**Gantt Chart:**
`| P1 (0-1) | P2 (1-5) | P4 (5-10) | P1 (10-17) | P3 (17-26) |`

| Task | Completion | Turnaround | Waiting | Response |
| --- | --- | --- | --- | --- |
| **P1** | 17 | 17 | 9 | 0 |
| **P2** | 5 | 4 | 0 | 0 |
| **P3** | 26 | 24 | 15 | 15 |
| **P4** | 10 | 7 | 2 | 2 |

* **Preemption Explanation:** P2 preempts P1 at $t=1$ because P2's burst ($4$) is shorter than P1's remaining burst ($7$). P4 does not preempt P2 at $t=3$ because P4's burst ($5$) is larger than P2's remaining time ($2$).

### Question 11

Priority ordering (lower number = higher priority): P2 (1), P5 (2), P1 (3), P3 (4), P4 (5).

**Gantt Chart:**
`| P2 (0 - 1) | P5 (1 - 6) | P1 (6 - 16) | P3 (16 - 18) | P4 (18 - 19) |`

* **Waiting Times:** P2 $= 0$, P5 $= 1$, P1 $= 6$, P3 $= 16$, P4 $= 18$.
* **Average Waiting Time:** $\frac{0 + 1 + 6 + 16 + 18}{5} = \frac{41}{5} = 8.2$ time units.
* **Why Shortest Task Doesn't Run First:** Priority scheduling selects tasks strictly based on priority rank (importance/urgency), independent of CPU burst lengths. Here P4 has a burst of 1 but lowest priority (5), so it runs last.



---

## 4 | Round Robin and prediction

### Question 12

Quantum $= 4$. Queue order at $t=0$: P1, P2, P3.

**Gantt Chart:**
`| P1 (0 - 4) | P2 (4 - 7) | P3 (7 - 10) | P1 (10 - 30) |`

| Task | Completion | Waiting | Response |
| --- | --- | --- | --- |
| **P1** | 30 | 6 | 0 |
| **P2** | 7 | 4 | 4 |
| **P3** | 10 | 7 | 7 |

* **Quantum Boundary Context Switches:** No. If no other task is waiting in the ready queue (as from $t=10$ to $30$), the CPU scheduler re-allocates the CPU to the current process without performing a task-to-task context switch.

### Question 13

* **Overhead Percentage Calculation:** $\text{Overhead \%} = \frac{c}{q + c} \times 100\%$
* For $q = 1\text{ ms}$, $c = 0.1\text{ ms}$: $\frac{0.1}{1 + 0.1} \times 100\% = \frac{0.1}{1.1} \times 100\% \approx 9.09\%$
* For $q = 10\text{ ms}$, $c = 0.1\text{ ms}$: $\frac{0.1}{10 + 0.1} \times 100\% = \frac{0.1}{10.1} \times 100\% \approx 0.99\%$


* **Small/Large Quantum Trade-off:** Small quanta improve responsiveness for interactive tasks but increase context-switch overhead, lowering CPU throughput. Large quanta maximize throughput by reducing overhead but increase response time for interactive jobs.
* **Smaller Quantum & Turnaround:** No. A smaller quantum does not guarantee lower average turnaround time; excessive switching overhead can degrade overall system performance and lengthen turnaround.

### Question 14

Formula: $\tau_{n+1} = \alpha t_n + (1 - \alpha) \tau_n$. With equal weights, $\alpha = 0.5$.

* Initial $\tau_0 = 10$.
* After actual burst $t_0 = 6$: $\tau_1 = 0.5(6) + 0.5(10) = 3 + 5 = 8$.
* After actual burst $t_1 = 4$: $\tau_2 = 0.5(4) + 0.5(8) = 2 + 4 = 6$.
* **Updated Estimates:** **8** after first burst, **6** after second burst.
* **$\alpha = 0$ vs $\alpha = 1$:** $\alpha = 0$ keeps predictions fixed at the initial estimate (ignores past performance); $\alpha = 1$ sets the prediction strictly to the most recent actual burst (ignores long-term historical trends).
* **Relation to SJF/SRTF:** SJF/SRTF require knowing future burst lengths; exponential smoothing allows operating systems to *predict* CPU burst lengths dynamically based on past behavior.



---

## 5 | Multilevel queues and feedback

### Question 15

* **MLQ vs. MLFQ:** MLQ assigns processes permanently to specific queues based on fixed attributes. MLFQ allows processes to move between queues based on execution characteristics (e.g., CPU-bound processes are demoted to lower-priority queues).
* **Inside vs. Between Queues:** Inside a queue, algorithms like RR or FCFS schedule tasks of equal priority. Between queues, scheduling policies (such as strict priority preemption or weighted time-slicing) determine which queue gains CPU access.
* **Continuous Higher-Priority Arrivals:** Under strict queue priority, continuous higher-priority arrivals cause total **starvation** of tasks in lower-priority queues.

### Question 16

* Execution path for Task A (30 units):
* **Q0 (RR q=8):** Executes $t=0 \to 8$ (uses 8 units; 22 left). Full quantum consumed $\to$ demoted to Q1.
* **Q1 (RR q=16):** Executes $t=8 \to 24$ (uses 16 units; 6 left). Full quantum consumed $\to$ demoted to Q2.
* **Q2 (FCFS):** Executes $t=24 \to 30$ (uses 6 units; finishes).



| Interval | Queue | CPU used | Work left |
| --- | --- | --- | --- |
| $0 \to 8$ | Q0 | 8 | 22 |
| $8 \to 24$ | Q1 | 16 | 6 |
| $24 \to 30$ | Q2 | 6 | 0 |

* **Completion Time:** 30 time units.
* **Waiting Time:** $30 - 30 = 0$ time units.

### Question 17

* Execution trace with Task B arriving at $t=10$ (burst 2):
* $t=0 \to 8$: Task A runs in Q0 (demoted to Q1 with 22 units left).
* $t=8 \to 10$: Task A starts running in Q1 (uses 2 units of its 16-unit allowance; 20 units work left).
* $t=10$: Task B arrives in Q0. Q0 preempts Task A in Q1.
* $t=10 \to 12$: Task B runs in Q0 (uses 2 units, finishes at $t=12$).
* $t=12 \to 26$: Task A resumes in Q1 with its remaining 14 units of Q1 quantum (completes 16 total units in Q1; 6 units work left; demoted to Q2).
* $t=26 \to 32$: Task A runs in Q2 to completion.



**Gantt Chart:**
`| A (0-8) [Q0] | A (8-10) [Q1] | B (10-12) [Q0] | A (12-26) [Q1] | A (26-32) [Q2] |`

* **Q0/Q1 Interaction:** Newly arrived task B in Q0 immediately preempts active task A in Q1. When Q0 empties, A resumes in Q1 retaining its unused quantum portion.
* **Calculations:**
* Task A Waiting Time: $\text{Completion} - \text{Burst} = 32 - 30 = 2$ units (waited during $t=10 \to 12$).
* Task B Response Time: First execution $-$ Arrival $= 10 - 10 = 0$ units.


* **Starvation Prevention:** No. These rules alone do not prevent starvation; a continuous stream of incoming Q0 tasks will block Q1 and Q2 indefinitely without an aging mechanism.



---

## 6 | Extension: threads and multicore systems

### Question 18

* **PCS vs. SCS:**
* **Process-Contention Scope (PCS):** Scheduling of user-level threads onto available kernel threads (KSEs) managed by a user-space thread library.
* **System-Contention Scope (SCS):** Scheduling of kernel threads onto physical hardware CPU cores managed directly by the OS kernel.


* **Simultaneous Execution:** No. Because only 2 kernel-schedulable threads exist, at most **2 user threads** can execute simultaneously on hardware.
* **Contention Definition:** Contention here refers to CPU hardware execution resource competition, not software data race conditions over shared variables.

### Question 19

* **Linux Pthreads Mapping:** Modern Linux (NPTL) uses a **1-to-1 mapping**, where each POSIX thread maps directly to one kernel task (`task_struct`).
* **`PTHREAD_SCOPE_PROCESS` Issue:** Linux kernel scheduling operates exclusively in system scope (`PTHREAD_SCOPE_SYSTEM`). Setting process scope returns `ENOTSUP` (Error: Not Supported).
* **Error Handling:** Code should check the return value of `pthread_attr_setscope()` and fallback to `PTHREAD_SCOPE_SYSTEM` if `ENOTSUP` is returned.

### Question 20

* **Concepts:**
* **Load Balancing:** Distributes ready tasks evenly across CPU cores to avoid idle hardware capacity.
* **Processor Affinity:** Binds a thread to a specific core to maximize L1/L2/L3 CPU cache reuse.
* **NUMA Locality:** Schedules a thread on the core directly connected to the local memory node holding its data to lower memory access latency.


* **Conflicting Goals:** Migrating a thread from a busy CPU core to an idle core achieves **load balancing**, but destroys **processor affinity** and **NUMA locality**, causing cache invalidations and remote memory access overhead.
* **Core Reservation:** No. Setting CPU affinity restricts where a thread can run; it does not reserve exclusive core access or block other processes from sharing that core.

### Question 21

* **Virtualization Mapping:** A hypervisor time-slices physical CPU cores among virtual CPUs (vCPUs); 4 logical VM CPUs may be multiplexed over fewer physical cores or hyperthreaded execution units.
* **SMT vs. Physical Cores:** SMT (Hyperthreading) logical CPUs share internal hardware units (ALUs, FPUs, cache hierarchies) inside a single core. Two independent physical cores contain complete, separate execution hardware pipelines and offer true parallel compute capacity.



---

## 7 | Extension: evaluate and observe

### Question 22

* **Little's Law Formula:** $N = \lambda \times W$
* Average queue length ($N$) $= 14$
* Arrival rate ($\lambda$) $= 7\text{ jobs/second}$
* Average wait time ($W$) $= \frac{N}{\lambda} = \frac{14}{7} = 2\text{ seconds}$


* **Consistency:** The system boundary must remain strictly identical across metrics. If $N$ counts jobs inside the ready queue, $\lambda$ must count ready queue arrivals and $W$ must measure ready queue wait time exclusively (excluding execution time).

### Question 23

* **Policy Evaluation:** No. Low average wait times can hide high variance and extreme tail latencies, causing acceptable average metrics while individual tasks experience severe starvation.
* **Three Evaluation Metrics:**
1. 99th Percentile (Tail) Latency
2. Variance / Standard Deviation of Wait Time
3. Maximum Bounded Wait Time / Starvation Rate


* **Linux Scheduler:** No. Modern Linux uses the **Completely Fair Scheduler (CFS)** (and EEVDF in recent kernels), which manages scheduling priorities dynamically via red-black trees based on virtual runtime (`vruntime`), rather than a single fixed Round Robin queue.

### Question 24

* **Sample Observation Data (Dummy Results):**

| PID/TID | STAT | PSR | NI | COMM |
| --- | --- | --- | --- | --- |
| 1042 / 1042 | R+ | 2 | 0 | ps |

* **Snapshot Limitation:** A single process snapshot only captures execution on CPU core 2 at that exact sampling instant. It cannot prove permanent residence because the OS kernel regularly migrates threads across cores for load balancing.
* **Taskset Command:** The `taskset` command displays the task's **CPU affinity bitmask** (the set of CPU cores on which the task is allowed to be scheduled), not its active execution state.