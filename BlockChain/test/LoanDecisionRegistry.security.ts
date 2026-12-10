
import { expect } from "chai";
import {
  deployLoanDecisionRegistry,
  registerApplication,
  recordDecision,
} from "./helpers/loanDecisionFixtures.js";

describe("LoanDecisionRegistry - Security and Validation", function () {

  it("should assign the deployer as decision maker", async function () {
    const { contract, decisionMaker } =
      await deployLoanDecisionRegistry();

    expect(await contract.decisionMaker()).to.equal(
      decisionMaker.address
    );
  });

  it("should prevent unauthorized users from recording decisions", async function () {
    const {
      contract,
      applicant,
      unauthorizedUser,
    } = await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 50000);

    await expect(
      contract
        .connect(unauthorizedUser)
        .recordLoanDecision(1, "Approved")
    ).to.be.revertedWith(
      "Not authorized to record decision"
    );

    expect(
      await contract.getLoanApplicationStatus(1)
    ).to.equal(0);

    expect(
      await contract.decisionExists(1)
    ).to.equal(false);
  });

  it("should prevent applicants from accessing another applicant's private application view", async function () {
    const {
      contract,
      applicant,
      secondApplicant,
    } = await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 75000);

    await expect(
      contract
        .connect(secondApplicant)
        .getMyLoanApplication(1)
    ).to.be.revertedWith(
      "Not the application owner"
    );
  });

  it("should allow applicants to access their own application", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 90000);

    const application = await contract
      .connect(applicant)
      .getMyLoanApplication(1);

    expect(application[0]).to.equal(1);
    expect(application[1]).to.equal(applicant.address);
    expect(application[2]).to.equal(90000);
    expect(application[3]).to.equal(0);
  });

  it("should reject zero loan amount", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    await expect(
      contract
        .connect(applicant)
        .registerLoanApplication(0)
    ).to.be.revertedWith("Invalid loan amount");
  });

  it("should reject invalid decision strings", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 100000);

    await expect(
      contract.recordLoanDecision(1, "Pending")
    ).to.be.revertedWith("Invalid loan decision");

    expect(
      await contract.getLoanApplicationStatus(1)
    ).to.equal(0);

    expect(
      await contract.decisionExists(1)
    ).to.equal(false);
  });

  it("should reject an application ID that does not exist", async function () {
    const { contract } =
      await deployLoanDecisionRegistry();

    await expect(
      contract.recordLoanDecision(999, "Approved")
    ).to.be.revertedWith("Loan application not found");
  });

  it("should reject application ID zero", async function () {
    const { contract } =
      await deployLoanDecisionRegistry();

    await expect(
      contract.recordLoanDecision(0, "Approved")
    ).to.be.revertedWith("Invalid loan ID");
  });

  it("should reject a zero address in applicant history lookup", async function () {
    const { contract, ethers } =
      await deployLoanDecisionRegistry();

    await expect(
      contract.getApplicantApplications(ethers.ZeroAddress)
    ).to.be.revertedWith("Invalid applicant address");
  });

  it("should not allow a second decision for an approved application", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 120000);

    await recordDecision(contract, 1, "Approved");

    await expect(
      contract.recordLoanDecision(1, "Rejected")
    ).to.be.revertedWith(
      "Loan decision already recorded"
    );

    expect(
      await contract.getLoanApplicationStatus(1)
    ).to.equal(1);
  });

  it("should not allow a second decision for a rejected application", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 80000);

    await recordDecision(contract, 1, "Rejected");

    await expect(
      contract.recordLoanDecision(1, "Approved")
    ).to.be.revertedWith(
      "Loan decision already recorded"
    );

    expect(
      await contract.getLoanApplicationStatus(1)
    ).to.equal(2);
  });

  it("should keep applicant histories separate", async function () {
    const {
      contract,
      applicant,
      secondApplicant,
    } = await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 50000);
    await registerApplication(contract, secondApplicant, 70000);

    const firstHistory =
      await contract.getApplicantApplications(applicant.address);

    const secondHistory =
      await contract.getApplicantApplications(secondApplicant.address);

    expect(firstHistory.length).to.equal(1);
    expect(firstHistory[0]).to.equal(1);

    expect(secondHistory.length).to.equal(1);
    expect(secondHistory[0]).to.equal(2);
  });

  it("should preserve application state after an invalid decision attempt", async function () {
    const { contract, applicant } =
      await deployLoanDecisionRegistry();

    await registerApplication(contract, applicant, 65000);

    await expect(
      contract.recordLoanDecision(1, "Unknown")
    ).to.be.revertedWith("Invalid loan decision");

    const summary =
      await contract.getApplicationSummary(1);

    expect(summary.status).to.equal(0);
    expect(summary.hasDecision).to.equal(false);
  });
});