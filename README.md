# HNG Anomaly Detection System

This project is a real-time anomaly detection system that monitors web traffic, detects abnormal behavior, blocks malicious IPs, and provides live visibility.

---

##  Features

- Sliding window request tracking
- Dynamic baseline (mean & std)
- Z-score anomaly detection
- Automatic IP blocking (iptables)
- Auto-unban scheduling
- Slack notifications
- Live dashboard
- Audit loggin 
- Baseline graph visualization

---

## How It Works

### Sliding Window
The system stores recent requests in a time-based window using deques.
Old entries are removed continuously, allowing real-time request rate calculation.

---

### Baseline
The baseline models normal traffic behavior using:
- Mean request rate
- Standard deviation

It updates periodically to adapt to traffic changes.

---

### Detection
The system calculates:

z = (current_rate - mean) / std

If the value exceeds a threshold, it is flagged as an anomaly.

---

### Blocking
When malicious activity is detected:
- The IP is blocked using iptables
- The action is logged
- A Slack alert is sent

---

##  Screenshots

### Tool Running
Tool

### Slack Ban
Ban

### Slack Unban
Unban

### Global Alert
Global

### IPTables
IPTables

### Audit Logs
Logs

### Baseline Graph
Graph

---

##Architecture

Architecture
