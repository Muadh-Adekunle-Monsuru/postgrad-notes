
---

### Section 1: OS Concepts, Architecture & CPU Topology (Worksheets 1 & 2)

1. **Kernel vs. Distribution Identification**
A user runs `uname -r` and gets `6.8.0-40-generic`, then runs `cat /etc/os-release` and gets `PRETTY_NAME="Debian GNU/Linux 12"`.
* (a) Which output identifies the Linux kernel, and which identifies the distribution?
* (b) Explain the functional difference between the kernel and a Linux distribution using these outputs.


2. **CPU Topology Calculation**
* (a) Calculate the total number of logical CPUs reported by `lscpu`. Show your formula.
* (b) Why does a logical CPU not provide the exact same performance as a dedicated physical core?


3. **Virtual Machine Hardware Visibility**
You run `lscpu` inside a cloud virtual machine and observe 1 socket, 4 cores, and 1 thread per core. Does this output prove the actual physical topology of the underlying host machine? Explain why or why not.
4. **Interrupt Handling and CPU Efficiency**
Compare a system using hardware interrupts for I/O completion notification against a system using a tight busy-wait polling loop. What happens to CPU utilization and availability for other runnable tasks in each scenario?

---

### Section 2: Memory, Storage & Caching (Worksheets 1, 2 & 5)

5. **RAM vs. Filesystem Capacity**
Running `df -h .` displays `400G Available`, while `free -h` reports `8Gi Available`.
* (a) Explain why having 400 GB of available filesystem space does not mean the system has 400 GB of RAM.
* (b) Which specific command inspects memory pressure, and which inspects disk space?


6. **Page Cache Mechanics**
Why does the Linux kernel use unallocated RAM for page caching even if running applications might request more memory in the near future? What action does the kernel take when an application suddenly requires that cached RAM?
7. **LRU Cache Tracing (Paper Model)**
Consider a fully associative cache holding **3 blocks**, initially empty, using a Least Recently Used (LRU) replacement policy.
Trace the following memory accesses step-by-step: **A, B, C, A, D, B, A**.
For each step, record whether it is a **Hit (H)** or **Miss (M)**, show the cache contents (from LRU to MRU), and name any evicted block. Calculate the overall hit rate.
8. **AMAT Calculation**
A system has a cache hit time of 2 ns and a miss penalty of 80 ns.
* (a) Calculate the Average Memory Access Time (AMAT) for a miss rate of 5% ($0.05$).
* (b) If the cache miss rate drops to 2%, what is the new AMAT?
* (c) If AMAT is cut in half, does the overall execution time of every program decrease by exactly 50%? Explain.



---

### Section 3: Process States, Context Switching & Protection (Worksheets 1, 3 & 5)

9. **Linux File Protection and Octal Permissions**
You run `chmod 000 secret.txt` and then attempt `cat secret.txt`.
* (a) What specific error message does the operating system return?
* (b) Does setting permissions to `000` delete the file contents or file metadata? How can you verify this?
* (c) Explain the operating system's role in file protection based on this behavior.


10. **Five-State Process Transition Model**
Trace the state transitions of a process through the following events (using *New, Ready, Running, Waiting, Terminated*):
* Event 1: The OS admits the process into the runnable pool.
* Event 2: The CPU scheduler dispatches the process.
* Event 3: The process issues a read request for a file not present in the page cache.
* Event 4: The disk controller completes the DMA transfer and issues an interrupt.
* Event 5: The process's allocated time quantum expires.


11. **Timed Waiting vs. CPU Consumption**
A student runs `sleep 100 &` and checks its status using `ps -o pid,stat,pcpu -p $pid`.
* (a) Why does the process continue to exist even though it is not actively executing code?
* (b) What state (`STAT`) and %CPU usage will `ps` report, and why?


12. **Context Switching Overhead**
A system performs a context switch that takes 5 microseconds ($\mu s$). An application thread runs for a time slice of 995 $\mu s$ before a context switch occurs.
Calculate the context switch overhead as a percentage of the total execution cycle ($1000\ \mu s$).
13. **System Call Tracing with `strace**`
When running `strace -e trace=openat,read,write,close cat message.txt`, the trace shows system calls for `/lib/x86_64-linux-gnu/libc.so.6` before opening `message.txt`.
* (a) Is `cat` itself a system call? Define the relationship between a command, executable binary, and kernel services.
* (b) Why are library files accessed in the trace prior to reading the target file?



---

### Section 4: Process Creation, Execution & IPC (Worksheet 3)

14. **`fork()` Execution & Variable Memory Isolation**
Analyze the following C snippet:
```c
int val = 10;
pid_t pid = fork();
if (pid == 0) {
    val += 5;
    printf("Child: val = %d\n", val);
} else if (pid > 0) {
    wait(NULL);
    printf("Parent: val = %d\n", val);
}

```


* (a) Predict the exact output lines printed by the child and the parent.
* (b) Why does the modification of `val` in the child process not affect the value of `val` in the parent process?


15. **Process Replacement (`exec`) vs. Creation (`fork`)**
* (a) How does calling `execlp()` differ from calling `fork()` in terms of process ID (PID) and process address space?
* (b) If `execlp()` executes successfully, will any code located directly below the `execlp()` call in the source file be executed? Explain.


16. **Orphan and Zombie Process Definitions**
Classify the following two scenarios as creating either a **Zombie** or an **Orphan** process:
* Scenario A: A child process completes execution and exits, but its parent has not yet called `wait()`.
* Scenario B: A parent process terminates unexpectedly while its child process is still actively running.


17. **Ring Buffer / Bounded-Buffer Modulo Arithmetic**
A circular ring buffer has `BUFFER_SIZE = 6`, with `in = 4` and `out = 4` (empty state).
* (a) If 4 items are produced, what are the new values of `in` and `out`?
* (b) How many total slots can actually be used to store data, and why is one slot left empty?
* (c) Write the mathematical condition used to detect if the buffer is full.


18. **IPC Mechanism Selection**
Choose the most appropriate Interprocess Communication (IPC) mechanism (**Shared Memory, Message Passing, Sockets, or RPC**) for each scenario and justify your answer:
* Scenario 1: High-frequency transfer of massive 4K video frames between two local processes on the same system.
* Scenario 2: A client application requesting a database lookup from a remote machine across a network.


19. **UNIX Pipe Semantics & Descriptor Management**
A parent process creates an anonymous pipe using `pipe(fd)` (where `fd[0]` is read-end and `fd[1]` is write-end) and then calls `fork()`.
* (a) Which file descriptor should the parent close if it intends only to send data to the child? Which end should the child close?
* (b) What happens if the child attempts to read from the pipe after all writers have finished, but the child forgot to close its own duplicate write-end reference `fd[1]`?



---

### Section 5: Threads, Concurrency & Multicore (Worksheets 3 & 4)

20. **Process vs. Thread Resource Sharing**
For threads operating within the same process, classify each of the following items as **Shared among all threads** or **Separate per thread**:
* Global variables
* Stack memory
* Open file descriptors
* CPU registers & Program Counter (PC)
* Heap memory


21. **Amdahl’s Law Calculation**
An application consists of 20% sequential (serial) execution code that cannot be parallelized.
* (a) Using Amdahl's Law, calculate the maximum theoretical speedup when running on 4 processing cores.
* (b) What is the absolute maximum theoretical speedup achievable even if the number of cores approaches infinity ($N \to \infty$)?


22. **Multithreading Models (User-to-Kernel Mapping)**
Compare the **Many-to-One**, **One-to-One**, and **Many-to-Many** multithreading models.
What happens in a **Many-to-One** model if a single user thread executes a blocking system call? Why does the **One-to-One** model avoid this issue?
23. **Pthreads Synchronization and `pthread_join**`
In POSIX threads (`pthreads`), what is the primary purpose of calling `pthread_join(worker, NULL)` in the main thread? What condition occurs if the main thread reads shared output data updated by `worker` without first calling `pthread_join` or using proper synchronization?
24. **Thread Cancellation Types**
Distinguish between **Asynchronous Cancellation** and **Deferred Cancellation**. Why is asynchronous cancellation considered dangerous when threads modify shared data structures or hold mutex locks?

---

### Section 6: CPU Scheduling Algorithms & Metrics (Worksheet 5)

25. **Comparative CPU Scheduling Calculation**
Consider the following set of processes arriving at time $t = 0$:
| Process | Burst Time | Priority (Lower number = Higher priority) |
| --- | --- | --- |
| **P1** | 10 | 3 |
| **P2** | 2 | 1 |
| **P3** | 5 | 2 |


Compute the average waiting time and turnaround time for each of the following non-preemptive policies (break ties using task order P1, P2, P3):
* (a) **First-Come, First-Served (FCFS)** (Order: P1, P2, P3)
* (b) **Shortest Job First (SJF)**
* (c) **Priority Scheduling**



---

### Quick Review Checklist for Midterm Prep

* **Commands to know:** `uname -r`, `cat /etc/os-release`, `lscpu`, `free -h`, `df -h .`, `ps -o pid,ppid,stat,pcpu,comm`, `kill`, `wait`, `chmod`, `mktemp`, `strace`, `time`.
* **System calls to know:** `fork()`, `exec()`, `wait()`, `exit()`, `pipe()`, `openat()`, `read()`, `write()`, `close()`, `pthread_create()`, `pthread_join()`.
* **Core formulas:**
* $\text{Total Logical CPUs} = \text{Sockets} \times \text{Cores/Socket} \times \text{Threads/Core}$
* $\text{AMAT} = \text{Hit Time} + (\text{Miss Rate} \times \text{Miss Penalty})$
* $\text{Speedup} = \frac{1}{S + \frac{1-S}{N}}$
* $\text{Turnaround Time} = \text{Completion Time} - \text{Arrival Time}$
* $\text{Waiting Time} = \text{Turnaround Time} - \text{Burst Time}$



Good luck with your midterm preparation!