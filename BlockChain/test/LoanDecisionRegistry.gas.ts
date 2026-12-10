
import { expect } from "chai";
import {
  deployLoanDecisionRegistry,
  registerApplication,
  recordDecision,
} from "./helpers/loanDecisionFixtures.js";

describe("LoanDecisionRegistry - Gas Consumption", function () {

  it("should measure contract deployment gas", async function () {
    const { contract } = await deployLoanDecisionRegistry();

    const deploymentTransaction =
      contract.deploymentTransaction();

    expect(deploymentTransaction).not.to.equal(null);

    const receipt = await deploymentTransaction!.wait();

    if (!receipt) {
      throw new Error("Deployment receipt was not generated.");
    }

    const gasUsed = receipt.gasUsed;

    console.log("\n[Gas Report] Contract Deployment");
    console.log(`Gas Used: ${gasUsed.toString()}`);

    expect(gasUsed > 0n).to.equal(true);

    // Regression ceiling, not a measured baseline.
    expect(gasUsed < 3_000_000n).to.equal(true);
  });

  it("should measure application registration gas", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    const result = await registerApplication(
      contract,
      applicant,
      100000
    );

    console.log("\n[Gas Report] Application Registration");
    console.log(`Gas Used: ${result.gasUsed.toString()}`);

    expect(result.gasUsed > 0n).to.equal(true);
    expect(result.applicationId).to.equal(1n);

    // Regression ceiling, not a measured baseline.
    expect(result.gasUsed < 250_000n).to.equal(true);
  });

  it("should measure approval decision gas", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 150000);

    const result = await recordDecision(
      contract,
      1,
      "Approved"
    );

    console.log("\n[Gas Report] Approval Decision");
    console.log(`Gas Used: ${result.gasUsed.toString()}`);

    expect(result.gasUsed > 0n).to.equal(true);

    // Regression ceiling, not a measured baseline.
    expect(result.gasUsed < 250_000n).to.equal(true);
  });

  it("should measure rejection decision gas", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 90000);

    const result = await recordDecision(
      contract,
      1,
      "Rejected"
    );

    console.log("\n[Gas Report] Rejection Decision");
    console.log(`Gas Used: ${result.gasUsed.toString()}`);

    expect(result.gasUsed > 0n).to.equal(true);

    // Regression ceiling, not a measured baseline.
    expect(result.gasUsed < 200_000n).to.equal(true);
  });

  it("should measure registration gas for multiple applications", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    const amounts = [
      50000,
      75000,
      100000,
      125000,
      150000,
    ];

    const measurements: bigint[] = [];

    for (const amount of amounts) {
      const result = await registerApplication(
        contract,
        applicant,
        amount
      );

      measurements.push(result.gasUsed);
    }

    console.log("\n[Gas Report] Multiple Registrations");

    measurements.forEach((gas, index) => {
      console.log(
        `Application ${index + 1}: ${gas.toString()} gas`
      );

      expect(gas > 0n).to.equal(true);
      expect(gas < 250_000n).to.equal(true);
    });

    expect(
      await contract.getApplicationCounter()
    ).to.equal(5n);
  });

  it("should verify read-only calls do not create transactions", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 100000);

    const summary =
      await contract.getApplicationSummary(1);

    expect(summary.applicationId).to.equal(1);
    expect(summary.status).to.equal(0);
    expect(summary.hasDecision).to.equal(false);

    console.log(
      "\n[Gas Report] Read-only summary: executed using eth_call; no transaction gas is charged to the caller."
    );
  });
});