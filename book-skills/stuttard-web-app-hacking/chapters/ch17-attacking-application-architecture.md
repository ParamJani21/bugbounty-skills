# Chapter 17: Attacking Application Architecture

## Core Idea
A small bug grows when one tier trusts another, or when customers share a system (pp.683-704).

## Frameworks Introduced
- **Three attacks on tiers**: use the trust between tiers, undercut another tier's protection, or attack the infrastructure (pp.684-685).
- **Shared environment review**: access mechanism, segregation of customers, shared components, admin tools (pp.695-700).

## Key Concepts
- **Undercutting the database**: file read on the same host may read the database's own files (pp.686-688).
- **Session file inclusion**: PHP keeps session values in a readable file, so a nickname can carry code to an include flaw (pp.689-690).
- **Token-based access**: long-lived device tokens separate from the password (p.701).

## Anti-patterns
- **Encryption as an answer to broken access control**: the app decrypts for whoever passes (p.700).
- **Internal tools moved to the web** without real sessions or roles (p.700).

## Key Takeaways
1. Text from one tenant may be shown to provider staff; test for stored XSS there (p.698).
2. Shared stored procedures with definer privileges can cross tenants (p.698).
3. Customisation features may reach the core application (pp.695-698).

## Connects To
- **Ch 10**: file inclusion.
- **Ch 18**: virtual hosts.
