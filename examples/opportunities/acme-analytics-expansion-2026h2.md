---
type: Opportunity
title: Acme Analytics - Expansion 2026 H2
profile:
  id: opp_acme
  status: established
  confidence: 0.8
  sources:
  - salesforce
  - human:sam
  - llm:claude
  - system
  attributes:
    account:
      value: Acme Analytics
      source: salesforce
      assertion_type: observed
      valid_from: '2026-05-10'
      recorded_at: '2026-05-10T09:00:00Z'
      selected_by: 'default: most_recent_valid'
    amount:
      value: 135000
      source: human:sam
      assertion_type: human
      valid_from: '2026-06-25'
      recorded_at: '2026-06-25T17:00:00Z'
      selected_by: 'rule: prefer assertion_type=human; most_recent_valid'
    close_date:
      value: '2026-09-30'
      source: salesforce
      assertion_type: observed
      valid_from: '2026-06-20'
      recorded_at: '2026-06-20T14:30:00Z'
      confidence: 0.7
      selected_by: 'default: most_recent_valid'
    owner:
      value: Sam Taylor
      source: human:sam
      assertion_type: human
      valid_from: '2026-05-10'
      recorded_at: '2026-05-10T09:00:00Z'
      selected_by: 'default: most_recent_valid'
    stage:
      value: Proposal
      source: salesforce
      assertion_type: observed
      valid_from: '2026-06-20'
      recorded_at: '2026-06-20T14:30:00Z'
      confidence: 0.9
      selected_by: 'rule: prefer source=salesforce; most_recent_recorded'
  updated_at: '2026-07-05T00:00:00Z'
  spec: '0.1'
---

# Acme Analytics - Expansion 2026 H2

Open expansion opportunity at Acme Analytics, in Proposal since 20 Jun 2026, closing 30 Sep. Amount was manually revised up to $135K at the June QBR (Salesforce still shows $120K, now superseded for display). Jane Rivera is the champion.

## Key facts

| Field | Value | Source |
|---|---|---|
| stage | Proposal | salesforce |
| amount | 135000 | human:sam |
| close_date | 2026-09-30 | salesforce |
| account | Acme Analytics | salesforce |
| owner | Sam Taylor | human:sam |

## Relationships

- account_of [[organizations/acme-analytics]]
- contact_on [[people/jane-rivera]]

## Timeline

- [2026-07-05] system: status = established
- [2026-06-25] human:sam: amount = 135000
- [2026-06-20] salesforce: stage = Proposal
- [2026-06-20] salesforce: amount = 120000
- [2026-06-20] salesforce: close_date = 2026-09-30
- [2026-05-10] salesforce: name = Acme Analytics - Expansion 2026 H2
- [2026-05-10] salesforce: stage = Discovery
- [2026-05-10] salesforce: account = Acme Analytics
- [2026-05-10] human:sam: owner = Sam Taylor
- [2026-05-10] salesforce: rel.account_of = [[organizations/acme-analytics]]
- [2026-05-10] salesforce: rel.contact_on = [[people/jane-rivera]]
