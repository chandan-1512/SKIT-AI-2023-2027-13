
import { expect } from "chai";
import { network } from "hardhat";

type ContractInstance = any;

type TestContracts = {
  ethers: any;
  original: ContractInstance;
  optimized: ContractInstance;
};

// ---------------------------------------------------------
// 1. Deployment Helper
// ---------------------------------------------------------

async function deployBoth(): Promise<TestContracts> {
  const { ethers } = await network.connect();

  const OriginalFactory =
    await ethers.getContractFactory("LoanDecisionRegistry");

  const OptimizedFactory =
    await ethers.getContractFactory("LoanDecisionRegistryOptimized");

  const original: ContractInstance =
    await OriginalFactory.deploy();

  const optimized: ContractInstance =
    await OptimizedFactory.deploy();

  await original.waitForDeployment();
  await optimized.waitForDeployment();

  return {
    ethers,
    original,
    optimized
  };
}

// ---------------------------------------------------------
// 2. Registration Helper
// ---------------------------------------------------------

async function registerInBoth(
  original: ContractInstance,
  optimized: ContractInstance,
  amount: bigint
) {
  await original.registerLoanApplication(amount);
  await optimized.registerLoanApplication(amount);
}

// ---------------------------------------------------------
// 3. Counter Comparison
// ---------------------------------------------------------

async function compareCounters(
  original: ContractInstance,
  optimized: ContractInstance
) {
  const originalCounter =
    await original.getApplicationCounter();

  const optimizedCounter =
    await optimized.getApplicationCounter();

  expect(originalCounter).to.equal(optimizedCounter);
}

// ---------------------------------------------------------
// 4. Application Summary Comparison
// ---------------------------------------------------------

async function compareApplicationSummary(
  original: ContractInstance,
  optimized: ContractInstance,
  applicationId: number
) {
  const originalSummary =
    await original.getApplicationSummary(applicationId);

  const optimizedSummary =
    await optimized.getApplicationSummary(applicationId);

  expect(originalSummary.applicationId).to.equal(
    optimizedSummary.applicationId
  );

  expect(originalSummary.applicant).to.equal(
    optimizedSummary.applicant
  );

  expect(originalSummary.loanAmount).to.equal(
    optimizedSummary.loanAmount
  );

  expect(originalSummary.status).to.equal(
    optimizedSummary.status
  );

  // Both timestamps must be valid.
  // Exact equality is not expected because transactions
  // are mined in different blocks.

  expect(BigInt(originalSummary.appliedAt)).to.be.greaterThan(0n);
  expect(BigInt(optimizedSummary.appliedAt)).to.be.greaterThan(0n);

  expect(originalSummary.hasDecision).to.equal(
    optimizedSummary.hasDecision
  );
}

// ---------------------------------------------------------
// 5. Application Status Comparison
// ---------------------------------------------------------

async function compareApplicationStatus(
  original: ContractInstance,
  optimized: ContractInstance,
  applicationId: number
) {
  const originalStatus =
    await original.getLoanApplicationStatus(applicationId);

  const optimizedStatus =
    await optimized.getLoanApplicationStatus(applicationId);

  expect(originalStatus).to.equal(optimizedStatus);
}

// ---------------------------------------------------------
// 6. Decision Comparison
// ---------------------------------------------------------

async function compareLoanDecision(
  original: ContractInstance,
  optimized: ContractInstance,
  applicationId: number
) {
  const originalDecision =
    await original.getLoanDecision(applicationId);

  const optimizedDecision =
    await optimized.getLoanDecision(applicationId);

  // Compare actual decision values.
  expect(originalDecision[1]).to.equal(
    optimizedDecision[1]
  );

  // Validate timestamps independently.
  expect(BigInt(originalDecision[2])).to.be.greaterThan(0n);

  expect(BigInt(optimizedDecision[2])).to.be.greaterThan(0n);

  // Verify both contracts have recorded a valid decision.
  expect(["Approved", "Rejected"]).to.include(
    originalDecision[1]
  );

  expect(["Approved", "Rejected"]).to.include(
    optimizedDecision[1]
  );
}

// ---------------------------------------------------------
// 7. Complete Compatibility Test Suite
// ---------------------------------------------------------

describe("US5: Original and Optimized Contract Compatibility", function () {

  // =======================================================
  // SECTION 1: Deployment and Initial State
  // =======================================================

  describe("Deployment and Initial State", function () {

    it("should deploy both contracts successfully", async function () {
      const { original, optimized } = await deployBoth();

      const originalAddress = await original.getAddress();
      const optimizedAddress = await optimized.getAddress();

      expect(originalAddress).to.match(/^0x[a-fA-F0-9]{40}$/);
      expect(optimizedAddress).to.match(/^0x[a-fA-F0-9]{40}$/);

      expect(originalAddress).to.not.equal(optimizedAddress);
    });

    it("should have identical initial application counters", async function () {
      const { original, optimized } = await deployBoth();

      await compareCounters(original, optimized);

      expect(await original.getApplicationCounter()).to.equal(0);
      expect(await optimized.getApplicationCounter()).to.equal(0);
    });

    it("should not contain an application before registration", async function () {
      const { original, optimized } = await deployBoth();

      expect(await original.applicationExists(1)).to.equal(false);
      expect(await optimized.applicationExists(1)).to.equal(false);
    });

    it("should not contain a decision before recording", async function () {
      const { original, optimized } = await deployBoth();

      expect(await original.decisionExists(1)).to.equal(false);
      expect(await optimized.decisionExists(1)).to.equal(false);
    });

    it("should return matching initial state for both contracts", async function () {
      const { original, optimized } = await deployBoth();

      expect(await original.getApplicationCounter()).to.equal(
        await optimized.getApplicationCounter()
      );

      expect(await original.applicationExists(10)).to.equal(
        await optimized.applicationExists(10)
      );

      expect(await original.decisionExists(10)).to.equal(
        await optimized.decisionExists(10)
      );
    });
  });

  // =======================================================
  // SECTION 2: Application Registration
  // =======================================================

  describe("Application Registration Compatibility", function () {

    it("should register the same loan amount in both contracts", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 50000n);

      await compareCounters(original, optimized);
      await compareApplicationSummary(original, optimized, 1);
    });

    it("should register multiple applications with matching IDs", async function () {
      const { original, optimized } = await deployBoth();

      const loanAmounts = [
        10000n,
        25000n,
        50000n,
        100000n,
        200000n
      ];

      for (const amount of loanAmounts) {
        await registerInBoth(original, optimized, amount);
      }

      await compareCounters(original, optimized);

      expect(await original.getApplicationCounter()).to.equal(5);
      expect(await optimized.getApplicationCounter()).to.equal(5);

      for (let id = 1; id <= loanAmounts.length; id++) {
        await compareApplicationSummary(original, optimized, id);
        await compareApplicationStatus(original, optimized, id);
      }
    });

    it("should preserve the applicant address during registration", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 75000n);

      const originalLoan = await original.getLoanApplication(1);
      const optimizedLoan = await optimized.getLoanApplication(1);

      expect(originalLoan.applicant).to.equal(
        optimizedLoan.applicant
      );
    });

    it("should preserve loan amounts for different applications", async function () {
  const { original, optimized } = await deployBoth();

  const amounts = [15000n, 35000n, 85000n];

  for (const amount of amounts) {
    await registerInBoth(original, optimized, amount);
  }

  for (let i = 0; i < amounts.length; i++) {
    const originalLoan =
      await original.getLoanApplication(i + 1);

    const optimizedLoan =
      await optimized.getLoanApplication(i + 1);

    expect(originalLoan[2]).to.equal(amounts[i]);
    expect(optimizedLoan[2]).to.equal(amounts[i]);

    expect(originalLoan[0]).to.equal(optimizedLoan[0]);
    expect(originalLoan[3]).to.equal(optimizedLoan[3]);
  }
});

    it("should maintain identical applicant application histories", async function () {
      const { ethers, original, optimized } = await deployBoth();

      const signers = await ethers.getSigners();
      const applicant = signers[1];

      await original.connect(applicant).registerLoanApplication(30000n);
      await optimized.connect(applicant).registerLoanApplication(30000n);

      await original.connect(applicant).registerLoanApplication(60000n);
      await optimized.connect(applicant).registerLoanApplication(60000n);

      const originalHistory =
        await original.getApplicantApplications(applicant.address);

      const optimizedHistory =
        await optimized.getApplicantApplications(applicant.address);

      expect(originalHistory.length).to.equal(2);
      expect(optimizedHistory.length).to.equal(2);

      expect(originalHistory.length).to.equal(
        optimizedHistory.length
      );

      for (let i = 0; i < originalHistory.length; i++) {
        expect(originalHistory[i]).to.equal(optimizedHistory[i]);
      }
    });

    it("should reject zero loan amount in both contracts", async function () {
      const { ethers, original, optimized } = await deployBoth();

      await expect(
        original.registerLoanApplication(0)
      ).to.be.revert(ethers);

      await expect(
        optimized.registerLoanApplication(0)
      ).to.be.revert(ethers);

      await compareCounters(original, optimized);
    });

    it("should preserve registration state after multiple transactions", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 15000n);
      await registerInBoth(original, optimized, 45000n);
      await registerInBoth(original, optimized, 90000n);

      await compareCounters(original, optimized);

      for (let id = 1; id <= 3; id++) {
        expect(await original.applicationExists(id)).to.equal(true);
        expect(await optimized.applicationExists(id)).to.equal(true);
      }
    });

    it("should keep counters unchanged after invalid registration", async function () {
      const { ethers, original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 20000n);

      const originalBefore =
        await original.getApplicationCounter();

      const optimizedBefore =
        await optimized.getApplicationCounter();

      await expect(
        original.registerLoanApplication(0)
      ).to.be.revert(ethers);

      await expect(
        optimized.registerLoanApplication(0)
      ).to.be.revert(ethers);

      expect(await original.getApplicationCounter()).to.equal(
        originalBefore
      );

      expect(await optimized.getApplicationCounter()).to.equal(
        optimizedBefore
      );
    });
  });

  // =======================================================
  // SECTION 3: Loan Decision Validation
  // =======================================================

  describe("Loan Decision Compatibility", function () {

    it("should record Approved decision identically", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 50000n);

      await original.recordLoanDecision(1, "Approved");
      await optimized.recordLoanDecision(1, "Approved");

      await compareLoanDecision(original, optimized, 1);
      await compareApplicationSummary(original, optimized, 1);
      await compareApplicationStatus(original, optimized, 1);

      expect(await original.decisionExists(1)).to.equal(true);
      expect(await optimized.decisionExists(1)).to.equal(true);
    });

    it("should record Rejected decision identically", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 80000n);

      await original.recordLoanDecision(1, "Rejected");
      await optimized.recordLoanDecision(1, "Rejected");

      await compareLoanDecision(original, optimized, 1);
      await compareApplicationSummary(original, optimized, 1);
      await compareApplicationStatus(original, optimized, 1);
    });

    it("should reject invalid decision values in both contracts", async function () {
      const { ethers, original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 50000n);

      await expect(
        original.recordLoanDecision(1, "Pending")
      ).to.be.revert(ethers);

      await expect(
        optimized.recordLoanDecision(1, "Pending")
      ).to.be.revert(ethers);

      await compareApplicationSummary(original, optimized, 1);
    });

    it("should reject empty decision strings in both contracts", async function () {
      const { ethers, original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 50000n);

      await expect(
        original.recordLoanDecision(1, "")
      ).to.be.revert(ethers);

      await expect(
        optimized.recordLoanDecision(1, "")
      ).to.be.revert(ethers);
    });

    it("should prevent duplicate decisions for the same application", async function () {
      const { ethers, original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 50000n);

      await original.recordLoanDecision(1, "Approved");
      await optimized.recordLoanDecision(1, "Approved");

      await expect(
        original.recordLoanDecision(1, "Rejected")
      ).to.be.revert(ethers);

      await expect(
        optimized.recordLoanDecision(1, "Rejected")
      ).to.be.revert(ethers);

      await compareLoanDecision(original, optimized, 1);
    });

    it("should prevent unauthorized users from recording decisions", async function () {
      const { ethers, original, optimized } = await deployBoth();

      const unauthorizedAddress =
        "0x0000000000000000000000000000000000001234";

      await ethers.provider.send(
        "hardhat_setBalance",
        [
          unauthorizedAddress,
          "0x3635C9ADC5DEA00000"
        ]
      );

      const unauthorizedUser =
        await ethers.getImpersonatedSigner(unauthorizedAddress);

      await registerInBoth(original, optimized, 50000n);

      await expect(
        original.connect(unauthorizedUser).recordLoanDecision(1, "Approved")
      ).to.be.revert(ethers);

      await expect(
        optimized.connect(unauthorizedUser).recordLoanDecision(1, "Approved")
      ).to.be.revert(ethers);

      await compareApplicationSummary(original, optimized, 1);

      await ethers.provider.send(
        "hardhat_stopImpersonatingAccount",
        [unauthorizedAddress]
      );
    });

    it("should preserve decisions for multiple different applications", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 30000n);
      await registerInBoth(original, optimized, 60000n);
      await registerInBoth(original, optimized, 90000n);

      await original.recordLoanDecision(1, "Approved");
      await optimized.recordLoanDecision(1, "Approved");

      await original.recordLoanDecision(2, "Rejected");
      await optimized.recordLoanDecision(2, "Rejected");

      await original.recordLoanDecision(3, "Approved");
      await optimized.recordLoanDecision(3, "Approved");

      for (let id = 1; id <= 3; id++) {
        await compareLoanDecision(original, optimized, id);
        await compareApplicationSummary(original, optimized, id);
        await compareApplicationStatus(original, optimized, id);
      }
    });

    it("should keep an undecided application in pending state", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 40000n);

      await compareApplicationStatus(original, optimized, 1);

      expect(await original.decisionExists(1)).to.equal(false);
      expect(await optimized.decisionExists(1)).to.equal(false);
    });
  });

  // =======================================================
  // SECTION 4: Existence and Retrieval
  // =======================================================

  describe("Existence and Retrieval Compatibility", function () {

    it("should return matching application existence status", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 40000n);

      expect(await original.applicationExists(1)).to.equal(
        await optimized.applicationExists(1)
      );

      expect(await original.applicationExists(2)).to.equal(
        await optimized.applicationExists(2)
      );
    });

    it("should return matching decision existence status", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 40000n);

      expect(await original.decisionExists(1)).to.equal(false);
      expect(await optimized.decisionExists(1)).to.equal(false);

      await original.recordLoanDecision(1, "Approved");
      await optimized.recordLoanDecision(1, "Approved");

      expect(await original.decisionExists(1)).to.equal(true);
      expect(await optimized.decisionExists(1)).to.equal(true);
    });

    it("should revert when retrieving a non-existent application", async function () {
      const { ethers, original, optimized } = await deployBoth();

      await expect(
        original.getLoanApplication(999)
      ).to.be.revert(ethers);

      await expect(
        optimized.getLoanApplication(999)
      ).to.be.revert(ethers);
    });

    it("should revert when retrieving a decision for a non-existent application", async function () {
      const { ethers, original, optimized } = await deployBoth();

      await expect(
        original.getLoanDecision(999)
      ).to.be.revert(ethers);

      await expect(
        optimized.getLoanDecision(999)
      ).to.be.revert(ethers);
    });

    it("should return matching loan status before and after a decision", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 65000n);

      await compareApplicationStatus(original, optimized, 1);

      await original.recordLoanDecision(1, "Approved");
      await optimized.recordLoanDecision(1, "Approved");

      await compareApplicationStatus(original, optimized, 1);
    });

    it("should return matching application summaries for all registered loans", async function () {
      const { original, optimized } = await deployBoth();

      const amounts = [10000n, 20000n, 30000n, 40000n];

      for (const amount of amounts) {
        await registerInBoth(original, optimized, amount);
      }

      for (let id = 1; id <= amounts.length; id++) {
        await compareApplicationSummary(original, optimized, id);
      }
    });
  });

  // =======================================================
  // SECTION 5: Applicant Isolation and Regression Testing
  // =======================================================

  describe("Applicant Isolation and Regression Checks", function () {

    it("should maintain separate application histories for different applicants", async function () {
      const { ethers, original, optimized } = await deployBoth();

      const signers = await ethers.getSigners();

      const applicantOne = signers[1];
      const applicantTwo = signers[2];

      await original.connect(applicantOne).registerLoanApplication(25000n);
      await optimized.connect(applicantOne).registerLoanApplication(25000n);

      await original.connect(applicantTwo).registerLoanApplication(75000n);
      await optimized.connect(applicantTwo).registerLoanApplication(75000n);

      const originalHistoryOne =
        await original.getApplicantApplications(applicantOne.address);

      const optimizedHistoryOne =
        await optimized.getApplicantApplications(applicantOne.address);

      const originalHistoryTwo =
        await original.getApplicantApplications(applicantTwo.address);

      const optimizedHistoryTwo =
        await optimized.getApplicantApplications(applicantTwo.address);

      expect(originalHistoryOne.length).to.equal(1);
      expect(optimizedHistoryOne.length).to.equal(1);

      expect(originalHistoryTwo.length).to.equal(1);
      expect(optimizedHistoryTwo.length).to.equal(1);

      expect(originalHistoryOne[0]).to.equal(optimizedHistoryOne[0]);
      expect(originalHistoryTwo[0]).to.equal(optimizedHistoryTwo[0]);
    });

    it("should not modify another application when one loan is decided", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 30000n);
      await registerInBoth(original, optimized, 70000n);

      await original.recordLoanDecision(1, "Approved");
      await optimized.recordLoanDecision(1, "Approved");

      expect(await original.decisionExists(2)).to.equal(false);
      expect(await optimized.decisionExists(2)).to.equal(false);

      await compareApplicationSummary(original, optimized, 2);
      await compareApplicationStatus(original, optimized, 2);
    });

    it("should maintain counter consistency after rejected registration", async function () {
      const { ethers, original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 10000n);

      const originalBefore =
        await original.getApplicationCounter();

      const optimizedBefore =
        await optimized.getApplicationCounter();

      await expect(
        original.registerLoanApplication(0)
      ).to.be.revert(ethers);

      await expect(
        optimized.registerLoanApplication(0)
      ).to.be.revert(ethers);

      expect(await original.getApplicationCounter()).to.equal(
        originalBefore
      );

      expect(await optimized.getApplicationCounter()).to.equal(
        optimizedBefore
      );
    });

    it("should maintain parity after a complete registration and decision workflow", async function () {
      const { original, optimized } = await deployBoth();

      await registerInBoth(original, optimized, 125000n);

      await compareApplicationSummary(original, optimized, 1);

      await original.recordLoanDecision(1, "Approved");
      await optimized.recordLoanDecision(1, "Approved");

      await compareApplicationSummary(original, optimized, 1);
      await compareApplicationStatus(original, optimized, 1);
      await compareLoanDecision(original, optimized, 1);

      expect(await original.applicationExists(1)).to.equal(true);
      expect(await optimized.applicationExists(1)).to.equal(true);

      expect(await original.decisionExists(1)).to.equal(true);
      expect(await optimized.decisionExists(1)).to.equal(true);
    });

    it("should preserve application data after multiple decisions on separate loans", async function () {
      const { original, optimized } = await deployBoth();

      const amounts = [20000n, 40000n, 80000n, 120000n];

      for (const amount of amounts) {
        await registerInBoth(original, optimized, amount);
      }

      await original.recordLoanDecision(1, "Approved");
      await optimized.recordLoanDecision(1, "Approved");

      await original.recordLoanDecision(3, "Rejected");
      await optimized.recordLoanDecision(3, "Rejected");

      for (let id = 1; id <= amounts.length; id++) {
        await compareApplicationSummary(original, optimized, id);
        await compareApplicationStatus(original, optimized, id);
      }
    });
  });
});