# SwarmOffice — business domain edition

A small typed business-data modeling slice of the private SwarmOffice project. Pydantic models validate tenants, businesses, brands, goals, products, offers and immutable content-approval records. A relationship validator rejects missing or cross-tenant boundaries.

```sh
python -m pip install -r requirements.txt
python test_demo.py
```

Python 3.10+; the dependency version is the one verified for this release. Eight tests cover domain validation, cross-tenant rejection, Decimal serialization, immutable approvals and malformed records.

This is a source-derived, trimmed model layer. It contains no real customers, contacts, account identifiers, adapters, external services, agent workflow execution, live approvals or persisted tenant data. Model validation demonstrates an invariant; it does not replace authentication, authorization or database isolation in a production multi-tenant service.
