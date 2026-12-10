
import { network } from "hardhat";

export async function deployLoanDecisionRegistry() {
  const { ethers } = await network.connect();

  const [
    decisionMaker,
    applicant,
    secondApplicant,
    unauthorizedUser,
  ] = await ethers.getSigners();

  const LoanDecisionRegistry = await ethers.getContractFactory(
    "LoanDecisionRegistry"
  );

  const contract = await LoanDecisionRegistry.deploy();

  await contract.waitForDeployment();

  return {
    ethers,
    contract,
    decisionMaker,
    applicant,
    secondApplicant,
    unauthorizedUser,
  };
}

export async function registerApplication(
  contract: any,
  applicant: any,
  loanAmount: bigint | number
) {
  const transaction = await contract
    .connect(applicant)
    .registerLoanApplication(loanAmount);

  const receipt = await transaction.wait();

  if (!receipt) {
    throw new Error("Application registration transaction failed.");
  }

  const applicationId = await contract.getApplicationCounter();

  return {
    applicationId,
    transactionHash: receipt.hash,
    gasUsed: receipt.gasUsed,
    blockNumber: receipt.blockNumber,
  };
}

export async function recordDecision(
  contract: any,
  applicationId: bigint | number,
  decision: "Approved" | "Rejected"
) {
  const transaction = await contract.recordLoanDecision(
    applicationId,
    decision
  );

  const receipt = await transaction.wait();

  if (!receipt) {
    throw new Error("Decision recording transaction failed.");
  }

  return {
    transactionHash: receipt.hash,
    gasUsed: receipt.gasUsed,
    blockNumber: receipt.blockNumber,
  };
}