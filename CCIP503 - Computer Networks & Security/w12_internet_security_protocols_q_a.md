## Section 0: Fixed Subnetting Review

**Q1. A device has the IPv4 address `172.29.12.25` and resides in one of 14 usable subnets in a network using fixed subnetting (no VLSM). How do you determine the address class and the number of bits borrowed from the host portion?**
* **Answer:**
  * First, convert the first octet to binary: $172_{10} = 10101100_2$. Because it begins with $10_2$ (range 128–191), it is a **Class B** address, which defaults to 16 network bits and 16 host bits.
  * To create 14 usable subnets using the formula $2^n - 2 \ge \text{subnets}$, you need to borrow $n = 4$ bits from the host portion, since $2^4 - 2 = 14$.

**Q2. In the same Class B subnetting scenario (`172.29.0.0/16` with 4 borrowed bits), what are the Network Address, Broadcast Address, and Usable Host Range for Subnet 0 (the subnet containing `172.29.12.25`)?**
* **Answer:**
  * **Network Address:** `172.29.0.0`
  * **Broadcast Address:** `172.29.15.255`
  * **First Usable Host IP:** `172.29.0.1`
  * **Last Usable Host IP:** `172.29.15.254`
