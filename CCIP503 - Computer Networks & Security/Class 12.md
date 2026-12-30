# CCIP503: Computer Networks & Security — Week 14: Wireless Network Security

* **Institution:** Kadir Has University – Computer Engineering Department
* **Instructor:** Assist. Prof. Dr. İlktan AR
* **Date:** December 28, 2026

---

## Course Outline & Administrative Details

### Course Schedule
| Week | Date | Topic |
| :--- | :--- | :--- |
| 1 | 28 Sept. | Computer Networks and the Internet |
| 2 | 5 Oct. | Computer Networks and the Internet |
| 3 | 12 Oct. | Application Layer |
| 4 | 26 Oct. | Application Layer |
| 5 | 2 Nov. | Transport Layer, Wireshark usage and examples |
| 6 | 9 Nov. | First Midterm Exam (15:00–17:00, Balat Salon & PC.Lab3) |
| 7 | 16 Nov. | Transport Layer |
| 8 | 23 Nov. | The Network Layer: Data Plane, Wireshark usage and examples |
| 9 | 30 Nov. | The Network Layer: Control Plane |
| 10 | 30 Nov. | The Link Layer and Local Area Networks |
| 11 | 7 Dec. | Second Midterm Exam (15:00–17:00, Balat Salon & PC.Lab3) |
| 12 | 14 Dec. | Internet Security Protocols |
| 13 | 21 Dec. | Internet Authentication Applications |
| 14 | 28 Dec. | Wireless Network Security, Talk for Final Exam |
| FN | 6 Jan. | Final Exam (15:00–17:00, B-409) |

### Previous Week Recap & Student Duties
* Continuation of **Wireless Network Security** (Security Technology and Principles).
* Review the lecture notes via **learn.khas.edu.tr**.
* Read **Chapters 23 and 24** from *Computer Security: Principles and Practice*.
* Study **Kerberos** and **Wireless Network Threats** thoroughly.

### Week 14 Agenda
1. Wireless Security Measures
2. Mobile Device Security
3. Final Exam

---

## 1. Wireless Security Measures

Wireless security measures can be grouped into three primary areas:
1. **Wireless transmissions**
2. **Wireless access points (APs)**
3. **Wireless networks** (consisting of wireless routers and endpoints)

### 1.2 Securing Wireless Transmissions
* **Principal Threats:**
  * Eavesdropping
  * Altering or inserting messages
  * Disruption
* **Signal-Hiding Techniques:**
  * Turn off Service Set Identifier (**SSID**) broadcasting on wireless APs.
  * Assign cryptic names to SSIDs (e.g., `X7K29`, `N3T_84Q`, `A9F2XZ` instead of descriptive names like `Accounting_WiFi`).
  * Reduce signal strength to the lowest level that still provides the requisite coverage.
  * Locate wireless APs in the **interior of the building**, away from windows and exterior walls.
  * Use **directional antennas** (focused beam coverage rather than $360^\circ$ omni-directional antennas) and **signal-shielding techniques** (e.g., RF-shielded enclosures/rooms).
* **Encryption:**
  * Encrypting all wireless transmissions is effective against eavesdropping to the extent that the **encryption keys are secured**.

### 1.3 Securing Wireless Access Points
* **Main Threat:** Unauthorized access to the network.
* **Principal Approach:** The **IEEE 802.1X** standard for port-based network access control.
* **Architecture & Flow (IEEE 802.1X):**
  1. **Supplicant $\leftrightarrow$ Authenticator:** The client device (Supplicant) communicates with the Authenticator (AP/switch) using **EAPOL** (*EAP over LAN*) carrying **EAP** (*Extensible Authentication Protocol*) messages.
  2. **Authenticator $\leftrightarrow$ Authentication Server:** The Authenticator relays EAP messages to the Authentication Server over **RADIUS / Diameter**.
  3. **Access Granted:** Once authenticated, the Supplicant is granted access to the **Internet or other LAN resources**.

### 1.4 Securing Wireless Networks (Best Practices)
1. **Use encryption:** Wireless routers are typically equipped with built-in encryption mechanisms.
2. **Protect endpoints:** Use anti-virus and anti-spyware software, and a firewall for endpoints.
3. **Turn off identifier broadcasting:** Disable SSID broadcast.
4. **Change the default identifier:** Rename the router's SSID from the factory default.
5. **Change the default admin password:** Replace the router's pre-set password for administration.
6. **Use MAC address filtering:** Allow only specific computers to access the wireless network by configuring the router to communicate only with approved MAC addresses.

---

## 2. Mobile Device Security

### 2.1 The Mobile Computing Device & Organizational Networks
Modern organizational networks must accommodate several major shifts, all centered around the **mobile computing device**:
* **Growing use of new devices:** Significant growth in employees' use of mobile devices.
* **Cloud-based applications:** Applications no longer run solely on physical servers in corporate data centers.
* **De-perimeterization:** A multitude of network perimeters now exist around devices, applications, users, and data.
* **External business requirements:** Enterprises must provide guests, third-party contractors, and business partners with network access using various devices from multiple locations.

### 2.2 – 2.4 Seven Major Security Threats for Mobile Devices
1. **Lack of Physical Security Controls:** Security policy must assume any mobile device may be stolen or accessed by a malicious party to gain access to organizational resources or recover sensitive data.
2. **Use of Untrusted Mobile Devices:** Beyond company-issued/controlled devices, virtually all employees carry personal smartphones and/or tablets. Organizations must assume these personal devices are not trustworthy.
3. **Use of Untrusted Networks:** Traffic traversing an off-premises segment is susceptible to eavesdropping or man-in-the-middle (MitM) attacks.
4. **Use of Untrusted Applications:** Obvious risk of installing malicious software.
5. **Interaction with Other Systems:** Unless an organization controls all devices involved in synchronization, there is considerable risk of corporate data being stored in an unsecured location (e.g., synchronization tools, cloud-based storage).
6. **Use of Untrusted Content:** For example, a **QR code** translates to a URL; a malicious QR code can direct the mobile device to malicious websites.
7. **Use of Location Services:** An attacker can exploit location information to determine where the device and user are located.

### 2.5 Mobile Device Security Strategy (Overview)
A comprehensive strategy falls into three categories:
1. **Device Security:** Mobile device is configured with security mechanisms and parameters via a **mobile device configuration server** to conform to organization security policy.
2. **Client/Server Traffic Security:** Traffic is encrypted using **SSL** or an **IPsec VPN tunnel**.
3. **Barrier Security:**
   * A **firewall** limits the scope of data and application access (protecting the application/database server).
   * An **authentication/access control server** uses authentication and access control protocols to verify both the device and user and establish access limits.

### 2.6 Device Security & BYOD
Many organizations find it convenient or necessary to adopt a **Bring-Your-Own-Device (BYOD)** policy. Key device security controls include:
* Enable **auto-lock**.
* Enable **password or PIN protection**.
* Avoid using **auto-complete** features.
* Enable **remote wipe** (and remote lock for lost devices).
* Ensure **SSL protection** is enabled, if available.
* Prohibit storage of **sensitive data** on the mobile device, or ensure it is **encrypted**.
* **Train personnel** and **disable camera use** on corporate mobile devices.
* Keep all **software** (OS, apps, etc.) up to date.
* Implement **whitelisting** to prohibit installation of all unapproved applications.

### 2.7 Traffic Security & Barrier Security
* **Traffic Security:**
  * Encrypt all traffic and transmit via secure means (such as **SSL** or **IPv6**).
  * Configure **Virtual Private Networks (VPNs)** between the mobile device and the organization's network.
  * Use a **two-layer authentication mechanism**: first authenticate the **device**, then authenticate the **user** of the device.
* **Barrier Security:**
  * Deploy network security mechanisms—**firewall, IDS, and IPS**—with **tighter rules for mobile device traffic** to protect the network from unauthorized access.

---

## 3. Final Exam Information

* **Date:** January 6, 2027
* **Time:** 15:00 – 16:10 *(Note: The course outline table lists 15:00–17:00, while the dedicated Final Exam slide specifies 15:00–16:10.)*
* **Location:** B-409
* **Weight:** **50%** of the overall course grade
* **Format (6–7 questions total):**
  * **3 calculation-based questions** requiring numerical solutions.
  * **3–4 theoretical questions** requiring explanations, covering the topics discussed during the **last three weeks** (Weeks 12–14, including this week).
* **Policy:** Do **not** request a make-up exam.