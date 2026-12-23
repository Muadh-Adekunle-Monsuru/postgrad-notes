# Chapter 6: Process Synchronization

## 1. Objectives & Overview

The core objectives of this chapter are:
- To introduce the **critical-section problem**, whose solutions ensure the consistency of shared data.
- To present both **software** and **hardware** solutions to the critical-section problem.
- To introduce higher-level synchronization tools (**semaphores**, **monitors**, and **condition variables**) and examine **classical synchronization problems**.
- To introduce the concept of an **atomic transaction** and describe mechanisms to ensure atomicity *(listed in module outline/objectives, though detailed slides end after Monitors in this deck)*.

### Module Outline
1. Background
2. The Critical-Section Problem
3. Peterson's Solution
4. Synchronization Hardware
5. Semaphores
6. Classic Problems of Synchronization
7. Monitors
8. Synchronization Examples *(outline topic)*
9. Atomic Transactions *(outline topic)*

---

## 2. Background & Race Conditions

- Concurrent access to shared data may result in **data inconsistency**.
- Maintaining data consistency requires mechanisms to ensure the orderly execution of cooperating processes.

### Producer-Consumer Problem (with `counter`)
To fill all buffers in a bounded buffer, an integer `counter` keeps track of the number of full buffers:
- Initially, `counter = 0`.
- Incremented by the **producer** after producing a new buffer.
- Decremented by the **consumer** after consuming a buffer.

#### Producer
```c
while (true) {
    /* produce an item and put in nextProduced */
    while (counter == BUFFER_SIZE)
        ; // do nothing
    buffer[in] = nextProduced;
    in = (in + 1) % BUFFER_SIZE;
    counter++;
}
```

#### Consumer
```c
while (true) {
    while (counter == 0)
        ; // do nothing
    nextConsumed = buffer[out];
    out = (out + 1) % BUFFER_SIZE;
    counter--;
    /* consume the item in nextConsumed */
}
```

### Race Condition
At the machine-language level, `counter++` and `counter--` are not atomic operations:

- **`counter++`** may be implemented as:
  ```text
  register1 = counter
  register1 = register1 + 1
  counter = register1
  ```
- **`counter--`** may be implemented as:
  ```text
  register2 = counter
  register2 = register2 - 1
  counter = register2
  ```

#### Example Interleaving (initially `counter = 5`)
| Step | Process | Instruction | Result |
| :--- | :--- | :--- | :--- |
| $S_0$ | Producer | `register1 = counter` | `register1 = 5` |
| $S_1$ | Producer | `register1 = register1 + 1` | `register1 = 6` |
| $S_2$ | Consumer | `register2 = counter` | `register2 = 5` |
| $S_3$ | Consumer | `register2 = register2 - 1` | `register2 = 4` |
| $S_4$ | Producer | `counter = register1` | `counter = 6` |
| $S_5$ | Consumer | `counter = register2` | `counter = 4` |

Depending on which process executes last, the final value of `counter` could be `4` or `6` instead of the correct value `5`. This situation—where several processes access and manipulate the same data concurrently and the outcome depends on the particular order of execution—is a **race condition**.

---

## 3. The Critical-Section Problem

Consider a system of $n$ processes $\{P_0, P_1, \dots, P_{n-1}\}$.
- Each process has a **critical section** segment of code where it may change common variables, update a table, write a file, etc.
- **Key rule:** When one process is executing in its critical section, no other process may be executing in its critical section.
- The **critical-section problem** is to design a protocol that the processes can use to cooperate.
- Especially challenging in **preemptive kernels**.

### General Structure of a Process $P_i$
```c
do {
    entry section     // ask permission to enter critical section
    critical section
    exit section
    remainder section
} while (TRUE);
```

### Requirements for a Valid Solution
1. **Mutual Exclusion:** If process $P_i$ is executing in its critical section, then no other processes can be executing in their critical sections.
2. **Progress:** If no process is executing in its critical section and some processes wish to enter their critical sections, then the selection of the processes that will enter the critical section next cannot be postponed indefinitely.
3. **Bounded Waiting:** A bound must exist on the number of times that other processes are allowed to enter their critical sections after a process has made a request to enter its critical section and before that request is granted.

*Assumptions:*
- Each process executes at a nonzero speed.
- No assumption is made concerning the relative speed of the $n$ processes.

---

## 4. Peterson's Solution

- A classic **two-process** software-based solution.
- Assumes that the `LOAD` and `STORE` instructions are **atomic** (cannot be interrupted).
- The two processes ($P_i$ and $P_j$) share two variables:
  - `int turn;` — indicates whose turn it is to enter the critical section.
  - `boolean flag[2];` — indicates if a process is ready to enter the critical section (`flag[i] = TRUE` implies $P_i$ is ready).

### Algorithm for Process $P_i$
```c
do {
    flag[i] = TRUE;
    turn = j;
    while (flag[j] && turn == j);
        /* critical section */
    flag[i] = FALSE;
        /* remainder section */
} while (TRUE);
```

### Provable Properties
1. **Mutual exclusion** is preserved.
2. **Progress** requirement is satisfied.
3. **Bounded-waiting** requirement is met.

---

## 5. Synchronization Hardware

Many systems provide hardware support for critical-section code.

- **Uniprocessors:** Could disable interrupts so currently running code executes without preemption.
  - *Drawback:* Generally too inefficient on multiprocessor systems; operating systems using this are not broadly scalable.
- **Modern Machines:** Provide special **atomic** (non-interruptible) hardware instructions:
  - Either test a memory word and set its value (`TestAndSet`).
  - Or swap the contents of two memory words (`Swap`).

### General Solution Using Locks
```c
do {
    acquire lock
        /* critical section */
    release lock
        /* remainder section */
} while (TRUE);
```

### `TestAndSet` Instruction
#### Definition
```c
boolean TestAndSet (boolean *target) {
    boolean rv = *target;
    *target = TRUE;
    return rv;
}
```

#### Solution Using `TestAndSet`
Shared boolean variable `lock`, initialized to `FALSE`:
```c
do {
    while (TestAndSet(&lock))
        ; // do nothing
        /* critical section */
    lock = FALSE;
        /* remainder section */
} while (TRUE);
```

### `Swap` Instruction
#### Definition
```c
void Swap (boolean *a, boolean *b) {
    boolean temp = *a;
    *a = *b;
    *b = temp;
}
```

#### Solution Using `Swap`
Shared boolean variable `lock` initialized to `FALSE`. Each process has a local boolean variable `key`:
```c
do {
    key = TRUE;
    while (key == TRUE)
        Swap(&lock, &key);
        /* critical section */
    lock = FALSE;
        /* remainder section */
} while (TRUE);
```

### Bounded-Waiting Mutual Exclusion with `TestAndSet()`
The basic `TestAndSet` and `Swap` solutions satisfy mutual exclusion and progress, but not bounded waiting. The following algorithm satisfies all three:
```c
do {
    waiting[i] = TRUE;
    key = TRUE;
    while (waiting[i] && key)
        key = TestAndSet(&lock);
    waiting[i] = FALSE;

    // critical section

    j = (i + 1) % n;
    while ((j != i) && !waiting[j])
        j = (j + 1) % n;
    if (j == i)
        lock = FALSE;
    else
        waiting[j] = FALSE;

    // remainder section
} while (TRUE);
```

---

## 6. Semaphores

A **semaphore** `S` is a synchronization tool that does not require busy waiting (in its queue-based implementation).
- `S` is an integer variable accessed only through two indivisible (atomic) standard operations: `wait()` (originally called $P()$) and `signal()` (originally called $V()$).

### Basic Definitions
```c
wait(S) {
    while (S <= 0)
        ; // no-op
    S--;
}

signal(S) {
    S++;
}
```

### Types of Semaphores
- **Counting semaphore:** Integer value can range over an unrestricted domain.
- **Binary semaphore:** Integer value can range only between `0` and `1`; simpler to implement (also known as **mutex locks**).
- A counting semaphore `S` can be implemented as a binary semaphore.

### Mutual Exclusion with a Binary Semaphore
```c
Semaphore mutex; // initialized to 1
do {
    wait(mutex);
        // Critical Section
    signal(mutex);
        // remainder section
} while (TRUE);
```

### Semaphore Implementation
- Must guarantee that no two processes can execute `wait()` and `signal()` on the same semaphore at the same time.
- Thus, the implementation itself becomes a critical-section problem where the `wait` and `signal` code are placed in the critical section.
- This could introduce busy waiting, though the implementation code is short and busy waiting is minimal if critical sections are rarely occupied. However, applications may spend a lot of time in critical sections, making busy waiting a poor solution.

### Semaphore Implementation with No Busy Waiting
To overcome busy waiting, each semaphore has an associated **waiting queue**.
Each entry in the waiting queue has:
- `value` (integer)
- Pointer to the next record in the list

Two operations are used:
- **`block()`:** Places the process invoking the operation on the appropriate waiting queue.
- **`wakeup(P)`:** Removes one of the processes in the waiting queue and places it in the ready queue.

```c
wait(semaphore *S) {
    S->value--;
    if (S->value < 0) {
        add this process to S->list;
        block();
    }
}

signal(semaphore *S) {
    S->value++;
    if (S->value <= 0) {
        remove a process P from S->list;
        wakeup(P);
    }
}
```

### Deadlock, Starvation, and Priority Inversion
- **Deadlock:** Two or more processes are waiting indefinitely for an event that can be caused by only one of the waiting processes.
  - *Example:* Let `S` and `Q` be two semaphores initialized to `1`.
    | Process $P_0$ | Process $P_1$ |
    | :--- | :--- |
    | `wait(S);` | `wait(Q);` |
    | `wait(Q);` | `wait(S);` |
    | `...` | `...` |
    | `signal(S);` | `signal(Q);` |
    | `signal(Q);` | `signal(S);` |
- **Starvation:** Indefinite blocking; a process may never be removed from the semaphore queue in which it is suspended.
- **Priority Inversion:** A scheduling problem that occurs when a lower-priority process holds a lock needed by a higher-priority process.
  - Solved via the **priority-inheritance protocol**.

### Problems with Semaphores
Incorrect use of semaphore operations can easily cause errors:
- Reversing operations: `signal(mutex)` ... `wait(mutex)`
- Double wait: `wait(mutex)` ... `wait(mutex)`
- Omitting `wait(mutex)` or `signal(mutex)` (or both)
- Resulting issues: **deadlock** and **starvation**

---

## 7. Classical Problems of Synchronization

These problems are used to test newly proposed synchronization schemes:
1. Bounded-Buffer Problem
2. Readers-Writers Problem
3. Dining-Philosophers Problem

### 7.1 Bounded-Buffer Problem
- $N$ buffers, each can hold one item.
- Semaphores:
  - `mutex` initialized to `1`
  - `full` initialized to `0`
  - `empty` initialized to `N`

#### Producer Process
```c
do {
    // produce an item in nextp
    wait(empty);
    wait(mutex);
    // add the item to the buffer
    signal(mutex);
    signal(full);
} while (TRUE);
```

#### Consumer Process
```c
do {
    wait(full);
    wait(mutex);
    // remove an item from buffer to nextc
    signal(mutex);
    signal(empty);
    // consume the item in nextc
} while (TRUE);
```

### 7.2 Readers-Writers Problem
A data set is shared among a number of concurrent processes:
- **Readers:** Only read the data set; do not perform any updates.
- **Writers:** Can both read and write.
- **Goal:** Allow multiple readers to read at the same time, but only one single writer can access the shared data at a time.

#### Shared Data
- Data set
- `Semaphore mutex` initialized to `1`
- `Semaphore wrt` initialized to `1`
- `int readcount` initialized to `0`

#### Writer Process
```c
do {
    wait(wrt);
    // writing is performed
    signal(wrt);
} while (TRUE);
```

#### Reader Process
```c
do {
    wait(mutex);
    readcount++;
    if (readcount == 1)
        wait(wrt);
    signal(mutex);

    // reading is performed

    wait(mutex);
    readcount--;
    if (readcount == 0)
        signal(wrt);
    signal(mutex);
} while (TRUE);
```

#### Variations
- **First variation:** No reader is kept waiting unless a writer has permission to use the shared object.
- **Second variation:** Once a writer is ready, it performs its write as soon as possible.
- Both variations may suffer from **starvation**, leading to additional variations.
- Some systems solve this by providing kernel-level **reader-writer locks**.

### 7.3 Dining-Philosophers Problem
- Five philosophers spend their lives thinking and eating around a circular table with a bowl of rice in the center and five chopsticks (one between each pair of philosophers).
- Philosophers do not interact with neighbors; they occasionally try to pick up 2 chopsticks (one at a time) to eat, and release both when done.
- **Shared Data:**
  - Bowl of rice (data set)
  - `Semaphore chopstick[5]` initialized to `1`

#### Structure of Philosopher $i$
```c
do {
    wait(chopstick[i]);
    wait(chopstick[(i + 1) % 5]);
    // eat
    signal(chopstick[i]);
    signal(chopstick[(i + 1) % 5]);
    // think
} while (TRUE);
```
- **Problem:** Deadlock can occur if all five philosophers pick up their left chopstick (`chopstick[i]`) simultaneously. Then all `chopstick[(i + 1) % 5]` will be unavailable, causing every philosopher to wait forever.

---

## 8. Monitors

A **monitor** is a high-level abstraction that provides a convenient and effective mechanism for process synchronization.
- It is an **abstract data type** whose internal variables are only accessible by code within its procedures.
- **Only one process may be active within the monitor at a time.**
- Processes waiting to enter the monitor are placed in an **entry queue**.
- Not powerful enough on its own to model some synchronization schemes without **condition variables**.

### Syntax
```c
monitor monitor-name
{
    // shared variable declarations
    procedure P1 (...) { ... }
    ...
    procedure Pn (...) { ... }

    initialization code (...) { ... }
}
```

### Condition Variables
Declared as:
```c
condition x, y;
```
Each condition variable has an associated queue. Two operations are allowed:
- **`x.wait()`:** Suspends the process invoking the operation until another process invokes `x.signal()`.
- **`x.signal()`:** Resumes one of the processes (if any) that invoked `x.wait()`. If no process is waiting on `x`, `x.signal()` has **no effect**.

### Choices for `x.signal()` Behavior
If process $P$ invokes `x.signal()` while process $Q$ is in `x.wait()` state, only one may be active in the monitor:
1. **Signal and wait:** $P$ waits until $Q$ leaves the monitor or waits for another condition.
2. **Signal and continue:** $Q$ waits until $P$ leaves the monitor or waits for another condition.
3. **Compromise (e.g., Concurrent Pascal):** $P$ executing `signal` immediately leaves the monitor, and $Q$ is resumed. (Implemented in languages such as Mesa, C#, and Java.)

### Monitor Solution to Dining Philosophers
This solution guarantees **no deadlock**, though **starvation** is still possible.

```c
monitor DiningPhilosophers
{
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
        // test left and right neighbors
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
Each philosopher $i$ invokes:
```c
DiningPhilosophers.pickup(i);
    // EAT
DiningPhilosophers.putdown(i);
```

### Monitor Implementation Using Semaphores
#### Variables
```c
semaphore mutex; // initially = 1
semaphore next;  // initially = 0
int next_count = 0;
```
Each procedure `F` in the monitor is replaced by:
```c
wait(mutex);
    // body of F
if (next_count > 0)
    signal(next);
else
    signal(mutex);
```
This ensures mutual exclusion within the monitor.

#### Condition Variable Implementation
For each condition variable `x`:
```c
semaphore x_sem; // initially = 0
int x_count = 0;
```
- **`x.wait`:**
  ```c
  x_count++;
  if (next_count > 0)
      signal(next);
  else
      signal(mutex);
  wait(x_sem);
  x_count--;
  ```
- **`x.signal`:**
  ```c
  if (x_count > 0) {
      next_count++;
      signal(x_sem);
      wait(next);
      next_count--;
  }
  ```

### Resuming Processes Within a Monitor
When multiple processes are queued on condition `x` and `x.signal()` is executed, FCFS (first-come, first-served) is frequently not adequate.
- The **conditional-wait** construct takes the form:
  ```c
  x.wait(c);
  ```
  where `c` is a **priority number** (integer).
- The process with the **lowest number** (highest priority) is scheduled next.

#### Example: Single-Resource Allocation Monitor
```c
monitor ResourceAllocator
{
    boolean busy;
    condition x;

    void acquire(int time) {
        if (busy)
            x.wait(time);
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