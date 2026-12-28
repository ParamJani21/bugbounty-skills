# Chapter 6: Attacking Authentication

## Core Idea
Login is more than the login page. Password change, recovery, registration, remember-me and support tools often lack its protections (pp.195-240).

## Frameworks Introduced
- **Design flaws and implementation flaws**: weak by plan (guessable, verbose, bad recovery) or weak by mistake (fail-open, broken stages) (pp.197, 221).
- **Breadth-first guessing**: one common password over many names, to avoid lockout (p.201). Only where the policy allows it.

## Key Concepts
- **Fail-open login**: an exception ends in a logged-in state (p.221).
- **Varying question**: a random challenge that fails if the user can choose or refresh it (p.225).
- **Backdoor password**: one password that opens many accounts (pp.214-215).

## Anti-patterns
- **Assuming more stages means more security**: each stage may trust the one before (p.223).
- **Resetting the counter with the session** (p.200).

## Worked Example
Stage one checks a username and password. Stage two takes the username again from a hidden field, with a token value. Valid pairs for two different users may log in as either one (p.223).

## Key Takeaways
1. Compare every detail of replies for a known and an unknown name, including time (pp.203-205).
2. Send each login field empty, missing, long, repeated and of the wrong type (p.222).
3. Try your password shortened, with other case, and without symbols (p.217).
4. Change flags such as `stage2complete` (p.224).
5. Look for hidden pages such as `ImpersonateUser` (p.214).

## Connects To
- **Ch 7**: login hands over to the session.
- **Ch 11**: the password change flaw.
