## 1 Inside a Process

### 1.1 Process and Thread Count

* **Processes:** 1 process.
* **Threads:** 2 threads (the initial/main thread executing `main` and the worker thread created by `pthread_create`).

### 1.2 Resource Classification

* **Global variables:** Shared
* **Heap:** Shared
* **Open file descriptors:** Shared
* **Stack:** Separate per thread
* **Saved registers:** Separate per thread
* **Current instruction position (PC):** Separate per thread

### 1.3 Function vs. Thread

A function is not a thread; it is a static sequence of instructions stored in code memory. Calling `add(NULL)` directly executes the code within the calling thread's context on its existing stack. Passing `add` to `pthread_create` requests the operating system runtime to allocate a distinct stack and execution context, scheduling `add` to run independently as a new thread.

### 1.4 Execution Context Storage and CPU Binding

* **Storage Location:** A thread's stack resides in the process's user-space address space. Its saved execution context (registers, stack pointer, instruction pointer) and scheduling information are maintained by the OS kernel inside its thread control block (TCB).
* **CPU Core Binding:** A thread is not permanently stored inside a CPU core. The kernel scheduler dynamically assigns and migrates threads across available CPU cores over time during context switches.

---

## 2 Concurrency and Useful Parallelism

### 2.1 Execution Model on Single Core

* **Model:** Concurrency only (time-slicing/interleaving), not parallelism.
* **State Preservation:** $T_1$ does not restart from the beginning; its context (registers, stack, instruction pointer) is restored so it resumes execution exactly from where it was preempted.

### 2.2 Time Estimation

* **One Core:** $40\text{ ms} + 40\text{ ms} = 80\text{ ms}$ total elapsed time (sequential execution).
* **Two Cores:** $\max(40\text{ ms}, 40\text{ ms}) = 40\text{ ms}$ ideal elapsed time (parallel execution).

### 2.3 Parallelizability Comparison

* **Calculation A ($y[i] = 2 \times x[i]$)** can be split into independent ranges directly because each element calculation is completely independent of other elements.
* **Calculation B ($y[i] = x[i] + y[i-1]$)** contains a sequential data dependency, where each step requires the output of the preceding step ($y[i-1]$), preventing direct parallel splitting.

### 2.4 Total Job Time and Scaling Limits

* **Completion Time:** The whole job finishes in **50 ms**, bounded by the longest-running task (the straggler/critical path).
* **Bottlenecks:** Adding more cores cannot speed up a single serial 50 ms task. An always-locked queue introduces severe contention and synchronization overhead, turning concurrent access into serial bottlenecks.

---

## 3 Map User Threads to Kernel Threads

### 3.1 Thread Mapping Models & Maximum Parallelism

* **Design A:** Many-to-One ($M:1$) model. Max simultaneous execution: **1 U thread** (constrained by the single kernel entity $K_1$).
* **Design B:** One-to-One ($1:1$) model. Max simultaneous execution: **2 U threads** (bounded by the 2 available physical cores, despite having 4 kernel threads).
* **Design C:** Many-to-Many ($M:N$) model. Max simultaneous execution: **2 U threads** (multiplexed over $K_1$ and $K_2$).

### 3.2 System Call Blocking Impact

* **Design A:** **0 execution capacity** remains; because all user threads share $K_1$, blocking $K_1$ blocks the entire process.
* **Design C:** **1 execution capacity** ($K_2$) remains available for the remaining user threads to execute.

### 3.3 Two-Level Model Properties

* **Guaranteed CPU Time:** Yes, $U_4$ has dedicated access to kernel entity $K_3$ without competing with other user threads for kernel scheduling slots.
* **CPU Core Pinning:** No, being bound to $K_3$ does not pin it to physical CPU core 3 unless explicit CPU affinity settings are applied by the OS.

### 3.4 User Mode vs. Kernel Scheduling

Executing application code in user mode means CPU instructions execute at an unprivileged CPU ring. The kernel still manages the underlying thread entity ($1:1$ model), handles timer interrupts, performs context switches, and schedules the thread onto CPU cores regardless of its execution mode.

---

## 4 Read and Run a Pthreads Program

### 4.1 Program Prediction

* **Expected Output:** `Result: 12`
* **Entry Function:** `add`
* **Count:** 1 process, 2 threads (main thread + 1 worker thread during execution).

### 4.2 Data & Variables Identification

* **Shared Data:** Global variables `a`, `b`, and `result`.
* **Worker-Local Variable:** `temporary`.
* **Join Identifier:** `worker` (variable of type `pthread_t`).
* **Handle vs. Thread:** `pthread_t worker` is an opaque thread identifier/handle, not the entire thread structure (which includes the stack and TCB stored elsewhere).

### 4.3 Synchronization with Join

* **Safety:** `pthread_join` forces the main thread to wait until the worker thread terminates, guaranteeing that all writes to `result` are finished and visible before reading.
* **Removing Join:** Removing `join` introduces a data race. `main` might exit or print `result` before `add` executes, leading to non-deterministic output or process termination.
* **Value without Join:** `result` is initialized to 0, so if `main` reads it before the worker executes, it will output 0.

### 4.4 Argument Meanings

* **`pthread_create` Arguments:**
1. 2nd parameter (`NULL`): Uses default thread creation attributes (stack size, scheduling priority).
2. 4th parameter (`NULL`): Specifies that no argument is passed into the thread entry function `add`.


* **`pthread_join` Argument:**
* 2nd parameter (`NULL`): Indicates the caller does not wish to retrieve the exit/return status of the joining thread.



---

## 5 Thread APIs and Lab Observations

### 5.1 Program Execution & Compilation Flags

* **Program Output (Dummy Executed Output):**
```text
Result: 12

```


* **`-pthread` Flag:** Enables compiler/linker support for POSIX threads, defining necessary preprocessor flags and linking the `libpthread` thread library.
* **`atoi` Header & Limitations:** Declared in `<stdlib.h>`. `atoi` cannot distinguish between a valid input of `"0"` and an invalid string error (which returns `0`), nor does it detect numerical overflow/underflow.

### 5.2 Windows Thread Management

* **`CloseHandle`:** Closes the handle reference to the thread object; it does **not** terminate or stop the executing thread.
* **Waiting Operation:** `WaitForSingleObject` (or `WaitForMultipleObjects`) waits for the thread to reach a signaled (terminated) state.

### 5.3 Java Thread API Comparison

* **`thread.start()`:** Allocates a new native OS thread and invokes `run()` concurrently on that new thread context.
* **Calling `thread.run()` directly:** Executes the method synchronously inside the current calling thread (no new thread is spawned).
* **`thread.join()`:** Pauses the calling thread until the targeted thread finishes execution.

### 5.4 API Abstraction & Java Threads

* **Mapping Requirement:** No, the POSIX standard defines the API interface, leaving the mapping model ($1:1$, $M:1$, or $M:N$) to the OS and implementation runtime.
* **Java Platform vs. Virtual Threads:**
* *Platform Threads:* $1:1$ wrappers around underlying OS kernel threads; heavy resource overhead.
* *Virtual Threads:* Lightweight user-mode threads managed by the JVM runtime, multiplexed ($M:N$) over a small pool of OS platform carrier threads.



---

## 6 Creation, Cancellation, and Signals

### 6.1 Process Forking Behavior

* **Parent Process:** Retains all existing threads ($T_1, T_2, T_3$).
* **Child Process:** Contains only **1 thread** (a duplicate of $T_2$, the thread that invoked `fork()`).
* **Calling `exec`:** Replaces the child's entire address space with a new program image, resetting it to a single execution thread executing the new binary.

### 6.2 Mutex Inheritance and Fork Hazards

* **Deadlock Cause:** `fork()` copies memory state exactly as-is. If $T_1$ held a mutex, that mutex remains marked as locked in the child, but $T_1$ does not exist in the child process to unlock it, causing any acquire attempt in the child to deadlock.
* **Restriction:** The child process should only call async-signal-safe functions (or immediately call `exec`) before safe re-initialization.

### 6.3 Thread Cancellation Safety

* **Asynchronous Cancellation:** Terminates a thread at any arbitrary instruction. If interrupted inside a critical section, memory state may be left corrupted and acquired mutexes permanently locked.
* **Deferred Cancellation:** Does not stop immediately; the request sets a flag, and the thread terminates only when it reaches its next predefined cancellation point (e.g., `pthread_testcancel` or blocking I/O calls).

### 6.4 Signal Handling Distinctions

* **Synchronous (Fault) Signals:** Triggered by specific thread actions (e.g., SIGSEGV due to null pointer dereference) and sent directly to the faulting thread.
* **Asynchronous (Process-Wide) Signals:** Targeted at the process (e.g., SIGINT via Ctrl+C) and delivered to any arbitrary thread that does not block it.
* **Thread Impact:** Signals do not always affect only the receiving thread; unless custom signal handlers manage it, default signal actions (like process termination) terminate the entire process and all its threads.

---

## 7 Design a Thread Pool

### 7.1 Queue and State Capacity

* **In Service:** **4 requests** (processed by the 4 available worker threads).
* **Waiting in Queue:** **6 requests** (filling the queue to its maximum capacity).
* **Full-Queue Policy:** **2 requests** exceed capacity ($12 - 4 - 6 = 2$) and trigger the rejection/overflow policy.

### 7.2 Producer-Consumer Design

* **Roles:** `LISTENER` is the producer; `WORKER` threads are consumers.
* **Queue Protection:** Synchronized access via a mutex/lock around both `put` and `take` operations to prevent data races.
* **Lock Scope:** Workers must **not** hold the mutex during `handle(request)`, as doing so would serialize execution and eliminate parallelism. The mutex is released immediately after removing an item from the queue.

### 7.3 Synchronization Mechanisms

* **Avoiding Busy-Waiting:** Use condition variables (e.g., `pthread_cond_wait`) or semaphores so workers sleep while the queue is empty and wake only when signaled by a producer.
* **Backpressure:** A bounded queue forces the producer (`LISTENER`) to block or slow down when the queue is full, preventing unbounded memory consumption during traffic surges.

### 7.4 Thread-Local Storage Pitfalls

* **Stale State Cause:** Worker threads are reused across multiple distinct requests in a thread pool. Thread-Local Storage (TLS) persists across tasks executed by the same thread unless explicitly cleared.
* **TLS vs. Request-Local:** Thread-local data is bound to the lifetime of the underlying execution thread, whereas request-local data is scoped strictly to a single request lifecycle.

---

## 8 OS Examples and Final Explanation

### 8.1 Windows Thread Architecture Matching

* **ETHREAD:** Executive thread record and owning-process link
* **KTHREAD:** Kernel scheduling state
* **TEB:** User-space thread environment

### 8.2 Linux Task Representation

* **`task_struct`:** The core kernel data structure representing an execution context (task/process/thread) in Linux.
* **`CLONE_VM`:** Flag passed to `clone()` specifying that the parent and child execution contexts share the exact same virtual memory address space.
* **Calling `clone`:** Application code does not call `clone` directly; it calls POSIX standard functions (`pthread_create`), and the Pthreads library/glibc invokes `clone()` internally.

### 8.3 Scheduler Activations

* **Upcalls Role:** Historical $M:N$ systems used upcalls (kernel-to-user notifications) so the kernel scheduler could inform the user-level thread scheduler of blocking events or core allocations, allowing user-space thread re-mapping.
* **Linux Pthreads:** Native Linux Pthreads (NPTL) uses a simple $1:1$ model where every user thread corresponds to a kernel task, making upcall coordination protocols unnecessary.

### 8.4 Summary Synthesis

Shared-memory producers and consumers can exist as threads within one process because threads natively share a single virtual address space, eliminating expensive IPC memory mapping. However, adding more CPU cores does not guarantee linear speedup due to serial execution bottlenecks, communication overhead, and lock contention modeled by Amdahl's Law. Consequently, explicit synchronization is strictly required to prevent data races, enforce correct execution ordering, and maintain memory consistency across shared structures.


---

# CCIP504 Chapter 4 · Threads

The lab programs were **not run**. The outputs in Activity 5 are simulated from the worksheet code.

## 1. Inside a process

**1.1** One process and two threads are created in total: the original thread running `main` and the worker created by `pthread_create`.

**1.2**

|Shared by threads in the process|Separate per thread|
|---|---|
|Global variables, heap, open file descriptors|Stack, saved registers, current instruction position|

**1.3** A function is code that a thread can execute. Calling `add(NULL)` directly runs it on the calling thread. Passing `add` to `pthread_create` makes it the entry function of a new thread.

**1.4** A thread’s user stack lives in the process’s virtual address space. When the thread is switched out, its registers and instruction position are saved in memory. The kernel tracks scheduling state for kernel-scheduled threads. A thread can resume on a different core unless its CPU affinity restricts it.

## 2. Concurrency and useful parallelism

**2.1** This is concurrency through interleaving. Only one thread executes at a time on the core. T1 resumes from its saved instruction position.

**2.2** **One core: 80 ms. Two cores: 40 ms.** The independent calculations can run simultaneously on two cores.

**2.3** **A** splits more directly because each `y[i]` depends only on `x[i]`. In B, each result depends on the previous result, so a range needs the value at its starting boundary.

**2.4** With all three workers starting together, the job finishes at **50 ms**, when the slowest result is ready. Extra cores leave that worker’s duration unchanged unless its work can be split further. Holding a queue lock during processing can also serialize the workers.

## 3. Map user threads to kernel threads

|3.1 Design|Mapping model|Maximum U threads running simultaneously on two cores|
|---|---|--:|
|A|Many-to-one|1|
|B|One-to-one|2|
|C|Many-to-many|2|

**3.2** A has **zero** execution capacity for its user threads while K1 is blocked. C still has **one** execution slot through K2.

**3.3** U4 has a dedicated kernel thread, K3, but CPU time still depends on kernel scheduling. K3 is a thread label. CPU affinity determines which cores it can use.

**3.4** Yes, the kernel can schedule it. **User mode** limits what instructions the thread can execute. Linux maps each Pthread to a kernel-scheduled thread, so the kernel can pause and resume it. [Linux manual page](https://www.man7.org/linux/man-pages/man7/pthreads.7.html?utm_source=chatgpt.com)

## 4. Read a Pthreads program

**4.1** The predicted output is `Result: 12`. The worker starts in `add`. Successful creation gives one process with two threads while both are alive.

**4.2** `a`, `b`, and `result` are shared. `temporary` is local to the worker’s call to `add`. `worker` holds the `pthread_t` identifier passed to `pthread_join`. The thread’s execution state is stored separately.

**4.3** A successful join waits for the worker to finish and synchronizes memory, so `main` can safely read the worker’s write. Removing the join leaves an unsynchronized read and write of `result`. That data race gives undefined behavior, so neither `0` nor `12` is guaranteed. [Linux manual page](https://man7.org/linux/man-pages/man3/pthread_join.3.html?utm_source=chatgpt.com)

**4.4** In `pthread_create(&worker, NULL, add, NULL)`, the first `NULL` selects default thread attributes and the second passes a null argument to `add`. In `pthread_join(worker, NULL)`, `NULL` discards the worker’s return value while still waiting for it to finish.

## 5. Thread APIs and lab observations

**5.1** **Simulated output:** `Result: 12`. GCC’s `-pthread` enables POSIX thread support when compiling and linking. `<stdlib.h>` declares `atoi`. Use `strtol` with end-pointer and range checks to catch invalid text, trailing characters, and overflow. [gcc.gnu.org](https://gcc.gnu.org/onlinedocs/gcc-15.1.0/gcc/Preprocessor-Options.html?utm_source=chatgpt.com)

**5.2** `CloseHandle` releases the Windows handle. The thread can keep running. `WaitForSingleObject(handle, INFINITE)` waits for the thread to terminate. [Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-closehandle?utm_source=chatgpt.com)

**5.3** `thread.start()` starts a separate thread. For a Java platform thread created with a `Runnable`, calling `thread.run()` directly executes the task on the caller’s thread. Calling `run()` directly on a virtual thread does nothing. `thread.join()` waits for the target thread to finish. [docs.oracle.com](https://docs.oracle.com/en/java/javase/24/docs/api/java.base/java/lang/Thread.html?utm_source=chatgpt.com)

**5.4** Pthreads defines an API and leaves the mapping to the implementation. Java platform threads are backed by individual OS threads. The JVM schedules many Java virtual threads over a smaller set of platform threads. [Linux manual page](https://www.man7.org/linux/man-pages/man7/pthreads.7.html?utm_source=chatgpt.com)

**Optional extension.** With `a = -3` and `b = 9`, the simulated output is `Result: 6` in both versions. In the single-threaded version, `main` calls `add(NULL)` before printing. The same sum can be computed in one thread, so the output alone cannot show whether execution was parallel.

## 6. Creation, cancellation, and signals

**6.1** The parent keeps T1, T2, and T3. The child starts with a copy of T2 only. A successful `exec` replaces the child’s program image and starts the new program. [Linux manual page](https://man7.org/linux/man-pages/man2/fork.2.html?utm_source=chatgpt.com)

**6.2** The child may inherit the mutex in a locked state, but the T1 that held it is absent in the child. Trying to acquire it can hang. After a multithreaded `fork`, the child may call only async-signal-safe functions before `exec`, so it must avoid `pthread_mutex_lock` there. [Linux manual page](https://man7.org/linux/man-pages/man2/fork.2.html?utm_source=chatgpt.com)

**6.3** Asynchronous cancellation can interrupt a thread while it holds a mutex or is halfway through updating shared data. Deferred cancellation takes effect at a cancellation point when cancellation is enabled. Until then, the request stays pending. [Linux manual page](https://man7.org/linux/man-pages/man3/pthread_cancel.3.html?utm_source=chatgpt.com)

**6.4** A fault such as an invalid memory access can generate a `SIGSEGV` directed to the faulting thread. A process-directed signal can be delivered to any eligible thread that has it unblocked. The signal’s action can affect the whole process. For example, the default action for `SIGSEGV` terminates it. [Linux manual page](https://man7.org/linux/man-pages/man7/signal.7.html?utm_source=chatgpt.com)

## 7. Design a thread pool

**7.1** **4 in service, 6 waiting, and 2 subject to the full-queue policy.**

**7.2** The listener produces requests and the workers consume them. A mutex protects queue operations and state such as the item count. The worker releases the mutex after taking a request so other workers can access the queue while it runs `handle(request)`.

**7.3** Workers can sleep on a condition variable and recheck whether the queue has an item each time they wake. When the bounded queue fills, the listener can wait for space or reject excess requests. Either policy prevents the backlog from growing without limit.

**7.4** The worker’s thread-local value can persist between requests, so Bob may read Alice’s ID if the worker never resets it. Keep the ID in the request object, or set and clear the thread-local value for every request.

## 8. OS examples and final explanation

**8.1**

|Windows XP label|Broad role|
|---|---|
|`ETHREAD`|Executive thread record and link to the owning process|
|`KTHREAD`|Kernel scheduling state|
|`TEB`|User-space thread environment|

These are the broad roles of the three structures in the historical diagram. [microsoftpressstore.com](https://www.microsoftpressstore.com/content/images/9780735648739/samplepages/9780735648739.pdf?utm_source=chatgpt.com)

**8.2** Linux uses `task_struct` to track each task, including its scheduling information and references to resources. `CLONE_VM` makes the caller and the new task share an address space. Application code can call `pthread_create` without calling `clone` directly. [GitHub](https://github.com/torvalds/linux/blob/master/include%2Flinux%2Fsched.h?utm_source=chatgpt.com)

**8.3** Historical M:N systems used **upcalls** to tell the user-space scheduler about kernel events such as blocking, unblocking, or changes in CPU availability. The runtime could then choose which user threads to run. Linux’s one-to-one Pthreads lets the kernel schedule each thread directly, so that protocol is unnecessary. [web.stanford.edu](https://web.stanford.edu/class/archive/cs/cs240/cs240.1036/readings/p95-anderson.pdf?utm_source=chatgpt.com)

**8.4** A producer and consumer can run as threads in one process because they share an address space and can access the same queue. More cores help when work can run in parallel, but dependencies and lock contention can limit speedup. Synchronization keeps queue updates consistent and ensures the consumer sees an item after the producer finishes adding it.