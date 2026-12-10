
# US5 Week 1 - Smart Contract Testing and Gas Analysis

## Objective

Establish a repeatable local testing and gas measurement baseline
for the LoanDecisionRegistry smart contract.

## Scope

- Contract deployment verification
- Loan application registration validation
- Decision-maker authorization
- Applicant ownership validation
- Invalid input handling
- Duplicate decision prevention
- Application history isolation
- Approval and rejection state verification
- Transaction gas measurement

## Test Environment

- Solidity compiler: 0.8.x (configured in Hardhat)
- Hardhat: Project-configured version
- Test framework: Mocha and Chai
- Network: Local Hardhat network
- Contract: LoanDecisionRegistry.sol

## Test Files

| File | Responsibility |
|---|---|
| LoanDecisionRegistry.ts | Existing functional contract tests |
| LoanDecisionRegistry.security.ts | Security and edge-case tests |
| LoanDecisionRegistry.gas.ts | Gas measurement and regression ceilings |
| helpers/loanDecisionFixtures.ts | Reusable test deployment and transaction helpers |

## Gas Measurement Method

Gas is measured from transaction receipts using `receipt.gasUsed`.

The test suite measures:

1. Contract deployment
2. Application registration
3. Approval decision
4. Rejection decision
5. Multiple application registrations

Read-only calls use eth_call and do not create a mined transaction.

## Regression Ceilings

The gas test file uses broad ceilings to catch unexpected increases.
They are not claimed as measured gas baselines.

Actual gas values must be captured from the test output and recorded
after the tests have been executed.

## Execution

```bash
npx hardhat compile
npx hardhat test
npx hardhat test test/LoanDecisionRegistry.security.ts
npx hardhat test test/LoanDecisionRegistry.gas.ts
```

## Network and Safety

All tests in this sprint run on the local Hardhat network.
They do not require Sepolia ETH or a private key.

No real loan data or real-money transaction is used.

## Optimization Approach

This sprint establishes measurements before changing contract storage
or execution logic. Any optimization must preserve authorization,
application ownership, status transitions, event behaviour and the
existing deployed contract's compatibility requirements.

## Completion Evidence

- Successful compilation
- Passing existing contract tests
- Passing security and edge-case tests
- Gas values printed from local transaction receipts
- Test output and any failures documented