# Chapter 11: Attacking Application Logic

## Core Idea
Logic flaws come from a wrong assumption about what users will do. Find the assumption, then break it (pp.441-466).

## Frameworks Introduced
- **Encryption oracle**: one feature encrypts or decrypts for you, which breaks another (pp.442-444).
  - How: find where values are encrypted or shown decrypted, then swap them between features.
  - Failure mode: different keys or purpose checks stop it.
- **Forced browsing**: request stages out of order (pp.446-447).
- **Remove one parameter at a time**: name and value, then complete the flow (p.446).

## Key Concepts
- **Shared session object**: two features write the same identity record, such as `CCustomer` (pp.450-452).
- **Inference through search**: match counts reveal hidden text (pp.459-460).
- **Static storage**: per-user data kept in a shared place (pp.461-463).

## Anti-patterns
- **Absence of a field as proof of role**: `existingPassword` missing meant "administrator" (p.445).
- **Escaping without escaping the escape character** (p.455).
- **Changing data after it was checked**: truncation removed half of a doubled quote (pp.456-457).

## Worked Example
Transfers above $10,000 needed a manager. `RequiresApproval` only tested "less than or equal". A transfer of -$20,000 from B to A passed, and the bank processed it as $20,000 from A to B (pp.452-453).

## Key Takeaways
1. Send a field from one step in another step, and from one role in another role (p.449).
2. Remove items after a bundle discount is applied (p.454).
3. Put a backslash before each special character (p.456).
4. List all changes made to your input, and their order (p.458).

## Connects To
- **Ch 5**: replayed opaque values.
- **Ch 6**: multi-stage login.
