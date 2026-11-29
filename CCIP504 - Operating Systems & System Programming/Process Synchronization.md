# Process Synchronization — Detailed Study Notes

---

## 1. Background & Fundamentals

### 1.1 Process Execution & Data Consistency
* **Concurrent Execution:** Multiple processes or threads can execute simultaneously or be interleaved by the CPU scheduler.
* **Interruption:** A process can be preempted at any point in its execution instruction stream, leaving its task partially completed.
* **Data Inconsistency:** Concurrent access to shared memory/data without coordination can lead to corrupt or unpredictable data states.
* **Cooperating Processes:** Mechanisms must be in place to enforce orderly execution among processes sharing data.

---

### 1.2 Race Condition & The Bounded-Buffer Example
A **race condition** occurs when multiple processes access and manipulate shared data concurrently, and the outcome of the execution depends on the particular order in which accesses take place.

#### Bounded-Buffer Context
To allow a buffer of size $\text{BUFFER\_SIZE}$ to be fully utilized, a shared integer variable `counter` is introduced:
* Initialized to `0`.
* Incremented by the **Producer** upon adding an item.
* Decremented by the **Consumer** upon removing an item.

#### Producer Code Structure
```c
while (true) {
    /* produce an item in next_produced */
    while (counter == BUFFER_SIZE)
        ; /* do nothing / wait */

    buffer[in] = next_produced;
    in = (in + 1) % BUFFER_SIZE;
    counter++;
}
```

#### Consumer Code Structure
```c
while (true) {
    while (counter == 0)
        ; /* do nothing / wait */

    next_consumed = buffer[out];
    out = (out + 1) % BUFFER_SIZE;
    counter--;
    /* consume the item in next_consumed */
}
```

#### The Underlying Low-Level Race Condition
At the assembly/machine code level, `counter++` and `counter--` are not atomic; they expand into multiple machine instructions:

| `counter++` (Producer) | `counter--` (Consumer) |
| :--- | :--- |
| `register1 = counter` | `register2 = counter` |
| `register1 = register1 + 1` | `register2 = register2 - 1` |
| `counter = register1` | `counter = register2` |

#### Interleaving Scenario (Initial `counter = 5`)
1. **$S_0$:** Producer executes `register1 = counter` ($\text{register1} = 5$).
2. **$S_1$:** Producer executes `register1 = register1 + 1` ($\text{register1} = 6$).
3. **$S_2$:** Consumer executes `register2 = counter` ($\text{register2} = 5$).
4. **$S_3$:** Consumer executes `register2 = register2 - 1` ($\text{register2} = 4$).
5. **$S_4$:** Producer executes `counter = register1` ($\text{counter} = 6$).
6. **$S_5$:** Consumer executes `counter = register2` ($\text{counter} = 4$).

> **Result:** `counter` ends up as `4` instead of `5`. An item was added and one was removed, but the counter is wrong because the updates were interleaved.

---

## 2. The Critical-Section Problem

Consider a system of $n$ processes $\{P_0, P_1, \dots, P_{n-1}\}$. Each process has a segment of code called a **Critical Section (CS)** where it modifies shared variables, updates tables, writes files, etc.

### 2.1 General Structure of a Process
```c
do {
    /* ENTRY SECTION */
    // Request permission to enter critical section

    /* CRITICAL SECTION */
    // Access/modify shared data

    /* EXIT SECTION */
    // Signal completion/release access

    /* REMAINDER SECTION */
    // Non-critical background computation

} while (true);
```

---

### 2.2 Requirements for a Valid Solution
Any valid protocol solving the Critical-Section Problem must satisfy **three requirements**:

1. **Mutual Exclusion:** If process $P_i$ is executing in its critical section, no other process can be executing in their critical sections.
2. **Progress:** If no process is executing in its critical section and some processes wish to enter, only those processes *not* executing in their remainder sections can participate in deciding who enters next, and this selection **cannot be postponed indefinitely**.
3. **Bounded Waiting:** There must be a limit/bound on the number of times other processes are allowed to enter their critical sections after a process has made a request to enter, before that request is granted.

#### Assumptions
* Each process executes at a non-zero speed.
* No assumptions are made regarding the relative speeds of the $n$ processes.

---

### 2.3 OS Kernel Handling Options
Operating systems handle critical sections in kernel mode via two paradigms:
* **Preemptive Kernel:** Allows a process running in kernel mode to be preempted by another process. Requires careful synchronization design but is more responsive.
* **Non-preemptive Kernel:** A process in kernel mode runs until it exits kernel mode, blocks, or voluntarily yields the CPU. Essentially free of race conditions within kernel mode.

---

## 3. Algorithmic & Software Solutions

### 3.1 Strict Alternation Algorithm (2-Process Attempt)
An initial basic software attempt for two processes ($P_i$ and $P_j$):

```c
// Code for Process P_i
do {
    while (turn != i) ; // busy wait
    
    /* Critical Section */

    turn = j;

    /* Remainder Section */
} while (true);
```

> **Limitation:** Fails the **Progress** requirement because execution strictly alternates. If $P_i$ does not want to enter the CS again, $P_j$ is prevented from re-entering even if CS is empty.

---

### 3.2 Peterson's Solution
Peterson's Solution is a classic algorithm restricted to **two processes** ($P_0$ and $P_1$, referred to as $P_i$ and $P_j$ where $j = 1 - i$).

#### Prerequisite Assumption
Hardware `load` and `store` machine instructions are **atomic** (cannot be interrupted).

#### Shared Variables
* `int turn;` — Indicates whose turn it is to enter the CS.
* `boolean flag[2];` — `flag[i] = true` means process $P_i$ is ready to enter the CS.

#### Algorithm Code ($P_i$)
```c
do {
    flag[i] = true;
    turn = j;
    while (flag[j] && turn == j)
        ; /* busy wait */

    /* Critical Section */

    flag[i] = false;

    /* Remainder Section */
} while (true);
```

#### Real-World Analogy
> Imagine two polite people entering a single door. Person $A$ puts up a sign saying "I want to enter" (`flag[A] = true`), but politely tells Person $B$, "After you" (`turn = B`). Person $B$ does the same. Whoever said "After you" *last* ends up yielding, while the other person passes through the door.

#### Correctness Proof Outline
1. **Mutual Exclusion:** $P_i$ enters CS only if `flag[j] == false` OR `turn == i`. Since `turn` can only equal $0$ or $1$ at any given moment, both cannot be in CS simultaneously.
2. **Progress:** A process can only be blocked by the `while` loop if `flag[j] == true` AND `turn == j`. If $P_j$ is not ready, `flag[j]` is false, allowing $P_i$ to proceed immediately.
3. **Bounded Waiting:** $P_i$ will enter after at most one entry by $P_j$ because upon exiting, $P_j$ sets `flag[j] = false`.

---

## 4. Hardware-Based Synchronization

Modern computer architectures provide hardware instructions to perform atomic operations on memory words.

### 4.1 Uniprocessor Interrupt Disabling
* Disabling interrupts prevents preemption during critical section execution.
* **Drawback:** Inefficient and non-scalable on multiprocessor machines; disabling interrupts across all cores degrades system performance.

---

### 4.2 `test_and_set()` Instruction

#### Definition (Executed Atomically)
```c
boolean test_and_set (boolean *target) {
    boolean rv = *target;
    *target = TRUE;
    return rv;
}
```

#### Mutual Exclusion Implementation
```c
// Shared variable: boolean lock = false;
do {
    while (test_and_set(&lock))
        ; /* busy wait */

    /* Critical Section */

    lock = false;

    /* Remainder Section */
} while (true);
```

---

### 4.3 `compare_and_swap()` Instruction

#### Definition (Executed Atomically)
```c
int compare_and_swap(int *value, int expected, int new_value) {
    int temp = *value;
    if (*value == expected)
        *value = new_value;
    return temp;
}
```

#### Mutual Exclusion Implementation
```c
// Shared variable: int lock = 0;
do {
    while (compare_and_swap(&lock, 0, 1) != 0)
        ; /* busy wait */

    /* Critical Section */

    lock = 0;

    /* Remainder Section */
} while (true);
```

---

### 4.4 Bounded-Waiting Mutual Exclusion with `test_and_set()`
Simple `test_and_set` implementations satisfy mutual exclusion but can lead to starvation (failing Bounded Waiting). The algorithm below guarantees bounded waiting for $n$ processes:

#### Shared Data Structures
```c
boolean lock = false;
boolean waiting[n]; // Initialized to false
```

#### Algorithm Code for Process $P_i$
```c
do {
    waiting[i] = true;
    key = true;
    
    while (waiting[i] && key)
        key = test_and_set(&lock);
        
    waiting[i] = false;

    /* Critical Section */

    // Cyclic search for next waiting process
    j = (i + 1) % n;
    while ((j != i) && !waiting[j])
        j = (j + 1) % n;

    if (j == i)
        lock = false;        // No processes are waiting
    else
        waiting[j] = false;  // Hand over access directly to P_j

    /* Remainder Section */
} while (true);
```

---

## 5. Mutex Locks & Semaphores

### 5.1 Mutex Locks
A **Mutex (Mutual Exclusion)** lock is a software tool created by OS designers to protect critical regions.

* **Variable:** `boolean available;`
* **Operations:** `acquire()` and `release()` (Must be executed atomically).
* **Spinlock:** Because processes busy-wait inside `acquire()`, these locks are called **spinlocks**. They are useful when context-switching overhead exceeds short spin times.

```c
void acquire() {
    while (!available)
        ; /* busy wait */
    available = false;
}

void release() {
    available = true;
}
```

---

### 5.2 Semaphores
A **Semaphore** $S$ is an integer variable accessed exclusively via two atomic primitives: `wait()` (traditionally $P$) and `signal()` (traditionally $V$).

#### Basic Definitions (With Busy Waiting)
```c
void wait(Semaphore S) {
    while (S <= 0)
        ; // busy wait
    S--;
}

void signal(Semaphore S) {
    S++;
}
```

#### Semaphore Types
1. **Counting Semaphore:** Integer value can range over an unrestricted domain. Used to manage resource pools of size $N$.
2. **Binary Semaphore:** Value ranges only between `0` and `1`. Behaves identically to a Mutex lock.

#### Order Synchronization Example
Assume statement $S_1$ in $P_1$ must execute before statement $S_2$ in $P_2$:
* Initialize shared semaphore `synch = 0`.

```c
// Process P1                // Process P2
S1;                          wait(synch);
signal(synch);               S2;
```

---

### 5.3 Semaphore Implementation Without Busy Waiting
To eliminate spinning, semaphores use system-level blocking mechanisms.

#### Structures & Primitive Functions
```c
typedef struct {
    int value;
    struct process *list; // Queue of waiting processes
} semaphore;
```
* `block()`: Suspends the calling process and places it into the semaphore's waiting queue.
* `wakeup(P)`: Removes process $P$ from the waiting queue and places it into the CPU Ready Queue.

#### Non-Busy Waiting Operations Implementation
```c
void wait(semaphore *S) {
    S->value--;
    if (S->value < 0) {
        add this process to S->list;
        block();
    }
}

void signal(semaphore *S) {
    S->value++;
    if (S->value <= 0) {
        remove a process P from S->list;
        wakeup(P);
    }
}
```
> **Key Note:** When `S->value` is negative, its magnitude $|S\text{->value}|$ represents the exact number of processes waiting in `S->list`.

---

### 5.4 Deadlock, Starvation, and Priority Inversion

#### Deadlock
Two or more processes wait indefinitely for an event that can only be caused by one of the waiting processes.

```c
// Initialized: S = 1, Q = 1
// Process P0             // Process P1
wait(S);                  wait(Q);
wait(Q);                  wait(S);
...                       ...
signal(S);                signal(Q);
signal(Q);                signal(S);
```
* $P_0$ holds $S$ and waits for $Q$.
* $P_1$ holds $Q$ and waits for $S$. Neither can proceed.

#### Starvation (Indefinite Blocking)
A process is suspended indefinitely inside a semaphore's queue (e.g., if the queue is managed using LIFO ordering).

#### Priority Inversion
Occurs when a lower-priority process holds a lock needed by a higher-priority process.
* **Example:** Low-priority process $L$ acquires lock $M$. High-priority process $H$ requires $M$ and blocks. Medium-priority process $M_{med}$ preempts $L$ (because $M_{med} > L$). Consequently, $M_{med}$ indirectly delays $H$.
* **Solution:** **Priority-Inheritance Protocol** — Process $L$ temporarily inherits the higher priority of process $H$ until it releases lock $M$.

---

## 6. Classic Problems of Synchronization

### 6.1 Bounded-Buffer Problem

#### Shared Data
```c
int n; // Buffer capacity
semaphore mutex = 1; // Controls access to critical section
semaphore empty = n; // Counts empty buffer slots
semaphore full = 0;  // Counts filled buffer slots
```

#### Producer Process
```c
do {
    /* produce an item in next_produced */

    wait(empty); // Wait for an empty slot
    wait(mutex); // Lock buffer

    /* add next_produced to buffer */

    signal(mutex); // Unlock buffer
    signal(full);  // Signal new item available
} while (true);
```

#### Consumer Process
```c
do {
    wait(full);  // Wait for a filled slot
    wait(mutex); // Lock buffer

    /* remove an item from buffer to next_consumed */

    signal(mutex); // Unlock buffer
    signal(empty); // Signal empty slot available

    /* consume the item in next_consumed */
} while (true);
```

---

### 6.2 Readers-Writers Problem
Multiple concurrent readers and writers access a shared dataset.
* **Readers:** Only read; multiple readers can access concurrently.
* **Writers:** Read and write; only one writer can access at a time (exclusive access).

#### Shared Variables
```c
semaphore rw_mutex = 1; // Exclusive lock for writers / first-last reader
semaphore mutex = 1;    // Protects updates to read_count
int read_count = 0;     // Number of active readers
```

#### Writer Process
```c
do {
    wait(rw_mutex);

    /* Writing is performed */

    signal(rw_mutex);
} while (true);
```

#### Reader Process
```c
do {
    wait(mutex);
    read_count++;
    if (read_count == 1)
        wait(rw_mutex); // First reader locks out writers
    signal(mutex);

    /* Reading is performed */

    wait(mutex);
    read_count--;
    if (read_count == 0)
        signal(rw_mutex); // Last reader unlocks writers
    signal(mutex);
} while (true);
```

#### Variations & Starvation Issues
* **First Readers-Writers Problem:** Readers are never kept waiting unless a writer has explicit permission. *Can cause writer starvation.*
* **Second Readers-Writers Problem:** Once a writer is ready, it performs its write ASAP. *Can cause reader starvation.*

---

### 6.3 Dining-Philosophers Problem

Five philosophers sit around a circular table with 5 single chopsticks (or forks) placing one chopstick between each pair. A philosopher alternates between thinking and eating, requiring **both** adjacent chopsticks to eat.

```
       P0
   c0      c1
 P4          P1
   c4      c2
     P3  P2
       c3
```

#### Shared Data
```c
semaphore chopstick[5]; // All initialized to 1
```

#### Flawed Naive Algorithm ($P_i$)
```c
do {
    wait(chopstick[i]);
    wait(chopstick[(i + 1) % 5]);

    /* EAT */

    signal(chopstick[i]);
    signal(chopstick[(i + 1) % 5]);

    /* THINK */
} while (true);
```
> **Deadlock Risk:** If all 5 philosophers get hungry simultaneously and pick up their left chopstick (`chopstick[i]`), every `chopstick[(i+1)%5]` is taken. All wait forever.

#### Deadlock Solutions
1. Allow at most **4 philosophers** to sit at the table simultaneously.
2. Allow a philosopher to pick up chopsticks **only if both are available** (inside a critical section).
3. Use an **asymmetric solution:**
   * Odd-numbered philosophers pick up Left then Right.
   * Even-numbered philosophers pick up Right then Left.

---

## 7. High-Level Abstractions: Monitors

### 7.1 Concept & Syntax
Semaphores can lead to bugs if programmer errors occur (e.g., omitting `wait()`, calling `signal()` twice, or reversing operations). Monitors are high-level Abstract Data Types (ADT) that guarantee mutual exclusion automatically: only one process can be active inside a monitor at any time.

```c
monitor monitor_name {
    // Shared variable declarations
    
    procedure P1(...) { ... }
    procedure Pn(...) { ... }

    initialization_code(...) { ... }
}
```

---

### 7.2 Condition Variables
To allow processes to wait inside a monitor without holding the monitor lock, **Condition Variables** are introduced:

```c
condition x, y;
```
* `x.wait()`: The calling process is suspended until another process calls `x.signal()`.
* `x.signal()`: Resumes exactly one process suspended on `x.wait()`. If no process is waiting, it has no effect (unlike semaphores, which retain a signal memory via state increments).

#### Signal Discipline Choices
If process $P$ calls `x.signal()` and process $Q$ is waiting on `x.wait()`:
1. **Signal and Wait:** $P$ waits until $Q$ leaves the monitor or waits for another condition.
2. **Signal and Continue:** $Q$ waits until $P$ leaves the monitor or waits for another condition.
3. **Mesa/Java Style:** $P$ continues; $Q$ re-evaluates its wait condition upon re-entry.

---

### 7.3 Monitor Solution to Dining Philosophers

```c
monitor DiningPhilosophers {
    enum { THINKING, HUNGRY, EATING } state[5];
    condition self[5];

    void pickup(int i) {
        state[i] = HUNGRY;
        test(i);
        if (state[i] != EATING)
            self[i].wait();
    }

    void putdown(int i) {
        state[i] = THINKING;
        // Test left and right neighbors
        test((i + 4) % 5);
        test((i + 1) % 5);
    }

    void test(int i) {
        if ((state[(i + 4) % 5] != EATING) &&
            (state[i] == HUNGRY) &&
            (state[(i + 1) % 5] != EATING)) {
            state[i] = EATING;
            self[i].signal();
        }
    }

    initialization_code() {
        for (int i = 0; i < 5; i++)
            state[i] = THINKING;
    }
}
```

#### Execution Pattern for Philosopher $i$
```c
DiningPhilosophers.pickup(i);
/* EAT */
DiningPhilosophers.putdown(i);
```
> **Note:** Eliminates deadlock, but starvation remains possible.

---

### 7.4 Monitor Implementation Using Semaphores

A compiler can implement a monitor using the following underlying semaphore primitives:

#### Internal Variables
```c
semaphore mutex = 1; // Controls monitor access
semaphore next = 0;  // Queue for signaling processes
int next_count = 0;
```

#### Function Wrapper Code
Each internal procedure $F$ is translated to:
```c
wait(mutex);

/* Body of procedure F */

if (next_count > 0)
    signal(next);
else
    signal(mutex);
```

#### Implementing Condition Variable Operations (`x`)
```c
semaphore x_sem = 0;
int x_count = 0;

// x.wait implementation
x_count++;
if (next_count > 0)
    signal(next);
else
    signal(mutex);
wait(x_sem);
x_count--;

// x.signal implementation
if (x_count > 0) {
    next_count++;
    signal(x_sem);
    wait(next);
    next_count--;
}
```

---

### 7.5 Process Resuming & Resource Allocation
When multiple processes are suspended on `x.wait()`, First-Come-First-Served (FCFS) may be inefficient.

* **Conditional Wait Construct:** `x.wait(c)` where $c$ is an integer priority number.
* The process with the lowest priority number is resumed first.

#### Single-Resource Allocator Monitor
Allocates a single resource based on time requirements:

```c
monitor ResourceAllocator {
    boolean busy;
    condition x;

    void acquire(int time) {
        if (busy)
            x.wait(time); // Order by shortest time requested
        busy = TRUE;
    }

    void release() {
        busy = FALSE;
        x.signal();
    }

    initialization_code() {
        busy = FALSE;
    }
}
```

---

## 8. OS Specific Synchronization Implementations

| Operating System / API | Key Mechanisms & Details |
| :--- | :--- |
| **Solaris** | • Implements adaptive mutexes, condition variables, reader-writer locks, and turnstiles.<br>• **Adaptive Mutex:** On multiprocessors, if a lock is held by a thread running on another CPU, it **spins**. If the holding thread is blocked/sleeping, the requesting thread **sleeps**.<br>• **Turnstiles:** Per-lock-holding-thread queues that manage waiting threads and apply priority inheritance. |
| **Windows** | • Uses **interrupt masks** on uniprocessor systems.<br>• Uses **spinlocks** on multiprocessor systems.<br>• Provides **dispatcher objects** in user-space (mutexes, semaphores, events, timers).<br>• Objects exist in either *signaled-state* (available) or *non-signaled state* (threads block). |
| **Linux** | • Pre-2.6 kernels disabled interrupts for kernel critical sections.<br>• Kernel version 2.6+ is fully preemptive.<br>• Provides semaphores, atomic integers, spinlocks, and reader-writer versions.<br>• On single-CPU systems, spinlocks are compiled into enabling/disabling preemption. |
| **Pthreads API** | • OS-independent standard.<br>• Core features: Mutex locks, condition variables.<br>• Extensions include read-write locks and spinlocks. |

---

## 9. Alternative & Modern Approaches

### 9.1 Transactional Memory
Borrowed from database transaction concepts. A **memory transaction** is a sequence of read-write operations performed atomically. If any operation fails or collides, the entire transaction rolls back.

```c
void update() {
    atomic {
        /* read/write memory operations */
    }
}
```

### 9.2 OpenMP
A set of compiler directives and APIs for parallel programming in C/C++.

```c
void update(int value) {
    #pragma omp critical
    {
        count += value;
    }
}
```
The compiler automatically injects mutual exclusion locking around code tagged with `#pragma omp critical`.

### 9.3 Functional Programming Languages
* Languages like **Erlang**, **Scala**, and **Haskell** avoid data races by eliminating mutable state.
* Variables are **immutable** once assigned. Because data cannot be changed in place, data races cannot occur during concurrent reads.
```

I have completed the detailed summary document. Let me know if you would like me to unpack any specific section further or add more examples!