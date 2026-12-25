
# US5 Week 2 - Smart Contract Gas Optimization

## Objective

Optimize the storage layout and execution cost of the
LoanDecisionRegistry contract while preserving its functional behaviour.

## Baseline

The Week 1 local Hardhat gas measurements were:

| Operation | Original Gas |
|---|---:|
| Contract deployment | 1,840,079 |
| Application registration | 204,625 - 204,637 |
| Approval decision | 144,536 |
| Rejection decision | 144,664 |

These are local test measurements, not Sepolia transaction costs.

## Optimization Work

### 1. Storage Packing

The original LoanApplication struct stores fields in an order
that uses additional storage slots.

The optimized struct places the applicant address and LoanStatus
next to each other so Solidity can pack them into one storage slot.

### 2. Redundant Storage Removal

The application ID is already the mapping key.
The optimized contract therefore does not store it again.

Application existence is determined using the application counter.

The decision ID is also the mapping key.
The separate decision existence flag is removed.

Decision existence is inferred from the application status:
Pending means no decision has been recorded.

### 3. Calldata Usage

The decision string parameter uses calldata instead of memory
because the function only reads the supplied string.

### 4. Behaviour Preservation

The optimized version retains the external function names,
return structures, events, authorization checks and status values.

## Files

- contracts/LoanDecisionRegistryOptimized.sol
- test/LoanDecisionRegistry.optimization.ts
- scripts/gas-comparison.ts

## Testing

Run:

```bash
npx hardhat compile
npx hardhat test test/LoanDecisionRegistry.optimization.ts
npx hardhat run scripts/gas-comparison.ts
```

## Measurement Rules

- Use the same local Hardhat environment for both contracts.
- Measure actual transaction receipts using gasUsed.
- Do not treat a test threshold as an actual gas measurement.
- Record measured values after execution.
- Do not claim improvements where measurements do not show them.

## Compatibility

The optimized contract has a different storage layout.
It must be deployed as a new contract.

The existing Sepolia contract must not be overwritten or treated
as upgraded by this optimization.

## Completion Evidence

- Successful Solidity compilation
- Passing optimization behaviour tests
- Original versus optimized gas report
- Recorded gas measurements
- Compatibility and deployment notes