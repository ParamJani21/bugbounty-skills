# Chapter 9: Attacking Data Stores

## Core Idea
User text joined into a query can change the query, in SQL and also in NoSQL, XPath and LDAP (pp.323-392).

## Frameworks Introduced
- **Detect, confirm, identify, extract**: a quote, a doubled quote, a joined string, then the right method for the database (pp.334-339).
- **Inference ladder**: visible output, conditional response, conditional error, time delay (pp.355-360).
  - Why it works: any difference you can see gives one yes or no answer.

## Key Concepts
- **Second-order injection**: stored safely, used unsafely later (pp.349-350).
- **Query structure injection**: `ORDER BY`, column or table names, where placeholders cannot help (pp.337-338).
- **Batched LDAP filter**: a second filter that some servers accept (p.388).

## Reference Tables
| Database | Join strings | Number test equal to 0 |
|---|---|---|
| Oracle | `'a'||'b'` | `BITAND(1,1)-BITAND(1,1)` |
| SQL Server | `'a'+'b'` | `@@PACK_RECEIVED-@@PACK_RECEIVED` |
| MySQL | `'a' 'b'` | `CONNECTION_ID()-CONNECTION_ID()` |
(p.339)

## Code Examples
```sql
67-ASCII('A')
(select 1 where CONDITION or 1/0=0)
' or count(parent::*[position()=1])>0 or 'a'='b
)(department=*
```
- **What it demonstrates**: a number test, a conditional error, an XPath test and an LDAP OR filter (pp.336, 338, 385, 387).

## Anti-patterns
- **`or 1=1` in unknown statements**: an UPDATE can change every row (p.333).
- **Doubling quotes as the only defence**: fails for numbers and second-order cases (pp.374-375).

## Key Takeaways
1. Finish multi-step flows, because the query may run at the end (p.334).
2. `ORA-01789` means the column count is wrong (p.371).
3. XPath names are case-sensitive (p.382).
4. If SQL tests half work, suspect XPath (p.385).

## Connects To
- **Ch 10**: other back-end interpreters.
- **Ch 11**: truncation after escaping.
