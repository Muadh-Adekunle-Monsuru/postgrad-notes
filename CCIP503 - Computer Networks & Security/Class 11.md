# CCIP503 Computer Networks & Security — Week 13: Internet Authentication Applications

**Institution:** Kadir Has University – Computer Engineering Department  
**Instructor:** Assist. Prof. Dr. İlktan AR  
**Date:** 21 Dec.  
**Agenda:** Kerberos | X.509 | Public-Key Infrastructure (PKI) | Wireless Security

---

## 0. Course Context & Duties

### Previous Week Review
* Focused on Internet Authentication Applications as part of Security Technology and Principles.
* **Key Duties:**
  * Review lecture notes via `learn.khas.edu.tr`.
  * Read **Chapter 22** from *Computer Security: Principles and Practice*.
  * Study **SSL and TLS** thoroughly.

---

## 1. Kerberos

### 1.1 Introduction to Kerberos
Organizations can use several approaches to secure networked servers and hosts:
* **One-time passwords:** Smart cards, synchronized password generators, etc.
* **Biometric systems:** Fingerprint, iris pattern, handwriting, keystroke patterns, etc.
* **Authentication software tied to a secure authentication server:** **Kerberos**.

**Key Facts:**
* Initially developed at **MIT**.
* The *de facto* standard for remote authentication and part of **Microsoft's Active Directory** service.
* Acts as a **trusted third-party authentication service**.
* Requires users to prove their identity for each service invoked and, optionally, requires servers to prove their identity to clients (mutual authentication).

### 1.2 The Kerberos Protocol & "The Trick"
Kerberos involves three main parties: **clients**, **application servers**, and a **Kerberos server** (often called the Key Distribution Center, or KDC). Instead of each application server storing all user passwords, a centralized **Authentication Server (AS)** holds a database of all client passwords and shares a unique secret key with each application server.

**The Security Challenge ("The Trick"):**
1. Sending a user's plaintext password over the network is insecure (an opponent could eavesdrop and reuse it).
2. Sending a plaintext validation message from Kerberos to a server is insecure (an opponent could impersonate the AS and send a false validation).

**The Solution:** Use **symmetric encryption** (originally **DES**, Data Encryption Standard) and a structured exchange of encrypted **tickets** and **authenticators**.

### 1.3 How Kerberos Works (6-Step Exchange)

| Frequency | Step | Action |
| :--- | :--- | :--- |
| **Once per user logon session** | **1. Request TGT** | User logs on to workstation and requests service on host. Client sends user's ID to the **AS** requesting a **Ticket-Granting Ticket (TGT)**. |
| | **2. AS Response** | AS verifies user's access rights in its database, creates a **TGT** and a **session key** (client/TGS). Results are encrypted using a key derived from the **user's password**. |
| **Once per type of service** | **3. Request Service Ticket** | Workstation prompts user for password to decrypt the incoming message. It then sends the **TGT** and an **authenticator** (user's name, network address, timestamp) to the **TGS**. |
| | **4. TGS Response** | TGS decrypts the ticket and authenticator, verifies the request, and creates a **service ticket** (plus a client/service session key) for the requested application server. |
| **Once per service session** | **5. Request Service** | Workstation sends the **service ticket** and a new **authenticator** to the host/application server. |
| | **6. Grant Access** | Host verifies that the ticket and authenticator match, then grants access. If **mutual authentication** is required, the server returns an authenticator (`timestamp + 1` encrypted with the session key). |

### 1.4 What Is Inside a Ticket?
A ticket is a set of credentials used by the client to apply for service, proving the AS has accepted the user. It contains:
* User's ID
* Server's ID
* Timestamp
* Lifetime (after which the ticket expires)
* A copy of the session key

**Important Security Notes:**
* The TGT is encrypted with a secret key known only to the **AS and TGS** (prevents alteration).
* The outer response message is re-encrypted with a key derived from the **user's password** (ensures only the legitimate user can recover it).
* Best security practice: place the Kerberos server on a **separate, isolated machine**.

### 1.5 AS vs. TGS Roles
Although logically distinct, the AS and TGS may run on the same KDC infrastructure. Application servers do **not** need to store all user passwords.
* **Authentication Server (AS):** Handles initial client authentication $\rightarrow$ issues **TGT + client/TGS session key**.
* **Ticket-Granting Server (TGS):** Accepts a valid TGT + request $\rightarrow$ issues **service ticket + client/service session key**.

### 1.6 Ticket vs. Authenticator
| Artifact | Issued By | Encrypted With / For | Contents & Purpose |
| :--- | :--- | :--- | :--- |
| **Ticket** | KDC | Secret key for TGS or service | Includes client, service, session key, times, flags. Valid during its lifetime period; does **not** alone prove a request is fresh. |
| **Authenticator** | Client | Session key | Includes freshness data (e.g., timestamp, network address, user name) for a **single specific request**. |

### 1.7 Kerberos Realms & Multiple Kerberos
A **realm** is a full-service Kerberos environment requiring:
1. All participating users are registered with the Kerberos server (user ID and password in database).
2. All participating servers are registered with the Kerberos server (shared secret key with each server).

**Cross-Realm Authentication (Realm A client $\rightarrow$ Realm B server):**
1. Client requests ticket for local TGS (from local AS).
2. Local AS returns ticket for local TGS.
3. Client requests ticket for **remote TGS** (from local TGS).
4. Local TGS returns ticket for remote TGS.
5. Client requests ticket for remote server (from remote TGS).
6. Remote TGS returns ticket for remote server.
7. Client requests remote service directly from the host/application server in Realm B.

### 1.8 Annotated Kerberos Exchange

| Message | Ticket | Authenticator | Explanation |
| :--- | :--- | :--- | :--- |
| **AS-REQ** | No | No | Client requests a Ticket-Granting Ticket (TGT) from the Authentication Server (AS). |
| **AS-REP** | Yes (TGT) | No | AS sends a TGT to the client. |
| **TGT** | Yes (It is a ticket) | No | Allows the client to request service tickets from the Ticket-Granting Server (TGS). |
| **TGS-REQ** | Yes (TGT) | Yes | Client sends its TGT and an authenticator to request a service ticket. |
| **TGS-REP** | Yes (Service Ticket) | No | TGS sends a service ticket to the client. |
| **AP-REQ** | Yes (Service Ticket) | Yes | Client sends the service ticket and an authenticator to the application server to request access. |
| **AP-REP** | No | No | Application server optionally sends a response for mutual authentication containing an encrypted timestamp ($\text{timestamp} + 1$). |

---

## 2. X.509 Certificates

### 2.1 What Is a Certificate?
* A digital certificate binds a **public key** to the **identity of the key's owner**, signed by a trusted third party.
* The trusted third party is typically a **Certificate Authority (CA)** (e.g., government agency, financial institution, telecom company).
* Users present their public key securely to the CA, receive a certificate, and can then freely publish or share it.

### 2.2 X.509 Standard & Applications
**X.509** (ITU-T standard) is the most widely accepted format for public-key certificates. It is used in:
* IP Security (**IPsec**)
* Secure Sockets Layer (**SSL**) / Transport Layer Security (**TLS**)
* Secure Electronic Transactions (**SET**)
* **S/MIME** (secure email)
* General eBusiness applications

### 2.3 Elements of an X.509 Certificate
* **Version 1:**
  * Version
  * Certificate serial number
  * Signature algorithm identifier (Algorithm + Parameters)
  * Issuer name
  * Period of validity (*Not before* / *Not after*)
  * Subject name
  * Subject's public-key info (Algorithms, Parameters, Key)
* **Version 2 (adds):**
  * Issuer unique identifier
  * Subject unique identifier
* **Version 3 (adds):**
  * Extensions (constraints, identifiers, intended uses)
* **All Versions (footer):**
  * Signature (Algorithms, Parameters, Encrypted value)

### 2.4 Validation Extensions (v3)
* **Subject Alternative Name (SAN):** Lists DNS names, IP addresses, or other identities bound to the cert.
* **Basic Constraints:** Indicates whether the subject is a CA and may specify maximum path length.
* **Key Usage / Extended Key Usage:** Restricts allowed cryptographic and application purposes.
* **Name Constraints, Policies, & Critical Extensions:** Impose additional certificate path validation rules.

### 2.5 CA vs. End-User Certificates
* **CA Certificate:** Used **only** to sign other certificates.
* **End-User (End-Entity) Certificate:** Used for:
  * Verifying server identity
  * Verifying client identity
  * Signing e-mail
  * Encrypting e-mail
  * Signing executable code

---

## 3. Public-Key Infrastructure (PKI)

### 3.1 Definition & Objective
Per **RFC 4949**, PKI is the set of hardware, software, people, policies, and procedures needed to:
* **Create, manage, store, distribute, and revoke** digital certificates based on asymmetric cryptography.
* **Principal Objective:** Enable secure, convenient, and efficient acquisition of public keys.

### 3.2 Trust Stores & Problems
* Verifying a certificate requires the signing CA's public key, forming a hierarchy up to a **Root CA**.
* Rather than a single universal root CA, modern X.509 PKI implementations ship with a large pre-installed list of trusted CAs and their public keys called a **trust store**.

**Key Problems with Current Trust Stores:**
1. Heavy reliance on end users to make informed decisions when certificate verification fails.
2. Flawed assumption that *all* CAs in the trust store are equally trusted, well-managed, and follow equivalent policies.
3. Different web browsers and operating systems maintain **different trust stores**.

### 3.3 Public Key Infrastructure X.509 (PKIX)
Developed by the **IETF PKIX working group** as a formal, generic model for certificate-based Internet architecture.

**PKIX Entities & Functions:**
* **End Entity:** User, server, or device for which the certificate is issued (also performs retrieval).
* **Certificate Authority (CA):** Issues and publishes certificates/CRLs; handles cross-certification with other CAs.
* **Registration Authority (RA):** Handles end-entity registration and certificate publication.
* **CRL Issuer:** Manages and publishes Certificate Revocation Lists (CRLs).
* **Certificate/CRL Repository:** Stores and distributes certificates and CRLs for retrieval by PKI users.

*Management workflows supported:* Registration, initialization, certification, key pair recovery, key pair update, and revocation request.

---

## 4. Wireless Security

### 4.1 Why Wireless Is Harder to Secure
Wireless networks introduce unique security risks beyond wired networks due to four key factors:
* **Channel:** Broadcast communications are far more susceptible to eavesdropping and jamming.
* **Mobility:** Devices are portable and move across locations, creating new exposure risks.
* **Resources:** Devices often have limited memory and processing power to counter threats.
* **Accessibility:** Devices (e.g., sensors, robots) may be left unattended in remote or hostile areas.

**Three Components of the Wireless Environment (Points of Attack):**
1. Endpoint (client device)
2. Wireless medium (radio link)
3. Access point (AP)

### 4.2 Wireless Network Threats
* **Accidental association:** Overlapping transmission ranges cause a user to unintentionally connect to a neighboring AP.
* **Malicious association:** Attacker sets up a device appearing to be a legitimate AP to steal credentials and penetrate a wired network.
* **Ad hoc networks:** Peer-to-peer networks lacking a central point of control.
* **Nontraditional networks:** Bluetooth, barcode readers, handheld PDAs vulnerable to eavesdropping and spoofing.
* **Identity theft (MAC spoofing):** Attacker eavesdrops to capture and impersonate a legitimate computer's MAC address.
* **Man-in-the-Middle (MitM) attacks**
* **Denial of Service (DoS)**
* **Network injection:** Targets exposed APs with unfiltered traffic (e.g., routing protocol or network management messages) affecting routers and switches.

### 4.3 Wireless Threat Landscape
* Wireless frames travel through an observable radio medium within range (even from outside a building).
* Attackers can listen, inject, replay, impersonate, jam, or exploit weak management/onboarding procedures.
* Attack surface includes client devices, APs, controllers, credentials, and back-end identity systems.

### 4.4 Passive vs. Active Wireless Attacks

| Type | Characteristics | Examples |
| :--- | :--- | :--- |
| **Passive** | Collects frames or metadata without altering communication. | Eavesdropping, traffic analysis, metadata observation, credential capture from weak protocols. |
| **Active** | Injects, modifies, impersonates, or disrupts wireless communication. | Rogue AP, evil twin, deauthentication, frame injection, replay, MitM, jamming. |

**Security Controls:**
* **Encryption** protects data confidentiality.
* **Authentication** verifies identities.
* **Protected Management Frames (PMF)**, **network monitoring**, and **RF monitoring** help detect and respond to active attacks.

### 4.5 Rogue APs and Evil Twins
* **Rogue AP:** An unauthorized access point connected to or operating near an organization's network.
* **Evil Twin:** An AP that imitates a legitimate SSID or network experience to lure clients (who often auto-connect due to remembered networks or weak onboarding checks).
* **Mitigations:**
  * Maintain an accurate AP inventory.
  * Deploy Wireless Intrusion Detection Systems (WIDS).
  * Enforce certificate validation.
  * Use secure client profiles.

---

## 5. Next Week (Week 14) Duties
* Topic: Wireless Network Security (continued) & Final Exam discussion.
* Review Week 13 lecture notes via `learn.khas.edu.tr`.
* Read **Chapters 23 and 24** from *Computer Security: Principles and Practice*.
* Study **Kerberos** and **Wireless Network Threats** thoroughly!