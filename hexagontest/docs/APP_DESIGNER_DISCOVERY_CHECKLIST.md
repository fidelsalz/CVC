# App Designer: Critical Facts for Architecture

**Document Created:** 2025-10-28
**Audience:** Application Designer
**Purpose:** Facts you must discover before any architecture decisions
**Constraint:** 5 paragraphs max, high-level only

---

## 1. Business Capabilities: What Does This System Actually Do?

Define the core business capabilities your system must provide. This is NOT about technology—it's about what the business needs. For your meter reading system: "Receive readings from meters, validate them, store them, detect anomalies, export historical data." Each capability becomes a port. If you don't understand what business needs to happen, you can't design ports. Architecture flows from capabilities, not the reverse. Get this wrong, and you redesign everything later. Get this right, ports last for years while technology changes.

---

## 2. Data Flow: What Enters and What Leaves?

Map all data flowing into and out of your system. **Inbound:** What format do meter readings arrive in? One at a time or batches? Continuous stream or scheduled uploads? Who/what sends them? **Outbound:** What reports must you generate? Who needs them? How often? What notifications must the system send? When and how? This determines your inbound and outbound ports. A CSV batch upload needs different architecture than continuous MQTT streaming. A dashboard needing 1-second fresh data needs different persistence than a compliance archive.

---

## 3. Scale Tiers: When Do You Need to Scale?

Don't guess. Define realistic scales: **Tier 1 (launch):** How many meters at day one? (10? 100? 1000?) **Tier 2 (6 months):** Expected growth? **Tier 3 (2 years):** Should you design for this now or accept redesign? Example: "Start with 100 meters, grow to 5000 in year one, might hit 50000 in year 3." This determines port design. An async port today lets you swap PostgreSQL for TimescaleDB later. A sync port locks you in. Choose async design if any future tier needs concurrency. If you'll always be <100 meters, sync is acceptable.

---

## 4. External System Dependencies: What Must You Connect To?

List all systems you must integrate with. **Inbound sources:** Which databases, APIs, message brokers, file systems, IoT protocols? **Outbound destinations:** Which notification services (email, SMS, Slack), reporting tools (dashboards, BI platforms), external APIs? Example: "Meters send via MQTT, we must persist to PostgreSQL, notify via email on anomalies, export to Kafka for downstream systems." Each unique external system is an adapter opportunity. You don't design for all at once—but knowing what's coming prevents rearchitecting ports.

---

## 5. Constraints and Non-Functional Requirements: What Are the Hard Rules?

Define the hard constraints that affect architecture. **Performance:** What's acceptable latency? (100ms? 1s? 1 minute?) What's target throughput? (10 readings/sec? 1000/sec? 100000/sec?) **Reliability:** Can you lose data? (Zero tolerance = sync writes, eventual consistency = async queues.) What's acceptable downtime? (24/7 critical = distributed, batch process = scheduled maintenance OK.) **Compliance:** Legal requirements? (Data retention periods, audit trails, encryption?) **Technology:** Existing systems to integrate with? Preferred languages/databases? These constraints kill certain architecture choices early. Knowing them prevents designing a real-time system when batch processing is fine, or vice versa.

---

**Next Step:** Answer these 5 questions in detail, then we design ports with confidence.
