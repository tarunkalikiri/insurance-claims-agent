Autonomous Insurance Claims Processing Agent

Overview:
This lightweight agent extracts key fields from FNOL documents, identifies missing fields, and routes claims based on business rules.

Features:
- Field extraction using regex
- Missing field detection
- Rule-based claim routing
- JSON output

Test Files:
- fnol.txt (normal claim)
- fnol_fraud.txt (fraud detection)
- fnol_missing.txt (missing fields case)

How to Run:
python agent.py
