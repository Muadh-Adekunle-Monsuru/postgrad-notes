# Theoretical Questions & Answers: CPU Scheduling

## 1. Basic Concepts & Execution Dynamics

### Question 1: What is the fundamental objective of CPU scheduling in a multiprogrammed operating system?

**Answer:**
The primary objective of CPU scheduling is to maximize **CPU utilization** and overall system throughput by ensuring the processor does not sit idle when runnable processes exist. In a multiprogrammed system, when one process must wait for an operation (such as I/O), the operating system takes the CPU away from that process and allocates it to another process waiting in the ready queue.

### Question 2: Describe the CPU-I/O burst cycle of a process.

**Answer:**
Process execution consists of an alternating cycle of **CPU execution** (CPU burst) and **I/O waiting** (I/O burst). Execution begins with a CPU burst (loading registers, executing math or logic operations), followed by an I/O burst (waiting for disk or network data transfer), followed by another CPU burst, and so on. Execution terminates with a final CPU burst that makes a system call to request termination.

### Question 3: How does the empirical distribution of CPU bursts across typical workloads influence system design?

**Answer:**
Empirical measurements show an exponential distribution of CPU burst durations:

* A **very large number of short CPU bursts** (typically $1$ to $8$ milliseconds), characteristic of interactive and I/O-bound tasks.

* A **small number of long CPU bursts** ($30+$ milliseconds), characteristic of CPU-bound compute tasks.

Because most bursts are short, CPU scheduling algorithms are designed to favor short bursts so that interactive applications respond quickly and I/O devices remain saturated.

## 2. Scheduler Decisions & Dispatcher Mechanics

### Question 4: What four process state transitions trigger a CPU scheduling decision?

**Answer:**
CPU scheduling decisions occur under the following four process state transitions:

1. **Running** $\rightarrow$ **Waiting:** Process initiates an I/O request or executes an explicit wait primitive.

2. **Running** $\rightarrow$ **Ready:** A hardware or timer interrupt occurs (e.g., time quantum expiration).

3. **Waiting** $\rightarrow$ **Ready:** I/O operation or event for which the process was waiting completes.

4. **Terminates:** Process completes its execution and exits.

### Question 5: What is the difference between preemptive and non-preemptive CPU scheduling?

**Answer:**

* **Non-Preemptive (Cooperative):** Once a process is allocated the CPU, it retains control until it voluntarily yields the processor by terminating or entering a waiting state (Triggers 1 and 4).

* **Preemptive:** The operating system kernel can forcibly interrupt a currently running process and move it back to the ready queue even if it is still capable of executing on the CPU (Triggers 2 and 3).

### Question 6: What design challenges and race conditions arise when implementing preemptive scheduling?

**Answer:**
Preemptive scheduling introduces three major challenges:

1. **Shared Data Access:** If a process is preempted while modifying a shared kernel or user data structure, another process accessing that data may read inconsistent states.

2. **Kernel Mode Preemption:** Preempting a process executing a system call inside kernel space requires synchronization locks to keep kernel structures consistent.

3. **Interrupt Processing:** Interrupts can occur during critical OS activities. Portions of kernel code must temporarily disable interrupts to maintain system stability.

### Question 7: What are the three primary responsibilities of the dispatcher?

**Answer:**
The dispatcher module gives control of the CPU to the process selected by the short-term CPU scheduler. Its duties are:

1. **Context Switching:** Saving CPU state (registers, program counter, pointers) of the stopped process into its PCB and restoring the saved state of the incoming process.

2. **Switching Execution Mode:** Changing CPU privilege mode from kernel/supervisor mode to user mode.

3. **Program Counter Jump:** Jumping to the appropriate instruction address in the user program to start or resume execution.

### Question 8: Define dispatch latency and explain why minimizing it is critical for system performance.

**Answer:**
**Dispatch latency** is the total time required by the dispatcher to stop one process and start another running. It represents pure system overhead because no useful application work is accomplished during a context switch. Minimizing dispatch latency is critical to keeping CPU efficiency high, especially in time-sharing and real-time systems where context switches occur frequently.

## 3. Scheduling Criteria & Optimization Goals

### Question 9: Define CPU Utilization and Throughput.

**Answer:**

* **CPU Utilization:** The fraction/percentage of time that the CPU is actively executing user or kernel instructions (aim is to maximize this, ideally keeping it between $40\%$ under light load and $90\%+$ under heavy load).

* **Throughput:** The number of processes completed per unit of time, such as $10 \text{ processes/second}$ (aim is to maximize this metric).

### Question 10: Distinguish between Turnaround Time, Waiting Time, and Response Time.

**Answer:**

* **Turnaround Time:** Total elapsed time from process submission to complete termination. It includes time spent waiting in ready queues, executing on the CPU, and completing I/O.

* **Waiting Time:** Cumulative time spent by a process sitting in the ready queue waiting to be allocated the CPU.

* **Response Time:** Time elapsed from request submission until the **first response** is produced. (Particularly vital in time-sharing/interactive environments).

## 4. Single-Processor Scheduling Algorithms

### Question 11: Describe the mechanism of First-Come, First-Served (FCFS) scheduling and state its main operational drawback.

**Answer:**
FCFS allocates the CPU strictly in order of process arrival using a standard FIFO queue. It is non-preemptive. Its primary drawback is that average waiting time is often long and highly variable depending on process arrival order.

### Question 12: What is the Convoy Effect in FCFS scheduling, and how does it degrade system throughput?

**Answer:**
The **Convoy Effect** occurs when a long, CPU-bound process holds the CPU while many short, I/O-bound processes wait behind it in the ready queue. While the short tasks wait, I/O devices sit idle. When the CPU-bound task finally yields to do I/O, the short tasks quickly execute their brief CPU bursts and queue back up at the I/O device, leaving the CPU idle. This results in poor simultaneous utilization of both CPU and I/O resources.

### Question 13: Why is Shortest-Job-First (SJF) scheduling provably optimal for minimizing average waiting time?

**Answer:**
SJF is optimal because scheduling a short process before a long process reduces the waiting time of the short process by much more than it increases the waiting time of the long process. Moving shorter tasks to the front of the execution queue minimizes the aggregate sum of waiting times across all queued tasks.

### Question 14: How does an operating system estimate the length of the next CPU burst when future burst lengths cannot be known in advance?

**Answer:**
The OS uses **Exponential Averaging** on historical performance. It calculates the predicted length of the next burst ($\tau_{n+1}$) using the formula:

$$
\tau_{n+1} = \alpha t_n + (1 - \alpha)\tau_n
$$


where $t_n$ is the actual length of the most recent CPU burst, $\tau_n$ is the previous predicted value, and $\alpha$ ($0 \le \alpha \le 1$) controls the relative weight given to recent versus historical burst data.

### Question 15: In exponential averaging, what is the theoretical significance of setting $\alpha = 0$ versus setting $\alpha = 1$?

**Answer:**

* **If** $\alpha = 0$**:** $\tau_{n+1} = \tau_n$. The most recent actual burst duration $t_n$ is completely ignored; the prediction remains static regardless of ongoing process behavior.

* **If** $\alpha = 1$**:** $\tau_{n+1} = t_n$. Only the most recent burst length counts; all historical performance prior to step $n$ is completely discarded.

### Question 16: Explain how Shortest-Remaining-Time-First (SRTF) operates when a new process arrives while another is currently executing.

**Answer:**
SRTF is the preemptive version of SJF. When a new process arrives in the ready queue, the scheduler compares its required next CPU burst length with the **remaining CPU burst time** of the currently running process. If the new process requires less time to complete its burst than the current process has remaining, the running process is preempted and returned to the ready queue, and the CPU is allocated to the new process.

### Question 17: What is starvation in Priority Scheduling, and why does it occur?

**Answer:**
**Starvation** (or indefinite blocking) occurs when a runnable low-priority process waits indefinitely in the ready queue because a steady stream of higher-priority processes keeps arriving and consuming all available CPU time.

### Question 18: Explain the technique of aging and how it solves the problem of starvation.

**Answer:**
**Aging** solves starvation by gradually increasing the priority of processes that sit in the ready queue for extended durations. As time progresses, a low-priority process eventually achieves a priority high enough to outrank newly arriving processes, guaranteeing it will run and complete.

### Question 19: How does Round-Robin (RR) scheduling maintain fairness among runnable processes?

**Answer:**
Round-Robin treats the ready queue as a circular FIFO queue. It defines a small unit of CPU time called a **Time Quantum** ($q$). The scheduler gives each process the CPU for up to $q$ time units. If the process does not yield before $q$ expires, it is preempted by a timer interrupt and moved to the back of the ready queue, ensuring that all $n$ ready processes periodically receive $\frac{1}{n}$ of the CPU time.

### Question 20: What performance trade-offs occur when selecting a time quantum $q$ that is either too small or too large in Round-Robin scheduling?

**Answer:**

* **If** $q$ **is too small:** Context switching overhead dominates execution. If $q$ approaches context switch time, a major portion of CPU capacity is wasted switching process states rather than executing application code.

* **If** $q$ **is too large:** RR devolves into First-Come, First-Served (FCFS) scheduling, degrading response times for interactive applications.

### Question 21: What operational rule of thumb is recommended when choosing the time quantum $q$ relative to CPU burst lengths?

**Answer:**
The recommended rule of thumb is that **approximately** $80\%$ **of CPU bursts should be shorter than the time quantum** $q$. This allows most interactive tasks to finish their CPU bursts and yield voluntarily before preemption occurs, preserving fast response times while minimizing context-switch overhead.

### Question 22: Contrast Multilevel Queue scheduling with Multilevel Feedback Queue (MLFQ) scheduling.

**Answer:**

* **Multilevel Queue:** Ready processes are permanently assigned to a specific queue (e.g., foreground vs. background) upon creation based on process type. Processes **cannot move** between queues.

* **Multilevel Feedback Queue:** Processes **can move between queues** dynamically based on their past CPU burst behavior.

### Question 23: What set of parameters completely defines a Multilevel Feedback Queue (MLFQ) scheduler?

**Answer:**
An MLFQ scheduler is defined by:

1. The total number of queues.

2. The internal scheduling algorithm used within each queue.

3. The method used to **upgrade** a process to a higher-priority queue.

4. The method used to **demote** a process to a lower-priority queue.

5. The method used to determine which queue a process enters upon initial arrival.

### Question 24: How does an MLFQ automatically penalize CPU-bound processes while favoring interactive processes?

**Answer:**
An MLFQ places new processes in the highest-priority queue with a short time quantum. If a process uses its entire quantum without yielding (typical of CPU-bound tasks), it is demoted to a lower-priority queue with a longer time quantum. Conversely, if a process voluntarily yields before its quantum expires to perform I/O (typical of interactive tasks), it stays in or gets upgraded to high-priority queues.

## 5. Thread & Multiprocessor Scheduling

### Question 25: Explain the difference between Process-Contention Scope (PCS) and System-Contention Scope (SCS).

**Answer:**

* **Process-Contention Scope (PCS):** Scheduling competition takes place **among threads belonging to the same process**. Used in user-level thread libraries (Many-to-One or Many-to-Many models) where the library schedules user threads onto Light-Weight Processes (LWPs).

* **System-Contention Scope (SCS):** Scheduling competition takes place **among all threads in the system**. The kernel schedules kernel threads directly onto physical CPUs (One-to-One thread model).

### Question 26: Differentiate between Asymmetric Multiprocessing (AMP) and Symmetric Multiprocessing (SMP).

**Answer:**

* **Asymmetric Multiprocessing (AMP):** One master processor handles all scheduling decisions, I/O processing, and system data structures, while remaining slave processors execute only user code.

* **Symmetric Multiprocessing (SMP):** Each processor is self-scheduling. Processors access a shared ready queue or private ready queues to pick runnable threads independently.

### Question 27: What is processor affinity, and what is the difference between soft affinity and hard affinity?

**Answer:**
**Processor affinity** is the tendency of an OS to keep a process running on the same processor to preserve warm CPU cache data.

* **Soft Affinity:** The OS tries to keep a process on the same processor, but may migrate it to another CPU if load balancing requires it.

* **Hard Affinity:** The application explicitly uses system calls (e.g., `sched_setaffinity`) to bind execution to a specific processor or core set.

### Question 28: How does Non-Uniform Memory Access (NUMA) affect CPU scheduling efficiency?

**Answer:**
In NUMA systems, CPUs access local memory slots faster than remote memory slots attached to other CPU sockets. A NUMA-aware scheduler works together with memory management to schedule a process on the specific CPU socket that physically hosts the memory pages assigned to that process, avoiding remote bus stalls.

### Question 29: What is a memory stall in modern multicore architectures, and how does hardware multithreading mitigate it?

**Answer:**
A **memory stall** occurs when a processor core pauses execution while waiting hundreds of clock cycles for data to be fetched from main RAM. **Hardware multithreading** (e.g., hyper-threading) equips a core with multiple logical register sets. When one logical thread experiences a memory stall, the core hardware switches execution to another hardware thread instantaneously, keeping execution units active.

## 6. Virtualization & Real OS Examples

### Question 30: Why can hypervisor scheduling disrupt scheduling mechanisms within a Guest Operating System?

**Answer:**
The hypervisor allocates physical CPUs among Virtual Machines (VMs). A Guest OS inside a VM assumes it owns the physical CPU and schedules processes based on virtual timer interrupts. If the hypervisor preempts the guest VM mid-quantum, time inside the guest appears to pause, distorting time-of-day clocks, skewing process burst measurements, and degrading interactive responsiveness within the guest OS.

### Question 31: How does the Linux $O(1)$ scheduler use active and expired arrays to achieve constant-time scheduling complexity?

**Answer:**
Each CPU has a `runqueue` containing two priority arrays (`active` and `expired`), indexed directly by priority level via bit maps:

* The scheduler picks tasks exclusively from the **active array**.

* When a task consumes its quantum, it receives a new quantum and is placed into the **expired array**.

* When the active array becomes completely empty, the scheduler **swaps pointers** between the active and expired arrays in $O(1)$ constant time, immediately making all expired tasks active again.

### Question 32: In the Win32 API, how do priority classes and relative thread priorities combine to determine a thread's final priority level?

**Answer:**
In Windows, every process belongs to a **Priority Class** (e.g., `REALTIME`, `HIGH`, `NORMAL`, `IDLE`), and threads within that process have a **Relative Priority** (e.g., `TIME_CRITICAL`, `HIGHEST`, `ABOVE_NORMAL`, `NORMAL`, `LOWEST`, `IDLE`). The operating system combines the process's priority class integer with the thread's relative priority offset to determine an absolute base priority integer between $0$ and $31$.

## 7. Algorithm Evaluation Methodologies

### Question 33: Define Little's Law and explain what each term in the equation represents.

**Answer:**
**Little's Law** states that in a queueing system in steady state, the average number of items in the queue ($n$) equals the average arrival rate ($\lambda$) multiplied by the average waiting time ($W$):

$$
n = \lambda \times W
$$

* $n$: Average queue length (number of waiting processes).

* $\lambda$: Average arrival rate of new items into the queue (processes per unit time).

* $W$: Average time an item spends waiting in the queue.

### Question 34: What are trace tapes in scheduling simulations, and why do they yield more accurate results than synthetic workload generators?

**Answer:**
A **trace tape** is an empirical recording created by monitoring a real operating system, capturing the exact sequence of process arrival times, CPU burst lengths, and I/O requests. Trace tapes are more accurate than synthetic workloads because synthetic workloads rely on generalized mathematical probabilities that may fail to capture real-world execution patterns and race conditions.