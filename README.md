# Rose Sigil Systems

*An AI that Waits.*

If you ask an AI assistant for a project schedule, should it also be able to read payroll records stored in the same workspace?

Rose Sigil Systems explores how to put that decision in human hands. The aim is to define what an assistant may see **before information reaches the model** and leave a record a person can inspect afterward.

**Project status** · The public Sigil Kernel is an experimental alpha. Development is currently focused on Sigil Crucible, the local workbench used to organize and review changes to the Kernel.

## Current focus · Sigil Crucible

A desktop update broke a review alert. From the operator’s chair, a missing alert looked much like a missing review. Sending the assignment again could have duplicated work.

Crucible tracks the assignment, pickup, reply and notification separately. That gives the operator a way to check for a completed review before asking anyone to repeat it. The decision to accept the work stays with the operator.

We’re working toward a workbench where a person can answer three questions across projects:

- **What needs attention?** See which assignments are waiting, underway or ready for review.
- **What changed?** Trace a decision to the work and evidence the reviewer actually saw.
- **What can safely resume?** Recover an interrupted handoff while keeping each project’s records and permissions separate.

## Next focus · Sigil Kernel

The Kernel is where the rules for access and consent meet a request. The next question concerns **Safe-Stop**, the mechanism intended to halt processing when the system cannot safely continue.

What happens if the system starts to halt but cannot save the record explaining why? After a restart, what evidence should an operator need before allowing work to resume?

The next Kernel milestone is to define those failure cases and test recovery against them. That work remains open.

## Where feedback would help

We’re looking for concrete examples from people who coordinate technical work or review automated decisions.

- When a handoff stalls, what information helps you decide whether to wait, retry or intervene?
- After an interrupted operation, what would you need to see before approving a restart?

A short, anonymized example with the expected outcome is enough. Please leave out private records, credentials and customer information.

[Contact Rose Sigil Systems](mailto:christain@rosesigilsystems.com) · [Licensing](LICENSE/LICENSE_INDEX.md)
