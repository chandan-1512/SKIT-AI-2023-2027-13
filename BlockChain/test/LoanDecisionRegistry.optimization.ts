
import { expect } from "chai";
import { network } from "hardhat";

type ContractInstance = any;

async function deployContract(contractName: string) {
  const { ethers } = await network.connect();

  const [owner, applicant, attacker] = await ethers.getSigners();

  const factory = await ethers.getContractFactory(contractName);
  const contract: ContractInstance = await factory.deploy();

  await contract.waitForDeployment();

  return { contract, owner, applicant, attacker };
}

async function measureDeployment(contractName: string): Promise<bigint> {
  const { ethers } = await network.connect();

  const factory = await ethers.getContractFactory(contractName);
  const contract: ContractInstance = await factory.deploy();

  const receipt = await contract.deploymentTransaction()?.wait();

  if (!receipt) {
    throw new Error(`Deployment receipt missing for ${contractName}`);
  }

  return receipt.gasUsed;
}

async function measureRegistration(contractName: string): Promise<bigint> {
  const { contract, applicant } = await deployContract(contractName);

  const receipt = await (
    await contract.connect(applicant).registerLoanApplication(100000)
  ).wait();

  return receipt.gasUsed;
}

async function measureDecision(
  contractName: string,
  decision: string
): Promise<bigint> {
  const { contract, owner, applicant } = await deployContract(contractName);

  await contract.connect(applicant).registerLoanApplication(100000);

  const receipt = await (
    await contract.connect(owner).recordLoanDecision(1, decision)
  ).wait();

  return receipt.gasUsed;
}

describe("LoanDecisionRegistry Gas Optimization", function () {
  const originalContract = "LoanDecisionRegistry";
  const optimizedContract = "LoanDecisionRegistryOptimized";

  describe("Deployment Gas", function () {
    it("compares deployment gas between original and optimized contracts", async function () {
      const originalGas = await measureDeployment(originalContract);
      const optimizedGas = await measureDeployment(optimizedContract);

      console.log("\nDeployment Gas Comparison");
      console.log("Original:", originalGas.toString());
      console.log("Optimized:", optimizedGas.toString());

      expect(originalGas).to.be.greaterThan(0n);
      expect(optimizedGas).to.be.greaterThan(0n);
    });
  });

  describe("Registration Gas", function () {
    it("compares application registration gas", async function () {
      const originalGas = await measureRegistration(originalContract);
      const optimizedGas = await measureRegistration(optimizedContract);

      console.log("\nRegistration Gas Comparison");
      console.log("Original:", originalGas.toString());
      console.log("Optimized:", optimizedGas.toString());

      expect(originalGas).to.be.greaterThan(0n);
      expect(optimizedGas).to.be.greaterThan(0n);
    });
  });

  describe("Decision Gas", function () {
    it("compares approval decision gas", async function () {
      const originalGas = await measureDecision(originalContract, "Approved");
      const optimizedGas = await measureDecision(
        optimizedContract,
        "Approved"
      );

      console.log("\nApproval Gas Comparison");
      console.log("Original:", originalGas.toString());
      console.log("Optimized:", optimizedGas.toString());

      expect(originalGas).to.be.greaterThan(0n);
      expect(optimizedGas).to.be.greaterThan(0n);
    });

    it("compares rejection decision gas", async function () {
      const originalGas = await measureDecision(originalContract, "Rejected");
      const optimizedGas = await measureDecision(
        optimizedContract,
        "Rejected"
      );

      console.log("\nRejection Gas Comparison");
      console.log("Original:", originalGas.toString());
      console.log("Optimized:", optimizedGas.toString());

      expect(originalGas).to.be.greaterThan(0n);
      expect(optimizedGas).to.be.greaterThan(0n);
    });
  });

  describe("Optimized Contract Functionality", function () {
    it("registers an application and returns the correct summary", async function () {
      const { contract, applicant } = await deployContract(optimizedContract);

      await contract.connect(applicant).registerLoanApplication(150000);

      const summary = await contract.getApplicationSummary(1);

      expect(summary[0]).to.equal(1n);
      expect(summary[1]).to.equal(applicant.address);
      expect(summary[2]).to.equal(150000n);
      expect(summary[3]).to.equal(0n);
      expect(summary[5]).to.equal(false);
    });

    it("records an approval decision correctly", async function () {
      const { contract, owner, applicant } =
        await deployContract(optimizedContract);

      await contract.connect(applicant).registerLoanApplication(150000);
      await contract.connect(owner).recordLoanDecision(1, "Approved");

      const summary = await contract.getApplicationSummary(1);
      const decision = await contract.getLoanDecision(1);

      expect(summary[3]).to.equal(1n);
      expect(summary[5]).to.equal(true);
      expect(decision[0]).to.equal(1n);
      expect(decision[1]).to.equal("Approved");
    });

    it("records a rejection decision correctly", async function () {
      const { contract, owner, applicant } =
        await deployContract(optimizedContract);

      await contract.connect(applicant).registerLoanApplication(150000);
      await contract.connect(owner).recordLoanDecision(1, "Rejected");

      const summary = await contract.getApplicationSummary(1);
      const decision = await contract.getLoanDecision(1);

      expect(summary[3]).to.equal(2n);
      expect(summary[5]).to.equal(true);
      expect(decision[1]).to.equal("Rejected");
    });

    it("does not allow unauthorized users to record decisions", async function () {
      const { contract, applicant, attacker } =
        await deployContract(optimizedContract);

      await contract.connect(applicant).registerLoanApplication(150000);

      await expect(
        contract.connect(attacker).recordLoanDecision(1, "Approved")
    ).to.be.revertedWith("Not authorized to record decision");

    it("does not allow duplicate decisions", async function () {
      const { contract, owner, applicant } =
        await deployContract(optimizedContract);

      await contract.connect(applicant).registerLoanApplication(150000);
      await contract.connect(owner).recordLoanDecision(1, "Approved");

      await expect(
        contract.connect(owner).recordLoanDecision(1, "Rejected")
      ).to.be.revertedWith("Loan decision already recorded");
    });

    it("returns the correct application status and decision existence", async function () {
      const { contract, owner, applicant } =
        await deployContract(optimizedContract);

      await contract.connect(applicant).registerLoanApplication(150000);

      expect(await contract.getLoanApplicationStatus(1)).to.equal(0n);
      expect(await contract.decisionExists(1)).to.equal(false);

      await contract.connect(owner).recordLoanDecision(1, "Approved");

      expect(await contract.getLoanApplicationStatus(1)).to.equal(1n);
      expect(await contract.decisionExists(1)).to.equal(true);
    });

    it("does not allow applicants to access another applicant's private application", async function () {
      const { contract, applicant, attacker } =
        await deployContract(optimizedContract);

      await contract.connect(applicant).registerLoanApplication(150000);

      await expect(
        contract.connect(attacker).getMyLoanApplication(1)
      ).to.be.revertedWith("Not the application owner");
    });
    });
  });
});

