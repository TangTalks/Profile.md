---
type: Person
title: Jane Rivera
profile:
  id: per_jane
  identity:
    emails:
    - jane@acme-analytics.com
    aliases:
    - J. Rivera
  status: established
  confidence: 0.838
  sources:
  - salesforce
  - gmail
  - clearbit
  - linkedin
  - llm:claude
  - system
  attributes:
    alias:
      value: J. Rivera
      source: gmail
      assertion_type: observed
      valid_from: '2024-06-01'
      recorded_at: '2024-06-02T08:15:00Z'
      selected_by: 'default: most_recent_valid'
    email:
      value: jane@acme-analytics.com
      source: gmail
      assertion_type: observed
      valid_from: '2024-06-01'
      recorded_at: '2024-06-02T08:15:00Z'
      confidence: 0.98
      selected_by: 'rule: require assertion_type=[''observed'', ''human'']; most_recent_valid'
    employment.company:
      value: Acme Analytics
      source: salesforce
      assertion_type: observed
      valid_from: '2024-06-01'
      recorded_at: '2024-06-01T10:00:00Z'
      confidence: 0.95
      selected_by: 'default: most_recent_valid'
    job_title:
      value: VP, Data Platform
      source: linkedin
      assertion_type: observed
      valid_from: '2026-03-01'
      recorded_at: '2026-03-04T12:00:00Z'
      confidence: 0.9
      selected_by: 'rule: prefer source=linkedin; most_recent_valid'
    location:
      value: San Francisco, CA
      source: clearbit
      assertion_type: observed
      valid_from: '2024-06-01'
      recorded_at: '2024-06-05T00:00:00Z'
      confidence: 0.7
      selected_by: 'default: most_recent_valid'
    phone:
      value: +1-415-555-0142
      source: clearbit
      assertion_type: observed
      valid_from: '2024-06-01'
      recorded_at: '2024-06-05T00:00:00Z'
      confidence: 0.6
      selected_by: 'rule: require assertion_type=[''observed'', ''human'']; most_recent_valid'
    seniority:
      value: VP
      source: linkedin
      assertion_type: observed
      valid_from: '2026-03-01'
      recorded_at: '2026-03-04T12:00:00Z'
      confidence: 0.9
      selected_by: 'default: most_recent_valid'
  updated_at: '2026-07-05T00:00:00Z'
  spec: '0.1'
---

# Jane Rivera

Jane Rivera is VP of Data Platform at Acme Analytics and the economic champion on the open H2 expansion opportunity. She stepped into the VP role in March 2026 (previously Director, Data Engineering per Clearbit). Her Acme email is the highest-confidence contact path; the phone number is vendor-sourced and lower confidence.

## Key facts

| Field | Value | Source |
|---|---|---|
| job_title | VP, Data Platform | linkedin |
| seniority | VP | linkedin |
| email | jane@acme-analytics.com | gmail |
| phone | +1-415-555-0142 | clearbit |
| employment.company | Acme Analytics | salesforce |
| location | San Francisco, CA | clearbit |

## Relationships

- works_at [[organizations/acme-analytics]]
- champion_of [[opportunities/acme-analytics-expansion-2026h2]]

## Timeline

- [2026-07-05] system: status = established
- [2026-05-10] salesforce: rel.champion_of = [[opportunities/acme-analytics-expansion-2026h2]]
- [2026-03-04] linkedin: job_title = VP, Data Platform
- [2026-03-04] linkedin: seniority = VP
- [2024-06-05] clearbit: job_title = Director, Data Engineering
- [2024-06-05] clearbit: phone = +1-415-555-0142
- [2024-06-05] clearbit: location = San Francisco, CA
- [2024-06-02] gmail: alias = J. Rivera
- [2024-06-02] gmail: email = jane@acme-analytics.com
- [2024-06-01] salesforce: name = Jane Rivera
- [2024-06-01] salesforce: employment.company = Acme Analytics
- [2024-06-01] salesforce: rel.works_at = [[organizations/acme-analytics]]
