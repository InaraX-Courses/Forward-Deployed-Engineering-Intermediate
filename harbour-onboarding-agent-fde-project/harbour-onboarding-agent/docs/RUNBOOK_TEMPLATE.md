# Harbour Onboarding Agent - Operations Runbook  (copy this file to RUNBOOK.md and complete it)

The bank's operations team will run the agent after you leave. Write for a competent person who has never seen the code.
Every section needs at least two lines of real, specific content (commands, thresholds, names) - not generalities.

## Start and stop
How to bring the whole stack up and down, and how to pull the model.

## Health checks
What /health and /ready each prove, and how to run the smoke test after a deploy.

## Kill switch
The exact command, what staff see while it is on, how to turn it off, and when to use it.

## Failure modes
One entry per way the system can fail, with what the symptom looks like and who does what. Cover at least: the model server
is down (manual_fallback), the document store returns fewer documents than promised, core banking times out (idempotency),
a document tries to instruct the model, and a case that needs compliance.

## Metrics to watch
Which /metrics values to check daily and the thresholds at which someone must act.

## Rollback
How to return to the previous version, and what must pass before rolling forward again.

## Contacts
Who owns the process, who handles compliance escalations, who to call for core banking, and until when the FDE is on call.
