# Mastering AWK & NAWK: Unix Text Processing Masterclass
*A systematic guide from stream records to advanced associative data pipelines.*

---

## 1. Introduction & Lineage

### The Power of Aho, Weinberger & Kernighan
Created in 1977 at Bell Labs, **AWK** is not merely a utility; it is a full, data-driven, **Turing-complete** programming language.

* **Pattern-Action Paradigm:** Automates standard I/O loops (file opening, line reading, buffer clearing, and termination).
* **Field-Oriented:** Native awareness of structured columnar lines.
* **Pipelining Champion:** Sits cleanly between standard Unix streams (`stdin` / `stdout`).

### Implementation History (`which awk`)
* `awk` $\rightarrow$ Original 1977 Bell Labs interpreter.
* `nawk` $\rightarrow$ "New AWK" (1985), adding user-defined functions, dynamic regex for field splitting, and enhanced runtime capabilities.
* `gawk` $\rightarrow$ GNU AWK implementation, featuring bidirectional IPC, extended profiling, and TCP/IP networking capabilities.

---

## 2. The Fundamental Engine

### Processing Lifecycle (The 3-Stage Loop)
AWK automatically processes input files through an implicit event loop:

$$\text{Stream Text} \xrightarrow{\text{Stage 1}} \text{Read Record into Master Buffer} \xrightarrow{\text{Stage 2}} \text{Split Fields into } \$1..\$N \xrightarrow{\text{Stage 3}} \text{Evaluate Match \& Exec}$$

1. **STAGE 1: Read Record** — Reads one stream line into the master buffer (`$0`).
2. **STAGE 2: Split Fields** — Separates text into positional variables (`$1`, `$2`, ...).
3. **STAGE 3: Match & Exec** — Executes enclosed action block `{ ... }` on pattern match.

---

## 3. How to Run AWK

### Command-Line One-Liners
```bash
awk 'pattern { action }' input.txt
```
*Direct execution inside shell pipelines. Enclosing script blocks in single quotes `'...'` prevents Bash from prematurely expanding variables like `$1`.*

### Standalone Program Files
```bash
awk -f script.awk input.txt
```

### Shebang Script Execution
To execute scripts directly (`./script.awk input.txt`), add a shebang on line 1:
```awk
#!/usr/bin/awk -f
```
*Unix program loader checks the first two bytes (`#!`). If found, it automatically invokes `/usr/bin/awk -f` to interpret the file contents.*

---

## 4. Field Referencing & Record Variables

AWK automatically parses each incoming line into positional numeric variables:

Given the input line from `/etc/passwd`:
`root:x:0:0:root:/root:/bin/bash`

Executing:
```bash
awk -F':' '{ print "User:", $1, "Shell:", $NF }' /etc/passwd
```

Field mapping breakdown:
* `$0` $\rightarrow$ Entire record (`root:x:0:0:root:/root:/bin/bash`)
* `$1` $\rightarrow$ `root`
* `$2` $\rightarrow$ `x`
* `$3` $\rightarrow$ `0`
* `$4` $\rightarrow$ `0`
* `$5` $\rightarrow$ `root`
* `$6` $\rightarrow$ `/root`
* `$NF` (`$7`) $\rightarrow$ `/bin/bash`

---

## 5. Core Runtime State Variables

| Variable | Default Value | Operational Role |
| :--- | :--- | :--- |
| `FS` | `" "` (whitespace) | **Input Field Separator**: Character or regex delimiter. |
| `OFS` | `" "` (single space) | **Output Field Separator**: Inserted when using commas in `print`. |
| `NR` | `0` | **Total Record Number**: Cumulative lines processed across all streams. |
| `FNR` | `0` | **File Record Number**: Line number relative to the current active file. |
| `NF` | Variable Integer | **Number of Fields**: Total parsed fields in the current record. |
| `RS` | `"\n"` | **Record Separator**: Controls input row boundary. |
| `ORS` | `"\n"` | **Output Record Separator**: Controls output row boundary. |

> **Throughput Benchmark:** Structured log parsing capability exceeds **10M+** rows per second on modern hardware.

---

## 6. Lifecycle Hooks: `BEGIN` and `END`

AWK grants two execution hooks completely outside the line-reading loop:

```awk
# Compute average memory usage
BEGIN { 
    FS = ":" 
    sum = 0 
} 
{ 
    sum += $3 
} 
END { 
    print "Mean:", sum / NR 
}
```

* **`BEGIN { ... }`**: Executes **once before** opening any input streams. Ideal for setting `FS`, `OFS`, and output headers.
* **Main Body (`{ ... }`)**: Executes **iteratively for every parsed input line**.
* **`END { ... }`**: Executes **once after** reading EOF from all files. Used for aggregate summaries and reports.

---

## 7. Pattern Matching Forms

1. **Regular Expression Patterns:** Matches if regex matches whole record (`$0`).
   ```awk
   /404 Not Found/ { print $1 }
   ```

2. **Relational Expressions:** Boolean logic on numeric or string fields.
   ```awk
   $4 >= 500 && $1 ~ /^192\.168/
   ```

3. **Range Patterns:** Matches from a start trigger until a stop trigger.
   ```awk
   /BEGIN_CERT/, /END_CERT/
   ```

4. **Implicit Matchers:**
   * **Pattern without action:** Prints whole record `$0` by default when true.
     ```awk
     $3 > 1000
     ```
   * **Action without pattern:** Always runs for every record.
     ```awk
     { print $0 }
     ```

---

## 8. Precision Output: `printf` Specification

While `print` emits simple separated values, `printf` delivers strict C-style tabular alignment:

```awk
awk 'BEGIN { 
        printf "%-12s %8s %10s\n", "USER", "PID", "%MEM"
        printf "--------------------------------\n" 
     } 
     NR > 1 { 
        printf "%-12s %8d %9.1f%%\n", $1, $2, $4 
     }' ps_report.txt
```

**Common Formatting Specifiers:**
* `%-16s`: Left-aligned string padded to 16 characters.
* `%8d`: Right-aligned decimal integer padded to 8 characters.
* `%6.2f`: Floating-point with 2 decimals precision.

---

## 9. Field & Record Separator Matrix

Transform non-standard streams by re-defining input/output delimiters:

### Regex Field Split
`FS` can be a multi-character regex pattern:
```awk
awk -F'[,;\t]+' '{print $1,$2}'
```

### Multiline Records (Paragraph Mode)
Blank lines separate multi-row blocks:
```awk
BEGIN { RS = ""; FS = "\n" }
```

### Custom Output Format
Emit CSV/JSON streams directly on write:
```awk
BEGIN { OFS = ","; ORS = "\r\n" }
```

---

## 10. Associative Arrays: String-Indexed Maps

Unlike C arrays, AWK arrays are hash tables indexed by arbitrary strings. No pre-allocation or bounds sizing required.

### Frequency Tallying Idiom
```awk
{ count[$1]++ } 
END { 
    for (ip in count) { 
        print ip, count[ip] 
    } 
}
```

### Key Behaviors
* **Auto-vivification:** Referencing an unassigned index initializes it to numeric `0` or empty string `""`.
* **Existence Check:** `if (key in array)` tests membership without instantiating the key.
* **Deletion:** `delete array[key]` frees internal hash bucket memory.

---

## 11. Multi-Dimensional Keys via `SUBSEP`

Classical AWK does not have true arrays of arrays. It concatenates indices using the internal subscript separator variable `SUBSEP` (default octal ASCII `\034`).

```awk
# Tracking requests by User and HTTP Method
{ matrix[$1, $3]++ } 
END { 
    for (composite in matrix) { 
        split(composite, parts, SUBSEP) 
        print parts[1], parts[2], matrix[composite] 
    } 
}
```
*`matrix["alice", "GET"]` resolves to the single string key `"alice\034GET"` behind the scenes.*

---

## 12. Standard Built-in String Functions

| Function Signature | Description & Invariant |
| :--- | :--- |
| `length(s)` | Returns character length of target string (or `$0` if omitted). |
| `substr(s, start, [n])` | Extracts substring. Note: AWK indices are **1-based**, not 0-based. |
| `index(s, target)` | Returns 1-based start position of target substring, or `0` if not found. |
| `sub(r, repl, [t])` | Substitutes **only the first** regex match in target string in-place. |
| `gsub(r, repl, [t])` | **Global substitution** across all occurrences in target variable. |

---

## 13. Stream Slicing: `split()` and `match()`

### `split(string, arr, regex)`
Splits string by regex delimiter into a 1-based indexed array. Returns total element count:
```awk
n = split($1, octets, "\.")
print "Subnet:", octets[1], octets[2]
```

### `match(string, regex)`
Sets built-in state variables `RSTART` and `RLENGTH`. Enables dynamic sub-string extraction:
```awk
if (match($0, /[0-9]+\.[0-9]+/)) { 
    val = substr($0, RSTART, RLENGTH) 
}
```

---

## 14. Relational Joins: The `NR == FNR` Idiom

To map data across multiple files (e.g., mapping User IDs to real names from two separate streams):

```awk
# File1: id_map.txt  |  File2: activity.log
NR == FNR { 
    user_map[$1] = $2 
    next 
} 
{ 
    # Processing File2
    name = ($2 in user_map) ? user_map[$2] : "UNKNOWN" 
    print $1, name, $3 
}
```

* **Why it works:** Because `NR` equals `FNR` **only** while processing the first file.
* **Efficiency:** The `next` statement instantly skips remaining rules, bypassing File 2 logic during the File 1 caching phase.

---

## 15. NAWK Functions & Local Variable Scoping

Introduced in NAWK (1985): modular reusable functions with a unique variable scoping syntax.

```awk
function clamp(val, low, high,   res) { 
    # 'res' is locally scoped via extra padding whitespace
    if (val < low) 
        res = low 
    else if (val > high) 
        res = high 
    else 
        res = val 
    return res 
} 

{ 
    $3 = clamp($3, 0, 100)
    print $0 
}
```

* **Global by Default:** All variables in AWK have global scope unless declared in function parameter lists.
* **Local Variable Idiom:** Declared in the parameter list preceded by extra whitespace.
* **Pass by Value vs. Reference:** Scalars are passed by **value**; arrays are passed by **reference**.

---

## 16. Real-World Sysadmin & Log Pipelines

### Case 1: HTTP Web Server Access Logs
Extract top requesting IPs, calculate total payload bytes, and isolate 5xx errors:

```awk
awk '{ 
    ip = $1; status = $9; bytes = $10 
    ip_count[ip]++ 
    total_bytes += bytes 
    if (status ~ /^5/) server_errs++ 
} 
END { 
    print "Total GB:", total_bytes / (1024^3) 
    print "5xx Errors:", server_errs + 0 
    for (i in ip_count) { 
        if (ip_count[i] > 1000) print i, ip_count[i] 
    } 
}' access.log
```

### Case 2: Memory Footprint by System Daemon
Aggregate RSS memory usage per command from `ps aux`:

```bash
ps aux | awk '
NR > 1 { 
    app = $11 
    rss[app] += $6 
} 
END { 
    for (cmd in rss) { 
        if (rss[cmd] > 50000) { 
            printf "%-32s %10.2f MB\n", cmd, rss[cmd] / 1024 
        } 
    } 
}' | sort -k2 -nr | head -n 10
```

---

## 17. Field Mutation & Reconstruction ($0 Side-Effects)

**The Recomputation Rule:**
* When you modify an individual field (e.g., `$2 = "foo"`), AWK automatically reconstructs `$0` by joining all fields `$1..$NF` with `OFS`!
* Conversely, assigning directly to `$0` forces AWK to re-split fields `$1` through `$NF` instantly.

```awk
# Convert tab-separated CSV to pipe-separated and mask emails
awk 'BEGIN { FS = "\t"; OFS = "|" } 
{ 
    gsub(/@.*/, "@masked.internal", $3) 
    $1 = toupper($1) # Forces $0 regeneration using OFS
    print $0 
}' customers.tsv
```

---

## 18. Subshells and Piping via `getline`

Dynamically perform external shell lookups within an AWK loop:

```awk
# Enrich hostnames to IPs using shell getent lookup
{ 
    host = $1 
    cmd = "getent hosts " host 
    if ((cmd | getline line) > 0) { 
        split(line, parts, " ") 
        $1 = parts[1] 
    } 
    close(cmd) # CRITICAL: Prevent FD leaks
    print $0 
}
```

⚠️ **Resource Trap:** Always explicitly call `close(cmd)`. Unix operating systems will quickly exhaust file descriptors if long-running pipelines leave stream descriptors unclosed.

---

## 19. Unix Toolchain Comparison Matrix

| Tool | Focus Domain | Best Use Case |
| :--- | :--- | :--- |
| **sed** | Stream Editor | Single-pass string search-and-replace, line insertion, deletion. |
| **awk / nawk** | Columnar Engine | Table extraction, field recomputation, arithmetic summaries, file joins. |
| **python** | General Purpose | Complex APIs, database connections, nested JSON trees, ML pipelines. |

### Feature Capability Breakdown across Implementations

| Feature | Classic AWK | NAWK (Solaris/BSD) | GNU AWK (Linux) |
| :--- | :---: | :---: | :---: |
| User Defined Functions | ❌ | ✅ | ✅ |
| Dynamic Regex in FS | ❌ | ✅ | ✅ |
| True Multidimensional Arrays | ❌ | ❌ | ✅ |
| Direct TCP/IP Networking | ❌ | ❌ | ✅ |

---

## 20. Engineering Rules for Large Datasets

1. **Guard Array Keys:** Checking `if (arr[k])` auto-creates an entry! Always use `if (k in arr)` to prevent memory growth.
2. **Explicit Deletes:** Use `delete arr[key]` inside long loops to reclaim RAM when processing multi-gigabyte files.
3. **Prefer `LC_ALL=C`:** Exporting `LC_ALL=C` in Bash accelerates regex parsing by skipping multi-byte UTF-8 routines.

---

## 21. Capstone Script: Production Log Aggregator

```awk
BEGIN { 
    printf "%-18s %10s %10s\n", "ENDPOINT", "HITS", "BYTES(MB)" 
    printf "-----------------------------------------\n" 
} 

$9 ~ /^(200|301)$/ { 
    url = $7 
    sub(/\?.*/, "", url) # Strip query parameters
    hits[url]++ 
    vol[url] += $10 
} 

END { 
    for (u in hits) { 
        if (hits[u] > 50) { 
            printf "%-18s %10d %10.2f\n", u, hits[u], vol[u] / (1024^2) 
        } 
    } 
}
```

---

## 22. Quick-Reference One-Liners

* **Line Numbering (replaces `cat -n`):**
  ```bash
  awk '{print NR, $0}'
  ```
* **Sum Column 3:**
  ```bash
  awk '{s+=$3} END {print s}'
  ```
* **De-duplicate Lines (Order Preserved):**
  ```bash
  awk '!seen[$0]++'
  ```