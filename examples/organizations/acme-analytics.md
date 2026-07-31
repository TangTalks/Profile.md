---
type: Organization
title: Acme Analytics
profile:
  id: org_acme
  status: established
  confidence: 0.77
  sources:
  - clearbit
  - salesforce
  - graph
  - llm:claude
  - system
  attributes:
    domain:
      value: acme-analytics.com
      source: salesforce
      assertion_type: observed
      valid_from: '2024-01-01'
      recorded_at: '2024-06-01T10:00:00Z'
      confidence: 1.0
      selected_by: 'default: most_recent_valid'
    employee_count:
      value: 320
      source: clearbit
      assertion_type: observed
      valid_from: '2026-02-01'
      recorded_at: '2026-02-03T00:00:00Z'
      confidence: 0.7
      selected_by: 'default: most_recent_valid'
    hq_location:
      value: San Francisco, CA
      source: clearbit
      assertion_type: observed
      valid_from: '2024-01-01'
      recorded_at: '2024-06-05T00:00:00Z'
      confidence: 0.8
      selected_by: 'default: most_recent_valid'
    industry:
      value: Fintech
      source: clearbit
      assertion_type: observed
      valid_from: '2024-01-01'
      recorded_at: '2024-06-05T00:00:00Z'
      confidence: 0.85
      selected_by: 'default: most_recent_valid'
    revenue_band:
      value: $50M-$100M
      source: clearbit
      assertion_type: inferred
      valid_from: '2026-01-01'
      recorded_at: '2026-02-03T00:00:00Z'
      confidence: 0.5
      selected_by: 'default: most_recent_valid'
  updated_at: '2026-07-05T00:00:00Z'
  spec: '0.1'
---

# Acme Analytics

Acme Analytics is a ~320-person fintech company (HQ San Francisco) and the account behind the open H2 expansion opportunity. Revenue band is vendor-inferred and low confidence; headcount is the freshest firmographic (Clearbit, Feb 2026).

## Key facts

| Field | Value | Source |
|---|---|---|
| domain | acme-analytics.com | salesforce |
| industry | Fintech | clearbit |
| employee_count | 320 | clearbit |
| hq_location | San Francisco, CA | clearbit |
| revenue_band | $50M-$100M | clearbit |

## Relationships

- in_industry [[industries/fintech]]

## Timeline

- [2026-07-05] graph: rel.in_industry = [[industries/fintech]]
- [2026-07-05] system: status = established
- [2026-02-03] clearbit: employee_count = 320
- [2026-02-03] clearbit: revenue_band = $50M-$100M
- [2024-06-05] clearbit: industry = Fintech
- [2024-06-05] clearbit: hq_location = San Francisco, CA
- [2024-06-01] salesforce: name = Acme Analytics
- [2024-06-01] salesforce: domain = acme-analytics.com
