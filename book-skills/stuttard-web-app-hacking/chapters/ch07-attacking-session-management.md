# Chapter 7: Attacking Session Management

## Core Idea
A session fails when its token can be predicted, changed or leaked, or when the server ties it to the user badly (pp.241-291).

## Frameworks Introduced
- **Generation or handling**: first ask whether the token is weak, then whether good tokens are mishandled (pp.246, 269).
- **Three sources of predictability** (p.249): concealed sequences, time dependency, weak random numbers.
- **ECB and CBC manipulation**: move blocks, or flip bits, without the key (pp.260-269).

## Key Concepts
- **Static token**: the same value on every login, so not a real session (p.276).
- **Linear congruential generator**: output that can be calculated from a small sample (p.254).
- **Cookie scope**: a parent-domain cookie goes to every subdomain; port and protocol do not separate cookies (pp.281-283).

## Anti-patterns
- **Trusting a passed randomness test**: a hash of a counter also passes (p.258).
- **Judging logout by the browser**: test the old token on the server (pp.278-279).

## Worked Example
Tokens look like `3124538-1172764258718`. The first part counts up. After ten minutes the second part has jumped by 539,578, so it is a clock in milliseconds. A gap in the counter shows another user's token, with its time limited to a small range (pp.251-253).

## Key Takeaways
1. Find which bytes matter before analysing (p.248).
2. Decode, convert to numbers, subtract (pp.250-251).
3. A length jump of 8 or 16 bytes means a block cipher (p.268).
4. Fixation: check for a new token at login, at a second login, and with an invented token (p.280).

## Connects To
- **Ch 11**: the encryption oracle.
- **Ch 13**: fixation and cookie attacks.
