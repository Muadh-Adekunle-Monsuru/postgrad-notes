# CCIP503: Computer Networks & Security — Week 12 Summary
**Date:** December 14  

---


### 0.3 Most Difficult Exam Question: Fixed Subnetting
**Problem Statement:**  
A device with the IPv4 address `172.29.12.25` resides in one of 14 subnets within a university network using fixed subnetting (no VLSM) and private IPv4 address ranges.

**Step-by-Step Solution:**
1. **Identify Class:** $172_{10} = 10101100_2$. Since it starts with $10_2$ (range 128–191), it is a **Class B** address.
2. **Default Split:** 16 bits for the Network portion, 16 bits for the Host portion.
3. **Borrow Bits for Subnets:** To create 14 usable subnets, borrow 4 bits from the host portion:
   $$2^4 - 2 = 14 \text{ subnets}$$
4. **Subnet Bits Range:** `0000` to `1101` (14 subnets total).

| Subnet ID | Network Address | Broadcast Address | First Usable Host IP | Last Usable Host IP |
| :--- | :--- | :--- | :--- | :--- |
| 0 | `172.29.0.0` | `172.29.15.255` | `172.29.0.1` | `172.29.15.254` |
| 1 | `172.29.16.0` | `172.29.31.255` | `172.29.16.1` | `172.29.31.254` |
| 2 | `172.29.32.0` | `172.29.47.255` | `172.29.32.1` | `172.29.47.254` |
| 3 | `172.29.48.0` | `172.29.63.255` | `172.29.48.1` | `172.29.63.254` |
| 4 | `172.29.64.0` | `172.29.79.255` | `172.29.64.1` | `172.29.79.254` |
| 5 | `172.29.80.0` | `172.29.95.255` | `172.29.80.1` | `172.29.95.254` |
| 6 | `172.29.96.0` | `172.29.111.255` | `172.29.96.1` | `172.29.111.254` |
| 7 | `172.29.112.0` | `172.29.127.255` | `172.29.112.1` | `172.29.127.254` |
| 8 | `172.29.128.0` | `172.29.143.255` | `172.29.128.1` | `172.29.143.254` |
| 9 | `172.29.144.0` | `172.29.159.255` | `172.29.144.1` | `172.29.159.254` |
| 10 | `172.29.160.0` | `172.29.175.255` | `172.29.160.1` | `172.29.175.254` |
| 11 | `172.29.176.0` | `172.29.191.255` | `172.29.176.1` | `172.29.191.254` |
| 12 | `172.29.192.0` | `172.29.207.255` | `172.29.192.1` | `172.29.207.254` |
| 13 | `172.29.208.0` | `172.29.223.255` | `172.29.208.1` | `172.29.223.254` |

---

## 1. S/MIME (Secure/Multipurpose Internet Mail Extension)

### 1.1 MIME (Multipurpose Internet Email Extension)
* An extension to **RFC 822** (Internet mail format) allowing email to carry non-ASCII text and multimedia content.
* **Layers:** `Message headers` → `MIME body-part metadata` → `Transfer encoding` → `SMTP transport`.
* **Key Headers:**
  * `Content-Type`: Tells the recipient how to interpret a body part.
  * `Content-Transfer-Encoding`: Maps binary data to a transport-safe representation (e.g., Base64, quoted-printable). *Note: These are encodings for compatibility, NOT encryption.*
* **Security Limitation:** MIME itself provides **no** confidentiality, integrity, or sender authentication. Malformed MIME can cause display ambiguity in the receiving Mail User Agent (MUA).

### 1.2 Why S/MIME?
* Emails traverse multiple mail servers and are stored in multiple mailboxes; single-hop SMTP transport encryption does not guarantee end-to-end confidentiality.
* S/MIME is built into most modern email clients and interoperates using **public-key certificates** and **CMS (Cryptographic Message Syntax)** objects.
* Recipients need a certificate/private key to decrypt; verifiers need the signer's public key and a trusted certificate path.

### 1.3 Four S/MIME Message Forms (Functions)
1. **SignedData:** Message content + digital signature. Provides **integrity + signer authentication** (does not hide the message body).
2. **EnvelopedData:** Content encrypted with a content-encryption key (CEK), which is encrypted for each recipient. Provides **confidentiality** (encryption alone does not identify the sender).
3. **Clear-signed:** Content remains readable without S/MIME software, with a detached signature verifiable by capable clients.
4. **Signed-and-enveloped:** Signed content is then encrypted, combining **origin authentication + confidentiality**.

### 1.4 Cryptographic Workflows
#### Sender-Side (Signing & Encrypting)
1. Compute a cryptographic hash of the signed content (e.g., SHA-256).
2. Sign the digest using the **sender's private key** (e.g., RSA/SHA-256).
3. Package the content, signature, and signer certificate info.
4. Generate a fresh one-time **Content-Encryption Key (CEK)** and encrypt the signed package using a symmetric algorithm (e.g., AES-128/CBC).
5. Encrypt the CEK separately for each recipient using the **recipient's public key** (e.g., RSA).

#### Recipient-Side (Decrypting & Verifying)
1. Decrypt the encrypted CEK using the **recipient's private key**.
2. Use the recovered CEK to decrypt the message and signature (e.g., AES-128/CBC).
3. Verify the digital signature using the **sender's public key** (e.g., RSA/SHA-256), elvalidating the certificate path and comparing the recomputed digest.

### 1.5 Sign-then-Encrypt vs. Encrypt-then-Sign
* **Sign → Encrypt (Common S/MIME Pattern):** Signature is placed inside the encrypted envelope. Recipient decrypts first, then verifies. Reveals signer identity only to intended recipients.
* **Encrypt → Sign:** Outer signature may be visible to intermediaries; privacy and semantics differ.

### 1.6 Quick Reference: Whose Key is Used?
* **Sign:** Sender's Private Key
* **Verify:** Sender's Public Key
* **Encrypt:** Receiver's Public Key
* **Decrypt:** Receiver's Private Key

---

## 2. DomainKeys Identified Mail (DKIM)

### 2.1 Overview & Purpose
* A specification for cryptographically signing email messages, allowing a **signing domain** to claim responsibility for a message in the mail stream.
* Transparent to the end user (not implemented in client MUAs).
* **Important Limitation:** DKIM supports the claim that the *signing domain* took responsibility for the signed material, but does **not** by itself prove that the visible author is the actual person who sent the message.

### 2.2 Internet Mail Architecture
* **MUA (Message User Agent):** User-facing mail client (composes/reads mail).
* **MSA (Mail Submission Agent):** Accepts submitted mail via ESMTP and applies submission policy.
* **MTA (Message Transfer Agent):** Relays messages between mail systems using SMTP.
* **MDA (Mail Delivery Agent) / MS (Message Store):** Delivers and stores mail for retrieval (IMAP, POP, local) by the recipient's MUA.

### 2.3 How DKIM Works
1. **Outbound Signing:** An outbound MTA/MSA in the Mail Origination Network signs selected headers and a canonicalized body hash using the **domain's private key**.
2. **Header Attachment:** Adds a `DKIM-Signature` header to the message.
3. **DNS Lookup:** The receiving MTA/MDA (in the Mail Delivery Network) queries DNS at `selector._domainkey.<domain>` to retrieve the signer domain's **public key**.
4. **Verification:** The verifier checks the signature. Mail claiming to come from a domain without a valid signature fails authentication and can be rejected.

---

## 3. SSL and TLS

### 3.1 Introduction & Security Services
* **SSL (Secure Sockets Layer)** has been largely supplanted by **TLS (Transport Layer Security)** (e.g., RFC 4346 for TLS 1.1; **TLS 1.3** is the current baseline for new designs, with TLS 1.2 remaining for interoperability).
* Operates as a general-purpose service over a reliable byte-stream transport (**TCP**).
* **Security Provided:**
  * **Authentication:** Server is authenticated; client authentication is optional.
  * **Confidentiality:** Traffic keys encrypt application records after the handshake.
  * **Integrity:** Authenticated encryption detects unauthorized modifications.
* **Limitation:** Does not hide traffic metadata (endpoints, timing, traffic volume) and is not an application security policy by itself.

### 3.2 TLS Architecture
Two layers of protocols sit on top of TCP/IP:
* **Lower Layer:** **Record Protocol** (provides basic security services to higher-layer protocols).
* **Upper Layer:**
  * Management protocols: **Handshake Protocol**, **Change Cipher Spec Protocol**, **Alert Protocol**, **Heartbeat Protocol**.
  * Application data: e.g., **HTTP**.

#### Key Concepts
* **TLS Connection:** A peer-to-peer transport relationship providing a suitable type of service.
* **TLS Session:** An association between a client and a server created by the Handshake Protocol. Defines a set of cryptographic security parameters shared among multiple connections.

### 3.3 The TLS Protocols

#### 1. Record Protocol
Provides **Confidentiality** (symmetric encryption via shared secret key) and **Message Integrity** (Message Authentication Code / MAC).
* **Pipeline:** `Application data` → `Fragment` → `Compress` → `Add MAC` → `Encrypt` → `Prepend TLS record header` → Transmit in TCP segment.

#### 2. Change Cipher Spec Protocol
* Consists of a single-byte message with value `1`.
* Signals that previously negotiated security parameters should become active (moves the *pending* security state to the *current* security state).

#### 3. Alert Protocol
* Notifies the peer about TLS errors and connection status using a **2-byte message**:
  * **Byte 1 (Level):** `Warning = 1` (non-fatal, e.g., `close_notify`) or `Fatal = 2` (serious error that immediately terminates the connection, e.g., `bad_record_mac`).
  * **Byte 2 (Description):** Specific error or alert type.

#### 4. Handshake Protocol
The most complex part of TLS; used before any application data is transmitted to authenticate peers and negotiate cipher suites, MAC algorithms, and cryptographic keys.

* **Phase 1 (Capabilities):** Client sends `client_hello`; Server responds with `server_hello`. Establishes protocol version, session ID, cipher suite, compression method, and initial random numbers.
* **Phase 2 (Server Auth & Key Exchange):** Server sends `certificate` *(optional)*, `server_key_exchange` *(optional)*, `certificate_request` *(optional)*, and `server_hello_done`.
* **Phase 3 (Client Auth & Key Exchange):** Client sends `certificate` *(if requested)*, `client_key_exchange`, and `certificate_verify` *(optional)*.
* **Phase 4 (Finalize):** Both sides exchange `change_cipher_spec` and `finished` messages to switch to the new security state and complete the handshake.

#### 5. Heartbeat Protocol & Heartbleed Vulnerability
* **Heartbeat Protocol:** Periodic signal (`heartbeat_request` / `heartbeat_response`) verifying the peer is still alive and preventing firewalls from closing idle TCP connections.
* **Heartbleed (2014):**
  * A critical vulnerability in **OpenSSL's** implementation of the TLS Heartbeat Extension caused by improper memory boundary checking.
  * Attackers sent a small message with a forged/incorrect payload length; vulnerable servers returned up to **64 KB** of extra server memory per request.
  * Exposed sensitive data including passwords, session data, and private keys. Fixed by patching OpenSSL.

---

## 4. HTTPS & Web Security Threats

### 4.1 HTTPS (HTTP over SSL/TLS)
* Encrypts web communication between a browser and a web server, specifically protecting:
  1. URL of the requested document
  2. Contents of the document
  3. Contents of browser forms
  4. Cookies (both directions)
  5. Contents of the HTTP header
* **Ports & Transport:**
  * **HTTP/1.1 & HTTP/2 over TLS:** Default port **TCP 443**.
  * **HTTP/3:** Uses **QUIC** over **UDP**.

### 4.2 QUIC (Quick UDP Internet Connections)
* Does **not** use TCP, thus bypassing the TCP Three-Way Handshake.
* Integrates **TLS 1.3** directly into its connection establishment process for authentication, key exchange, encryption, and data integrity.

### 4.3 Connection Initiation & Closure
* **Initiation:** The HTTP client acts as the TLS client, connects on the appropriate port, sends `ClientHello`, finishes the TLS handshake, and then sends HTTP requests as TLS application data.
* **Closure:**
  * HTTP level: `Connection: close` header.
  * TLS level: Both sides must send a `close_notify` alert via the Alert Protocol before closing TCP.
  * **Security Warning:** An unannounced TCP closure could indicate an attack, so the HTTPS client should issue a security warning.

### 4.4 How SSL/TLS Counters Web Security Threats

| Threat | Description | Countered by SSL/TLS Feature? | How It Works |
| :--- | :--- | :--- | :--- |
| **Man-in-the-Middle (MITM)** | Attacker intercepts key exchange and impersonates server/client. | **Yes:** Server Authentication | Uses digital certificates and signatures verified via a trusted Certificate Authority (CA). |
| **Password Sniffing** | Eavesdropping passwords in plaintext HTTP traffic. | **Yes:** Encryption (Confidentiality) | Application data (including passwords) is encrypted before transmission. |
| **IP Spoofing** | Forged IP addresses trick a host into accepting bogus data. | **Yes:** Message Auth & Integrity | Uses MACs (older) or AEAD (modern TLS) with negotiated secret keys; forged IPs cannot produce valid records. |
| **IP Hijacking** | Disrupting an active connection to take one host's place. | **Yes:** Integrity & Authentication | Each record is cryptographically authenticated; attackers cannot inject/modify records without the keys. |
| **SYN Flooding** | Repeated TCP SYN requests without completing the handshake, exhausting half-open connection slots. | **No:** None | Occurs at the TCP transport layer. TLS runs *above* TCP and only starts *after* TCP is established. |

---

## 5. Next Week & Study Duties
* **Next Topic:** Internet Authentication Applications (Security Technology and Principles).
* **Assigned Duties:**
  * Review Week 12 lecture notes via `learn.khas.edu.tr`.
  * Read **Chapter 22** from *Computer Security: Principles and Practice*.
  * Study **SSL and TLS** thoroughly!